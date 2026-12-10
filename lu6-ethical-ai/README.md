# LU6 Assignment 2 — Ethical AI quality inspection

The design covers product-only seal inspection on a fictional packaging line.
The demonstration applies a release and triage policy to synthetic scores.
It does not train a model, process images or connect to a controller.

Run with Python 3.10 or later:

```sh
python inspection_demo.py
```

In the demonstration, glossy packages have a 6% missed-defect rate versus
1% for matte packages. The five-percentage-point gap exceeds the proposed
two-point limit, so the recommendation is manual inspection. The numbers
illustrate the checks. They do not measure performance on real packages.
