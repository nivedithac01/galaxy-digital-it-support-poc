"""
device_onboarding_automator.py — Device Provisioning & Onboarding Workflow Engine
Simulates Galaxy Digital's device imaging and provisioning pipeline:
- macOS, Windows, and iOS device onboarding checklists
- MDM enrolment steps (Intune, Jamf)
- Asset register tracking
- SaaS account provisioning steps
- Offboarding wipe and decommission workflow

Usage:
  python device_onboarding_automator.py --demo
  python device_onboarding_automator.py --onboard --platform macos --user "alice.smith" --asset "MBA-LON-042"
  python device_onboarding_automator.py --offboard --user "bob.jones" --asset "WIN-LON-019"
  python device_onboarding_automator.py --demo --json
"""

import argparse
import json
from datetime import datetime

# ── Platform-specific imaging steps ─────────────────────────────────────────
IMAGING_STEPS = {
    "macos": [
        "Boot device to Apple Configurator 2 or Configurator via USB-C",
        "Erase device and apply latest approved macOS image (14.x baseline)",
        "Set hostname: {asset_id} (e.g. MBA-LON-042)",
        "Run Apple Business Manager (ABM) assignment — confirm device in DEP",
        "Enrol in Jamf Pro via Automated Device Enrolment (ADE) — confirm MDM profile installed",
        "Apply Jamf configuration profiles: FileVault, screen lock, proxy, software restrictions",
        "Push standard software via Jamf Self Service: Slack, Zoom, Microsoft 365, Okta, Chrome",
        "Verify FileVault 2 enabled — confirm recovery key escrowed in Jamf",
        "Verify Crowdstrike Falcon sensor active and reporting to console",
        "Label device with asset tag and log to asset register",
    ],
    "windows": [
        "Boot device to WinPE environment via USB or PXE boot",
        "Run SCCM / MDT task sequence: apply approved Windows 11 gold image",
        "Set hostname: {asset_id} (e.g. WIN-LON-019)",
        "Join Entra ID (Azure AD) domain join via OOBE or Autopilot policy",
        "Enrol in Microsoft Intune — confirm Intune device compliance policy applied",
        "Apply Intune configuration profiles: BitLocker, Windows Defender, proxy, screen lock",
        "Deploy software via Intune: Microsoft 365 Apps, Teams, Slack, Okta, Chrome",
        "Verify BitLocker enabled — confirm recovery key stored in Entra ID",
        "Verify Microsoft Defender for Endpoint sensor active and onboarded",
        "Label device with asset tag and log to asset register",
    ],
    "ios": [
        "Confirm device is in Apple Business Manager (ABM) for DEP enrolment",
        "Wipe device to factory settings if pre-owned",
        "Power on device — ABM/DEP triggers automatic Jamf enrolment during Setup Assistant",
        "Apply Jamf MDM profile: passcode policy, screen lock, app restrictions",
        "Push managed apps via Jamf: Outlook, Teams, Slack, Okta Verify, Galaxy internal app",
        "Configure Exchange/ActiveSync profile for Outlook — verify calendar sync",
        "Enable Passcode and verify Jailbreak Detection policy active in Jamf",
        "Verify device visible in Jamf Pro with correct user assignment",
        "Label device with asset tag and log to asset register",
    ],
}

# ── SaaS provisioning steps ──────────────────────────────────────────────────
SAAS_PROVISIONING = [
    "Create Entra ID (Azure AD) user account — set UPN, display name, department",
    "Assign Microsoft 365 licence (E3/E5) — verify Outlook, Teams, OneDrive activated",
    "Add to department security group(s) — verify SharePoint/Teams channel access",
    "Create Okta account + assign apps — verify SSO to Slack, Zoom, Jira, Confluence",
    "Add to Slack workspace + relevant channels (general, it-support, department)",
    "Provision Zoom account — assign correct licence tier",
    "Add to 1Password team vault — send invitation email",
    "Assign GitHub/GitLab organisation membership if engineering role",
    "Confirm MFA/Authenticator app configured (Okta Verify or Microsoft Authenticator)",
    "Send welcome email with IT onboarding guide and self-service portal link",
]

# ── Offboarding / leaver steps ───────────────────────────────────────────────
OFFBOARDING_STEPS = [
    "Disable Entra ID account immediately on last working day (or earlier if required)",
    "Revoke all active Microsoft 365 sessions (Entra ID -> Revoke Sessions)",
    "Remove from all security groups, distribution lists, and Teams channels",
    "Suspend Okta account — verify SSO access revoked across all apps",
    "Deactivate Slack account — transfer ownership of channels if channel admin",
    "Revoke GitHub/GitLab membership and remove from all repos",
    "Transfer OneDrive data to manager — set 30-day auto-delete",
    "Collect device (laptop + mobile) on last day — initiate MDM remote wipe",
    "Remove device from Jamf/Intune — archive asset in asset register as 'Decommissioned'",
    "Reclaim Microsoft 365, Okta, and Zoom licences within 24 hours",
    "Document in ITSM: date actioned, devices returned, data handover confirmed",
]

# ── Simulated asset register ─────────────────────────────────────────────────
ASSET_REGISTER = {}


def run_onboarding(platform, user, asset_id, as_json=False):
    """Execute full device onboarding + SaaS provisioning for a new joiner."""
    platform = platform.lower()
    if platform not in IMAGING_STEPS:
        raise ValueError(f"Unknown platform: {platform}. Choose from: macos, windows, ios")

    steps = [s.replace("{asset_id}", asset_id) for s in IMAGING_STEPS[platform]]
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = {
        "workflow": "ONBOARDING",
        "user": user,
        "asset_id": asset_id,
        "platform": platform.upper(),
        "started_at": timestamp,
        "imaging_steps": [{"step": i + 1, "action": s, "status": "COMPLETE"} for i, s in enumerate(steps)],
        "saas_provisioning": [{"step": i + 1, "action": s, "status": "COMPLETE"} for i, s in enumerate(SAAS_PROVISIONING)],
        "total_steps": len(steps) + len(SAAS_PROVISIONING),
        "estimated_time_mins": 45 if platform == "ios" else 90,
        "outcome": "SUCCESS",
        "summary": (
            f"Onboarding complete for {user} on {platform.upper()} device {asset_id}. "
            f"{len(steps)} imaging steps + {len(SAAS_PROVISIONING)} SaaS provisioning steps completed. "
            f"Device MDM-enrolled, software deployed, accounts active."
        ),
    }

    ASSET_REGISTER[asset_id] = {
        "asset_id": asset_id,
        "platform": platform.upper(),
        "assigned_to": user,
        "status": "Active",
        "enrolled_date": timestamp,
    }

    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n{'='*62}")
        print(f"  ONBOARDING: {user}  |  {platform.upper()}  |  {asset_id}")
        print(f"  Started: {timestamp}")
        print(f"\n  Imaging Steps ({len(steps)}):")
        for s in result["imaging_steps"]:
            print(f"    [{s['step']:02d}] [OK] {s['action']}")
        print(f"\n  SaaS Provisioning ({len(SAAS_PROVISIONING)} apps):")
        for s in result["saas_provisioning"]:
            print(f"    [{s['step']:02d}] [OK] {s['action']}")
        print(f"\n  {result['summary']}")
        print(f"  Estimated time: {result['estimated_time_mins']} minutes")
        print(f"{'='*62}")

    return result


def run_offboarding(user, asset_id, as_json=False):
    """Execute full offboarding workflow for a leaver."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = {
        "workflow": "OFFBOARDING",
        "user": user,
        "asset_id": asset_id,
        "started_at": timestamp,
        "offboarding_steps": [{"step": i + 1, "action": s, "status": "COMPLETE"} for i, s in enumerate(OFFBOARDING_STEPS)],
        "total_steps": len(OFFBOARDING_STEPS),
        "outcome": "SUCCESS",
        "summary": (
            f"Offboarding complete for {user}. Device {asset_id} wiped and returned to pool. "
            f"All accounts disabled, licences reclaimed, data transferred. "
            f"ITSM ticket closed with full audit trail."
        ),
    }

    if asset_id in ASSET_REGISTER:
        ASSET_REGISTER[asset_id]["status"] = "Decommissioned"
        ASSET_REGISTER[asset_id]["decommissioned_date"] = timestamp

    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n{'='*62}")
        print(f"  OFFBOARDING: {user}  |  Device: {asset_id}")
        print(f"  Started: {timestamp}")
        print(f"\n  Offboarding Steps ({len(OFFBOARDING_STEPS)}):")
        for s in result["offboarding_steps"]:
            print(f"    [{s['step']:02d}] [OK] {s['action']}")
        print(f"\n  {result['summary']}")
        print(f"{'='*62}")

    return result


def run_demo(as_json=False):
    """Demo: onboard three devices (macOS, Windows, iOS) then offboard one."""
    results = []
    results.append(run_onboarding("macos", "alice.smith", "MBA-LON-042", as_json=as_json))
    results.append(run_onboarding("windows", "bob.jones", "WIN-LON-019", as_json=as_json))
    results.append(run_onboarding("ios", "carol.white", "IPH-LON-007", as_json=as_json))
    results.append(run_offboarding("dave.brown", "MBA-LON-033", as_json=as_json))
    return results


def main():
    parser = argparse.ArgumentParser(description="Galaxy Digital Device Onboarding Automator")
    parser.add_argument("--demo", action="store_true", help="Run demo: 3 onboardings + 1 offboarding")
    parser.add_argument("--onboard", action="store_true", help="Run onboarding workflow")
    parser.add_argument("--offboard", action="store_true", help="Run offboarding workflow")
    parser.add_argument("--platform", choices=["macos", "windows", "ios"], help="Device platform")
    parser.add_argument("--user", help="User account (e.g. alice.smith)")
    parser.add_argument("--asset", help="Asset ID (e.g. MBA-LON-042)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output as JSON")
    args = parser.parse_args()

    if args.demo:
        run_demo(as_json=args.as_json)
    elif args.onboard:
        if not all([args.platform, args.user, args.asset]):
            parser.error("--onboard requires --platform, --user, and --asset")
        run_onboarding(args.platform, args.user, args.asset, as_json=args.as_json)
    elif args.offboard:
        if not all([args.user, args.asset]):
            parser.error("--offboard requires --user and --asset")
        run_offboarding(args.user, args.asset, as_json=args.as_json)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
