"""Score the defensive STRIDE assessment for the coursework packaging line."""

import csv
from pathlib import Path


REGISTER = Path(__file__).with_name("register.csv")
STRIDE = set("STRIDE")


def band(score):
    if not 1 <= score <= 25:
        raise ValueError("A risk score must be between 1 and 25")
    if score >= 17:
        return "Critical"
    if score >= 10:
        return "High"
    if score >= 5:
        return "Medium"
    return "Low"


def load_register(path):
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    ids = set()
    covered = set()
    for row in rows:
        risk = row["id"]
        tags = set(row["stride"].split("/"))
        likelihood, impact, residual = (
            int(row[key]) for key in ("likelihood", "impact", "residual_likelihood")
        )
        if risk in ids or not tags <= STRIDE or not (1 <= residual <= likelihood <= 5 and 1 <= impact <= 5):
            raise ValueError(f"Invalid record {risk}")
        ids.add(risk)
        covered.update(tags)
        row.update(initial_score=likelihood * impact, residual_score=residual * impact)
    if covered != STRIDE:
        raise ValueError("The assessment must cover all six STRIDE categories")
    return sorted(rows, key=lambda row: (-row["initial_score"], -int(row["impact"]), row["id"]))


def main():
    for row in load_register(REGISTER):
        initial = row["initial_score"]
        residual = row["residual_score"]
        print(f"{row['id']}  {initial:2} {band(initial):8} -> {residual:2} {band(residual):8}  {row['threat']}")


if __name__ == "__main__":
    main()
