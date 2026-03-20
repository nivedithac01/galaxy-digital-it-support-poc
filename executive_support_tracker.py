"""
executive_support_tracker.py — VIP/Executive Support Ticket Tracker
Simulates Galaxy Digital's white-glove executive support operations:
- SLA-aware ticket management for VIP users (P1/P2)
- On-call escalation workflow
- AV pre-check scheduler for executive meeting rooms
- Executive support SLA reporting

Usage:
  python executive_support_tracker.py --demo
  python executive_support_tracker.py --ticket "CEO laptop kernel panic" --user "CEO"
  python executive_support_tracker.py --av-check "Boardroom A"
  python executive_support_tracker.py --demo --json
"""

import argparse
import json
from datetime import datetime, timedelta

# ── SLA configuration (minutes) ─────────────────────────────────────────────
SLA_CONFIG = {
    "P1": {"response_mins": 15,  "resolution_mins": 60,   "label": "Critical (VIP/Exec)"},
    "P2": {"response_mins": 30,  "resolution_mins": 120,  "label": "High"},
    "P3": {"response_mins": 120, "resolution_mins": 480,  "label": "Medium"},
    "P4": {"response_mins": 480, "resolution_mins": 1440, "label": "Low"},
}

# ── VIP user registry ────────────────────────────────────────────────────────
VIP_USERS = {
    "CEO": {"name": "Michael Novogratz", "priority_override": "P1", "assigned_engineer": "On-Call Lead"},
    "CFO": {"name": "Head of Finance",   "priority_override": "P1", "assigned_engineer": "On-Call Lead"},
    "CTO": {"name": "Head of Technology","priority_override": "P1", "assigned_engineer": "Senior IT Engineer"},
    "MD":  {"name": "Managing Director", "priority_override": "P1", "assigned_engineer": "Senior IT Engineer"},
    "TRADER": {"name": "Senior Trader",  "priority_override": "P2", "assigned_engineer": "IT Support Analyst"},
}

# ── Meeting room AV pre-check templates ─────────────────────────────────────
AV_CHECKLIST = [
    "Display/projector powers on and shows correct input source",
    "Laptop HDMI/USB-C dongle connectivity verified",
    "Audio output working through room speakers",
    "Microphone pickup verified for remote participants",
    "Video conferencing platform (Teams/Zoom/Webex) test call completed",
    "Screen sharing functional from both macOS and Windows devices",
    "Dial-in number confirmed for external attendees",
    "Backup HDMI cable available in room",
    "Room calendar invite visible on room display panel",
    "Wi-Fi signal strength >= -65 dBm in room corners",
]

# ── Simulated open ticket queue ──────────────────────────────────────────────
DEMO_TICKETS = [
    {
        "id": "EX-001",
        "title": "CEO MacBook Pro kernel panic on startup",
        "user_role": "CEO",
        "device": "MacBook Pro 16-inch (2023)",
        "description": "Device panics immediately after logo screen. Occurred after macOS update overnight.",
        "created_at": datetime.now() - timedelta(minutes=8),
    },
    {
        "id": "EX-002",
        "title": "CFO unable to join Board Zoom call — audio not working",
        "user_role": "CFO",
        "device": "MacBook Air M2",
        "description": "Audio input/output not detected after docking station swap. Meeting starts in 12 minutes.",
        "created_at": datetime.now() - timedelta(minutes=5),
    },
    {
        "id": "EX-003",
        "title": "Boardroom A display not showing laptop feed",
        "user_role": "MD",
        "device": "Dell XPS 15 (Windows 11)",
        "description": "HDMI adaptor failing to output to boardroom display. Investor call in 20 minutes.",
        "created_at": datetime.now() - timedelta(minutes=3),
    },
    {
        "id": "EX-004",
        "title": "Senior Trader Bloomberg terminal connectivity lost",
        "user_role": "TRADER",
        "device": "Bloomberg Terminal (Windows)",
        "description": "Terminal disconnected from Bloomberg network. Trading activity impacted.",
        "created_at": datetime.now() - timedelta(minutes=15),
    },
    {
        "id": "EX-005",
        "title": "CTO Outlook not syncing calendar with iOS device",
        "user_role": "CTO",
        "device": "iPhone 15 Pro",
        "description": "Calendar events missing on iOS since Microsoft 365 conditional access policy update.",
        "created_at": datetime.now() - timedelta(minutes=45),
    },
]


def classify_ticket(ticket):
    """Classify ticket priority and assign engineer based on VIP user role."""
    vip = VIP_USERS.get(ticket["user_role"], {})
    priority = vip.get("priority_override", "P3")
    assigned = vip.get("assigned_engineer", "IT Support Analyst")
    sla = SLA_CONFIG[priority]
    created = ticket["created_at"]
    response_deadline = created + timedelta(minutes=sla["response_mins"])
    resolution_deadline = created + timedelta(minutes=sla["resolution_mins"])
    now = datetime.now()
    response_status = "BREACHED" if now > response_deadline else "WITHIN SLA"
    resolution_status = "AT RISK" if now > resolution_deadline - timedelta(minutes=15) else "WITHIN SLA"
    return {
        "ticket_id": ticket["id"],
        "title": ticket["title"],
        "user_role": ticket["user_role"],
        "user_name": VIP_USERS.get(ticket["user_role"], {}).get("name", "Unknown"),
        "device": ticket["device"],
        "priority": priority,
        "priority_label": sla["label"],
        "assigned_to": assigned,
        "response_deadline": response_deadline.strftime("%H:%M:%S"),
        "resolution_deadline": resolution_deadline.strftime("%H:%M:%S"),
        "response_sla_status": response_status,
        "resolution_sla_status": resolution_status,
        "recommended_action": _recommend_action(ticket, priority),
    }


def _recommend_action(ticket, priority):
    title_lower = ticket["title"].lower()
    if "kernel panic" in title_lower or "startup" in title_lower:
        return "Boot to recovery mode -> run fsck -> if persistent, swap device from hot-spare pool"
    if "audio" in title_lower or "zoom" in title_lower or "teams" in title_lower:
        return "Force-quit audio daemon (sudo killall coreaudiod) -> replug docking station -> test call"
    if "display" in title_lower or "hdmi" in title_lower or "boardroom" in title_lower:
        return "Try backup HDMI cable -> check display input source -> test alternate USB-C port"
    if "bloomberg" in title_lower or "terminal" in title_lower:
        return "Check Bloomberg network interface -> restart B-PIPE service -> escalate to Trading Ops"
    if "outlook" in title_lower or "calendar" in title_lower or "ios" in title_lower:
        return "Re-enrol device in Intune MDM -> re-add Exchange account -> verify conditional access policy"
    return "Engage on-call engineer immediately -> gather diagnostics -> escalate to senior engineer if unresolved in 10 mins"


def av_precheck(room_name):
    """Generate AV pre-check report for an executive meeting room."""
    result = {
        "room": room_name,
        "check_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "engineer": "IT Support Analyst",
        "status": "PASS",
        "checklist": [],
    }
    import random
    random.seed(hash(room_name) % 100)
    for item in AV_CHECKLIST:
        # Simulate: most checks pass, occasional warning
        status = "PASS"
        note = ""
        if random.random() < 0.1:
            status = "WARN"
            note = "Intermittent — recommend manual retest before meeting"
        result["checklist"].append({"check": item, "status": status, "note": note})
    warns = [c for c in result["checklist"] if c["status"] == "WARN"]
    result["status"] = "WARN" if warns else "PASS"
    result["warnings_count"] = len(warns)
    result["summary"] = (
        f"AV check PASSED for {room_name}. Room is meeting-ready."
        if not warns else
        f"AV check completed for {room_name} with {len(warns)} warning(s). Manual retest recommended."
    )
    return result


def print_ticket(classified):
    print(f"\n{'='*62}")
    print(f"  Ticket: {classified['ticket_id']}  [{classified['priority']} - {classified['priority_label']}]")
    print(f"  {classified['title']}")
    print(f"  User:   {classified['user_name']} ({classified['user_role']})")
    print(f"  Device: {classified['device']}")
    print(f"  Assigned: {classified['assigned_to']}")
    print(f"  Response deadline: {classified['response_deadline']}  [{classified['response_sla_status']}]")
    print(f"  Resolution deadline: {classified['resolution_deadline']}  [{classified['resolution_sla_status']}]")
    print(f"  Action: {classified['recommended_action']}")
    print(f"{'='*62}")


def print_av(av):
    print(f"\n{'='*62}")
    print(f"  AV Pre-Check: {av['room']}  [{av['status']}]")
    print(f"  Time: {av['check_time']}  |  Engineer: {av['engineer']}")
    print(f"  {av['summary']}")
    if av["checklist"]:
        print(f"\n  Checklist ({len(av['checklist'])} items):")
        for c in av["checklist"]:
            flag = "[WARN]" if c["status"] == "WARN" else "[OK]  "
            note = f" -- {c['note']}" if c["note"] else ""
            print(f"    {flag} {c['check']}{note}")
    print(f"{'='*62}")


def main():
    parser = argparse.ArgumentParser(description="Galaxy Digital Executive Support Tracker")
    parser.add_argument("--demo", action="store_true", help="Run all demo tickets")
    parser.add_argument("--ticket", help="Ticket title for single classification")
    parser.add_argument("--user", default="MD", help="User role (CEO/CFO/CTO/MD/TRADER)")
    parser.add_argument("--av-check", metavar="ROOM", help="Run AV pre-check for a room")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    if args.demo:
        results = [classify_ticket(t) for t in DEMO_TICKETS]
        if args.json:
            print(json.dumps(results, indent=2, default=str))
        else:
            print("\n--- Galaxy Digital Executive Support Tracker ---")
            for r in results:
                print_ticket(r)
    elif args.ticket:
        ticket = {
            "id": "EX-MANUAL",
            "title": args.ticket,
            "user_role": args.user.upper(),
            "device": "Unknown device",
            "description": args.ticket,
            "created_at": datetime.now(),
        }
        result = classify_ticket(ticket)
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print_ticket(result)
    elif args.av_check:
        result = av_precheck(args.av_check)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print_av(result)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
