# LU2 Ass2 — Conveyor cell digital twin

This prototype replays simulated telemetry for two conveyor drives. It checks a bearing-condition rule, missing telemetry, recovery, duplicate samples and bad-quality readings. It uses only Python's standard library.

Run with Python 3.10 or later:

```sh
python twin_validation.py --self-test
```

In the demonstration, CV-01 raises an alert at 35 s and recovers at 53 s. CV-02 is marked stale at 46 s, then returns to normal at 53 s after fresh telemetry has resumed. The proposed plant integrations are described in the accompanying coursework report. The replay runs on synthetic data.
