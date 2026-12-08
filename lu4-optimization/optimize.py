"""Enumerate computing placements for a two-drive conveyor monitoring cell."""

import argparse
import csv
from itertools import product
from pathlib import Path


SERVICES = ("Filter", "Alarm", "Historian", "Reports")
CPU = (0.6, 0.8, 1.0, 1.6)  # vCPU reserved per service
# Site: capacity (vCPU), fixed EUR/month, EUR/vCPU/month, idle W, W/vCPU
SITES = {
    "Edge": (1.8, 18, 3, 8, 2.5),
    "Plant": (5.0, 58, 3, 25, 4),
    "Cloud": (8.0, 22, 12, 10, 3),
}
# Processing time (ms) per frame, or per ready batch for Reports.
PROCESS_MS = {
    "Edge": (5, 6, 7, 24),
    "Plant": (3, 4, 5, 16),
    "Cloud": (2, 3, 4, 10),
}
# Plant is on the path from the cell to the WAN. Bandwidth is shared
# across both directions. Each entry is (reserved Mbps, one-way ms).
LINKS = {"LAN": (15, 4), "WAN": (2.5, 28)}
# Source, destination, decimal kB per message, messages per second.
FLOWS = (
    ("Sensor", "Filter", 12, 50),
    ("Filter", "Alarm", 2, 50),
    ("Filter", "Historian", 2, 50),
    ("Historian", "Reports", 40, 1),
    ("Alarm", "Panel", 0.25, 50),
)
DEADLINE = {"Alarm": 35, "Historian": 100, "Reports": 300}
BUDGET = 95  # EUR/month
HOURS = 720  # 30-day month
ENERGY_REFERENCE = 30  # kWh/month for scoring


def path(source, target):
    pair = {source, target}
    if source == target:
        return ()
    return tuple(
        link for link, site in (("LAN", "Edge"), ("WAN", "Cloud"))
        if site in pair
    )


def evaluate(placement, wan_limit):
    site_of = dict(zip(SERVICES, placement))
    site_of.update(Sensor="Edge", Panel="Edge")
    links = {**LINKS, "WAN": (wan_limit, LINKS["WAN"][1])}
    traffic = dict.fromkeys(links, 0.0)
    transfer = {}
    for source, target, size_kb, rate_hz in FLOWS:
        route = path(site_of[source], site_of[target])
        for link in route:
            traffic[link] += size_kb * rate_hz * 8 / 1000
        # kB × 8 / Mbps is milliseconds with decimal units.
        transfer[source, target] = sum(
            links[link][1] + size_kb * 8 / links[link][0] for link in route
        )

    delay = {name: PROCESS_MS[site][index] for index, (name, site) in
             enumerate(zip(SERVICES, placement))}
    filtered = 1 + transfer["Sensor", "Filter"] + delay["Filter"]
    arrival = {}
    arrival["Alarm"] = (filtered + transfer["Filter", "Alarm"] + delay["Alarm"]
                        + transfer["Alarm", "Panel"])
    arrival["Historian"] = filtered + transfer["Filter", "Historian"] + delay["Historian"]
    # Reporting SLA starts when a rollup is ready in the historian.
    arrival["Reports"] = transfer["Historian", "Reports"] + delay["Reports"]

    cpu = {site: sum(load for host, load in zip(placement, CPU) if host == site)
           for site in SITES}
    cost = sum(fixed + unit * cpu[site]
               for site, (_, fixed, unit, _, _) in SITES.items() if cpu[site])
    power = sum(idle + unit * cpu[site]
                for site, (_, _, _, idle, unit) in SITES.items() if cpu[site])
    energy = power * HOURS / 1000
    violations = [f"{name} deadline" for name, limit in DEADLINE.items()
                  if arrival[name] > limit]
    violations += [f"{link} bandwidth" for link, (limit, _) in links.items()
                   if traffic[link] > limit + 1e-9]
    violations += [f"{site} CPU" for site, (limit, *_) in SITES.items()
                   if cpu[site] > limit + 1e-9]
    if cost > BUDGET:
        violations.append("monthly budget")

    score = 0.50 * arrival["Alarm"] / DEADLINE["Alarm"] + 0.25 * cost / BUDGET
    score += 0.25 * energy / ENERGY_REFERENCE
    result = dict(zip(SERVICES, placement))
    result.update({f"{name}_ms": round(value, 6) for name, value in arrival.items()})
    result.update(monthly_eur=round(cost, 6), monthly_kwh=round(energy, 6))
    result.update({f"{link}_mbps": round(value, 6) for link, value in traffic.items()})
    result.update({f"{site}_vcpu": round(value, 6) for site, value in cpu.items()})
    result.update(feasible=not violations, score=round(score, 9),
                  violations=", ".join(violations))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wan-mbps", type=float, default=LINKS["WAN"][0])
    parser.add_argument("--output", type=Path, default=Path("placements.csv"))
    args = parser.parse_args()
    if not 0 < args.wan_mbps < float("inf"):
        parser.error("--wan-mbps must be finite and positive")

    results = [evaluate(placement, args.wan_mbps)
               for placement in product(SITES, repeat=len(SERVICES))]
    results.sort(key=lambda result: (not result["feasible"], result["score"]))
    with args.output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, results[0].keys())
        writer.writeheader()
        writer.writerows(results)
    feasible = sum(result["feasible"] for result in results)
    print(f"{feasible}/{len(results)} feasible placements")
    print("Selected:", results[0] if feasible else "none")


if __name__ == "__main__":
    main()
