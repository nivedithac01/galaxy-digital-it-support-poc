"""
saas_access_auditor.py — SaaS Access Audit & Orphaned Account Detector
Simulates Galaxy Digital's SaaS access management operations:
- Cross-platform access audit against HR active roster
- Orphaned account detection for off-boarded users
- Over-privileged access flagging
- Licence cost recovery reporting
- Remediation action plan generation

Usage:
  python saas_access_auditor.py --demo
  python saas_access_auditor.py --user "alice.smith"
  python saas_access_auditor.py --platform slack
  python saas_access_auditor.py --demo --json
"""

import argparse
import json
from datetime import datetime, timedelta

# ── Simulated SaaS platforms ─────────────────────────────────────────────────
PLATFORMS = {
    "microsoft365": {"name": "Microsoft 365", "monthly_cost_per_user": 32.90, "admin_url": "admin.microsoft.com"},
    "slack":        {"name": "Slack",          "monthly_cost_per_user": 12.50, "admin_url": "slack.com/admin"},
    "zoom":         {"name": "Zoom",           "monthly_cost_per_user": 13.33, "admin_url": "zoom.us/account"},
    "okta":         {"name": "Okta",           "monthly_cost_per_user": 8.00,  "admin_url": "okta.com/admin"},
    "github":       {"name": "GitHub",         "monthly_cost_per_user": 19.00, "admin_url": "github.com/orgs/galaxydigital"},
    "1password":    {"name": "1Password",      "monthly_cost_per_user": 7.99,  "admin_url": "1password.com/admin"},
    "jira":         {"name": "Jira",           "monthly_cost_per_user": 8.15,  "admin_url": "galaxydigital.atlassian.net"},
    "confluence":   {"name": "Confluence",     "monthly_cost_per_user": 5.75,  "admin_url": "galaxydigital.atlassian.net"},
}

# ── Simulated HR roster (active employees) ───────────────────────────────────
HR_ACTIVE_ROSTER = {
    "alice.smith", "bob.jones", "carol.white", "diana.lee",
    "evan.chen", "fiona.patel", "george.kim", "hannah.taylor",
    "ivan.russo", "julia.mart", "kevin.obi", "laura.bass",
    "mike.ford", "nina.santos", "oscar.wade", "petra.novak",
}

# ── Simulated SaaS access records ────────────────────────────────────────────
# Format: platform -> list of {user, access_level, last_active, licence_tier}
SAAS_ACCESS = {
    "microsoft365": [
        {"user": "alice.smith",  "access_level": "User",  "last_active": datetime.now() - timedelta(days=1),  "licence_tier": "E3"},
        {"user": "bob.jones",    "access_level": "User",  "last_active": datetime.now() - timedelta(days=2),  "licence_tier": "E3"},
        {"user": "dave.brown",   "access_level": "Admin", "last_active": datetime.now() - timedelta(days=45), "licence_tier": "E5"},
        {"user": "emily.clark",  "access_level": "User",  "last_active": datetime.now() - timedelta(days=92), "licence_tier": "E3"},
        {"user": "frank.miller", "access_level": "User",  "last_active": datetime.now() - timedelta(days=18), "licence_tier": "E3"},
        {"user": "carol.white",  "access_level": "User",  "last_active": datetime.now() - timedelta(days=0),  "licence_tier": "E3"},
    ],
    "slack": [
        {"user": "alice.smith",  "access_level": "Member", "last_active": datetime.now() - timedelta(days=0),  "licence_tier": "Pro"},
        {"user": "dave.brown",   "access_level": "Member", "last_active": datetime.now() - timedelta(days=60), "licence_tier": "Pro"},
        {"user": "emily.clark",  "access_level": "Admin",  "last_active": datetime.now() - timedelta(days=88), "licence_tier": "Pro"},
        {"user": "george.kim",   "access_level": "Member", "last_active": datetime.now() - timedelta(days=3),  "licence_tier": "Pro"},
        {"user": "henry.watts",  "access_level": "Member", "last_active": datetime.now() - timedelta(days=120),"licence_tier": "Pro"},
    ],
    "github": [
        {"user": "alice.smith",  "access_level": "Member", "last_active": datetime.now() - timedelta(days=5),  "licence_tier": "Enterprise"},
        {"user": "ivan.russo",   "access_level": "Owner",  "last_active": datetime.now() - timedelta(days=1),  "licence_tier": "Enterprise"},
        {"user": "dave.brown",   "access_level": "Member", "last_active": datetime.now() - timedelta(days=50), "licence_tier": "Enterprise"},
        {"user": "jake.nolan",   "access_level": "Member", "last_active": datetime.now() - timedelta(days=200),"licence_tier": "Enterprise"},
    ],
    "okta": [
        {"user": "alice.smith",  "access_level": "User",  "last_active": datetime.now() - timedelta(days=1),  "licence_tier": "Standard"},
        {"user": "dave.brown",   "access_level": "User",  "last_active": datetime.now() - timedelta(days=45), "licence_tier": "Standard"},
        {"user": "carol.white",  "access_level": "User",  "last_active": datetime.now() - timedelta(days=2),  "licence_tier": "Standard"},
        {"user": "emily.clark",  "access_level": "Admin", "last_active": datetime.now() - timedelta(days=95), "licence_tier": "Standard"},
    ],
}


def audit_platform(platform_key, stale_days_threshold=30):
    """Audit a single SaaS platform for orphaned and stale accounts."""
    if platform_key not in SAAS_ACCESS:
        return {"error": f"No access data for platform: {platform_key}"}

    platform_info = PLATFORMS.get(platform_key, {"name": platform_key, "monthly_cost_per_user": 0})
    records = SAAS_ACCESS[platform_key]
    findings = []

    for rec in records:
        user = rec["user"]
        days_inactive = (datetime.now() - rec["last_active"]).days
        is_orphaned = user not in HR_ACTIVE_ROSTER
        is_stale = days_inactive >= stale_days_threshold
        is_over_privileged = (rec["access_level"] in ("Admin", "Owner") and is_orphaned)

        if is_orphaned or is_stale:
            risk = "CRITICAL" if is_orphaned and rec["access_level"] in ("Admin", "Owner") else \
                   "HIGH" if is_orphaned else \
                   "MEDIUM" if is_stale else "LOW"
            findings.append({
                "user": user,
                "platform": platform_info["name"],
                "access_level": rec["access_level"],
                "licence_tier": rec["licence_tier"],
                "days_inactive": days_inactive,
                "orphaned": is_orphaned,
                "stale": is_stale,
                "over_privileged": is_over_privileged,
                "risk": risk,
                "monthly_cost": platform_info["monthly_cost_per_user"],
                "recommended_action": _remediation_action(is_orphaned, is_stale, rec["access_level"], days_inactive),
            })

    total_monthly_waste = sum(f["monthly_cost"] for f in findings if f["orphaned"])
    return {
        "platform": platform_info["name"],
        "total_accounts_audited": len(records),
        "findings_count": len(findings),
        "orphaned_accounts": sum(1 for f in findings if f["orphaned"]),
        "stale_accounts": sum(1 for f in findings if f["stale"] and not f["orphaned"]),
        "monthly_licence_waste": round(total_monthly_waste, 2),
        "annual_licence_waste": round(total_monthly_waste * 12, 2),
        "findings": findings,
    }


def _remediation_action(orphaned, stale, access_level, days_inactive):
    if orphaned and access_level in ("Admin", "Owner"):
        return f"URGENT: Revoke {access_level} access immediately — off-boarded user retains elevated privileges"
    if orphaned:
        return f"Disable account and reclaim licence — user off-boarded ({days_inactive} days ago)"
    if stale and days_inactive >= 90:
        return f"Suspend account — {days_inactive} days inactive, investigate before disabling"
    return f"Flag for access review — {days_inactive} days inactive, confirm with user's manager"


def audit_all(as_json=False):
    """Run audit across all platforms and generate consolidated report."""
    platform_results = {}
    for pk in SAAS_ACCESS:
        platform_results[pk] = audit_platform(pk)

    total_orphaned = sum(r["orphaned_accounts"] for r in platform_results.values())
    total_stale = sum(r["stale_accounts"] for r in platform_results.values())
    total_monthly_waste = sum(r["monthly_licence_waste"] for r in platform_results.values())
    total_findings = sum(r["findings_count"] for r in platform_results.values())

    report = {
        "audit_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "platforms_audited": len(platform_results),
        "total_findings": total_findings,
        "total_orphaned_accounts": total_orphaned,
        "total_stale_accounts": total_stale,
        "total_monthly_licence_waste": round(total_monthly_waste, 2),
        "total_annual_licence_waste": round(total_monthly_waste * 12, 2),
        "platform_breakdown": platform_results,
        "summary": (
            f"Audit complete across {len(platform_results)} platforms. "
            f"Found {total_orphaned} orphaned accounts ({total_monthly_waste:.2f}/month in wasted licences) "
            f"and {total_stale} stale accounts requiring review."
        ),
    }

    if as_json:
        print(json.dumps(report, indent=2, default=str))
    else:
        print(f"\n{'='*62}")
        print(f"  Galaxy Digital SaaS Access Audit Report")
        print(f"  Date: {report['audit_date']}")
        print(f"  Platforms audited: {report['platforms_audited']}")
        print(f"  Total findings: {total_findings}")
        print(f"  Orphaned accounts: {total_orphaned}  |  Stale accounts: {total_stale}")
        print(f"  Monthly licence waste: GBP {total_monthly_waste:.2f}  |  Annual: GBP {total_monthly_waste*12:.2f}")
        print(f"\n  Platform Breakdown:")
        for pk, r in platform_results.items():
            print(f"    {r['platform']:20s}  Orphaned: {r['orphaned_accounts']}  Stale: {r['stale_accounts']}  Waste/mo: {r['monthly_licence_waste']:.2f}")
            for f in r["findings"]:
                flag = "[CRIT]" if f["risk"] == "CRITICAL" else "[HIGH]" if f["risk"] == "HIGH" else "[MED] "
                print(f"      {flag} {f['user']:20s}  {f['access_level']:8s}  inactive:{f['days_inactive']:3d}d  -> {f['recommended_action']}")
        print(f"\n  {report['summary']}")
        print(f"{'='*62}")

    return report


def audit_user(username, as_json=False):
    """Check a specific user's access across all platforms."""
    user_findings = {}
    for pk, records in SAAS_ACCESS.items():
        for rec in records:
            if rec["user"] == username:
                platform_info = PLATFORMS.get(pk, {"name": pk})
                days_inactive = (datetime.now() - rec["last_active"]).days
                user_findings[pk] = {
                    "platform": platform_info["name"],
                    "access_level": rec["access_level"],
                    "licence_tier": rec["licence_tier"],
                    "days_inactive": days_inactive,
                    "in_hr_roster": username in HR_ACTIVE_ROSTER,
                }

    result = {
        "user": username,
        "active_in_hr": username in HR_ACTIVE_ROSTER,
        "platforms_with_access": list(user_findings.keys()),
        "access_count": len(user_findings),
        "access_detail": user_findings,
    }

    if as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n{'='*62}")
        hr_status = "ACTIVE (in HR roster)" if result["active_in_hr"] else "OFF-BOARDED (not in HR roster)"
        print(f"  User Access Audit: {username}")
        print(f"  HR Status: {hr_status}")
        print(f"  Active on {len(user_findings)} platform(s):")
        for pk, detail in user_findings.items():
            print(f"    {detail['platform']:20s}  [{detail['access_level']:8s}]  last active: {detail['days_inactive']}d ago")
        if not result["active_in_hr"] and user_findings:
            print(f"\n  WARNING: Off-boarded user still has access on {len(user_findings)} platform(s).")
            print(f"  Recommended: Revoke all access and reclaim licences immediately.")
        print(f"{'='*62}")

    return result


def main():
    parser = argparse.ArgumentParser(description="Galaxy Digital SaaS Access Auditor")
    parser.add_argument("--demo", action="store_true", help="Run full audit across all platforms")
    parser.add_argument("--user", help="Audit a specific user across all platforms")
    parser.add_argument("--platform", choices=list(SAAS_ACCESS.keys()), help="Audit a specific platform")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output as JSON")
    args = parser.parse_args()

    if args.demo:
        audit_all(as_json=args.as_json)
    elif args.user:
        audit_user(args.user, as_json=args.as_json)
    elif args.platform:
        result = audit_platform(args.platform)
        if args.as_json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n{'='*62}")
            print(f"  Platform Audit: {result['platform']}")
            print(f"  Accounts audited: {result['total_accounts_audited']}")
            print(f"  Findings: {result['findings_count']}")
            print(f"  Orphaned: {result['orphaned_accounts']}  |  Monthly waste: GBP {result['monthly_licence_waste']:.2f}")
            for f in result["findings"]:
                flag = "[CRIT]" if f["risk"] == "CRITICAL" else "[HIGH]" if f["risk"] == "HIGH" else "[MED] "
                print(f"    {flag} {f['user']:20s}  {f['access_level']:8s}  {f['days_inactive']}d inactive  -> {f['recommended_action']}")
            print(f"{'='*62}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
