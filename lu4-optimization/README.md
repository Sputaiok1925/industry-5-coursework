# LU4 — Computing architecture optimization

The model places four conveyor monitoring services on a cell edge computer,
a plant server, or a cloud instance. It evaluates all 81 combinations against
delay, link capacity, CPU, and budget limits, then ranks feasible placements
by alarm delay, monthly cost, and monthly compute energy.

Run with Python 3.10 or later. No third-party packages are required.

```sh
python optimize.py
python optimize.py --wan-mbps 0.6 --output placements-low-wan.csv
```

The CSV files list all placements and flag the constraints each infeasible
placement violates. Both runs use synthetic planning inputs defined in
`optimize.py`. The rated delays omit queueing, and the energy estimates cover
the computing nodes only.

At 2.5 Mbps WAN, the preferred deployment runs filtering and alarms at the
edge, with history and reporting in the cloud. At 0.6 Mbps, the plant server
takes over history and reporting in the preferred placement.
