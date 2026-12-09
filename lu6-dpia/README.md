# LU6 Assignment 1 — Data protection impact assessment

This coursework concerns predictive maintenance on a fictional packaging
line. The editable risk register records potential harm to workers, planned
controls and residual ratings. Ratings are likelihood times impact, each
on a 1–3 scale.

Run the export demonstration with Python 3.10 or later:

```sh
python weekly_summary.py
```

The script uses built-in synthetic events for one plant. It sends nothing
over the network. The output contains an ISO week and the band for the count
of distinct drives with alerts. A week with fewer than five such drives is
omitted. A work-order record with a technician reference is ignored. The
expected output is in `sample_output.json`.

The threshold demonstrates minimisation. It does not establish anonymity.
Any real release requires a review of linkage with other available records.
