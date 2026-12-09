"""Demonstrate the DPIA's weekly export rule with fictitious equipment events."""

import json
from collections import defaultdict
from datetime import date


MIN_DRIVES = 5


def count_band(count):
    if count < 10:
        return "5-9"
    if count < 20:
        return "10-19"
    return "20+"


def summarise(events):
    weeks = defaultdict(set)
    for event in events:
        if event["kind"] == "bearing_alert":
            year, week, _ = date.fromisoformat(event["date"]).isocalendar()
            weeks[year, week].add(event["asset"])

    return [
        {"iso_week": f"{year}-W{week:02d}", "alerted_drive_count_band": count_band(len(drives))}
        for (year, week), drives in sorted(weeks.items())
        if len(drives) >= MIN_DRIVES
    ]


def main():
    events = [
        {"kind": "bearing_alert", "asset": f"DR-{i:02}", "date": "2026-11-02"}
        for i in range(1, 7)
    ]
    events.extend({
        "kind": "bearing_alert", "asset": f"DR-{i:02}", "date": "2026-11-09"
    } for i in range(1, 3))
    # A duplicate alert and a separate local work-order record do not change the summary.
    events.extend((events[0], {"kind": "work_order", "technician_ref": "SYN-01"}))
    print(json.dumps(summarise(events), indent=2))


if __name__ == "__main__":
    main()
