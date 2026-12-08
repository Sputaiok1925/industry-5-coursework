# LU4 Assignment 2 — Multi-tier computing architecture

The design covers three packaging cells with local vision inspection,
plant-wide monitoring at the fog tier, and cloud reporting. The diagram
shows devices, fog services and the WAN boundary.

![Three-cell edge, fog and cloud architecture](architecture.png)

Run the sizing model with Python 3.10 or later:

```sh
python sizing.py
```

`capacity.json` contains the output for nominal traffic, a 1.5× peak and
single-fog-node failure scenarios. These are engineering estimates based on
the assumptions in the script. Latency values represent planning budgets.
The model does not exercise production equipment or measure tail latency.
