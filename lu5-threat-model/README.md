# LU5 — Threat modeling and risk assessment

This defensive design review covers the fictional three-cell packaging line
from LU4. It applies STRIDE to the trust boundaries in the diagram.

![Trust boundaries and labelled data flows](trust-boundaries.png)

`register.csv` is the editable risk register. Run `python score_register.py`
with Python 3.10 or later to validate its STRIDE coverage and rank the risks.
The score is likelihood times impact. Scores of 1–4 are low, 5–9 medium,
10–16 high and 17–25 critical. Residual scores assume the proposed controls
pass the listed checks and keep the original impact.

The inputs are design assumptions. The script calculates and validates
rankings locally and has no network or device dependencies.
