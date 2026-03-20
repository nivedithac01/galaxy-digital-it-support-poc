# Galaxy Digital IT Ops Toolkit

A Python toolkit demonstrating IT support engineering capabilities for an early-career deskside and executive support role at a digital assets trading firm. Built to showcase skills relevant to the **IT Support Engineer (Analyst)** role at **Galaxy Digital Services**.

---

## Tools

### `executive_support_tracker.py` — VIP/Executive Support Tracker
SLA-aware ticket manager for Galaxy Digital's white-glove executive support operations. Classifies P1/P2 tickets for VIP users (CEO, CFO, CTO, MD, traders), monitors SLA breach risk, assigns on-call engineers, and generates AV pre-check reports for boardrooms and investor meeting rooms.

**Capabilities:** Priority classification, SLA deadline monitoring, escalation routing, AV health checks

```bash
# Demo all executive tickets
python executive_support_tracker.py --demo

# Classify a specific ticket
python executive_support_tracker.py --ticket "CEO MacBook kernel panic" --user CEO

# Run AV pre-check for a meeting room
python executive_support_tracker.py --av-check "Boardroom A"

# JSON output
python executive_support_tracker.py --demo --json
```

---

### `device_onboarding_automator.py` — Device Provisioning & Onboarding Engine
End-to-end device imaging, MDM enrolment, and SaaS provisioning workflow for macOS, Windows, and iOS. Covers the full Galaxy Digital device lifecycle: Apple Configurator/DEP/Jamf for macOS, SCCM/Autopilot/Intune for Windows, ABM/Jamf MDM for iOS — plus offboarding wipe and decommission workflow.

**Capabilities:** Platform-specific imaging checklists, MDM enrolment steps, SaaS account provisioning, leaver offboarding

```bash
# Demo: 3 onboardings + 1 offboarding
python device_onboarding_automator.py --demo

# Onboard a specific device
python device_onboarding_automator.py --onboard --platform macos --user alice.smith --asset MBA-LON-042
python device_onboarding_automator.py --onboard --platform windows --user bob.jones --asset WIN-LON-019
python device_onboarding_automator.py --onboard --platform ios --user carol.white --asset IPH-LON-007

# Offboard a leaver
python device_onboarding_automator.py --offboard --user dave.brown --asset MBA-LON-033

# JSON output
python device_onboarding_automator.py --demo --json
```

---

### `saas_access_auditor.py` — SaaS Access Audit & Orphaned Account Detector
Cross-platform SaaS access audit engine. Compares active accounts on Microsoft 365, Slack, GitHub, Okta, Jira, Confluence, Zoom, and 1Password against the HR active roster. Flags orphaned accounts (off-boarded users with live access), stale accounts (inactive >30 days), and over-privileged users. Calculates licence waste and generates remediation actions.

**Capabilities:** Orphaned account detection, stale access flagging, privilege escalation detection, licence cost recovery reporting

```bash
# Full audit across all platforms
python saas_access_auditor.py --demo

# Audit a specific user
python saas_access_auditor.py --user dave.brown

# Audit a specific platform
python saas_access_auditor.py --platform slack
python saas_access_auditor.py --platform github

# JSON output
python saas_access_auditor.py --demo --json
```

---

## Skills Demonstrated

| Skill | Where Used |
|---|---|
| macOS/Windows/iOS imaging & MDM | `device_onboarding_automator.py` platform checklists |
| Intune, Jamf, Apple DEP/ABM | `device_onboarding_automator.py` enrolment steps |
| Microsoft 365 administration | `saas_access_auditor.py` M365 audit + `device_onboarding_automator.py` SaaS provisioning |
| Entra ID / Azure AD | `device_onboarding_automator.py` user provisioning + offboarding |
| SaaS access management | `saas_access_auditor.py` cross-platform orphan detection |
| Onboarding/offboarding workflow | `device_onboarding_automator.py` full lifecycle |
| Asset tracking | `device_onboarding_automator.py` asset register |
| Executive/VIP white-glove support | `executive_support_tracker.py` SLA-aware P1/P2 routing |
| AV/conference room support | `executive_support_tracker.py` AV pre-check scheduler |
| SLA management (ITSM) | `executive_support_tracker.py` deadline monitoring |
| Scripting automation (Python) | All three modules |

---

## Requirements

```
Python 3.8+
No external dependencies — standard library only
```

---

*Portfolio project for Niveditha Cherukuri — IT Support Engineer (Analyst) application, Galaxy Digital Services 2026.*
