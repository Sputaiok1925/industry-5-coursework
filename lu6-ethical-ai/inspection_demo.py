"""Demonstrate the inspection policy on synthetic scores and package labels."""

import json


VARIANTS = ("matte", "glossy")
DEADLINE_MS = 50
PASS_MAX = 0.20
FLAG_MIN = 0.80
MIN_PER_CLASS = 200
MISS_MAX = 0.02
REVIEW_MAX = 0.12
GAP_MAX = 0.02


def decide(variant, score, elapsed_ms, *, cameras_ready=True, approved_model=True):
    """Return a recommendation and its reason for the operator display."""
    if variant not in VARIANTS:
        return "HOLD", "Unsupported packaging finish"
    if not cameras_ready or not approved_model or not 0 <= elapsed_ms <= DEADLINE_MS:
        return "HOLD", "Inspection unavailable or late"
    if score is None or not 0 <= score <= 1:
        return "HOLD", "Missing or invalid inspection score"
    if score <= PASS_MAX:
        return "PASS_CANDIDATE", "Score at or below the pass cutoff"
    if score >= FLAG_MIN:
        return "REVIEW", "Suspected seal defect"
    return "REVIEW", "Score between pass and flag cutoffs"


def audit(variant, score_groups):
    # Each synthetic group is (reference label, supplied score, count).
    defective = good = misses = good_reviews = 0
    for label, score, count in score_groups:
        result, _ = decide(variant, score, 35)
        if label == "defective":
            defective += count
            misses += count if result == "PASS_CANDIDATE" else 0
        else:
            good += count
            good_reviews += count if result != "PASS_CANDIDATE" else 0

    miss_rate = misses / defective if defective else None
    review_rate = good_reviews / good if good else None
    gates_met = (defective >= MIN_PER_CLASS and good >= MIN_PER_CLASS
                 and miss_rate <= MISS_MAX and review_rate <= REVIEW_MAX)
    return {
        "defective": defective, "good": good, "defective_pass_candidates": misses,
        "good_routed_to_review": good_reviews, "miss_rate": miss_rate,
        "good_review_rate": review_rate, "cohort_gates_met": gates_met,
    }


def main():
    cases = {
        "matte": [("defective", 0.10, 2), ("defective", 0.90, 198),
                  ("good", 0.10, 186), ("good", 0.50, 14)],
        "glossy": [("defective", 0.10, 12), ("defective", 0.90, 188),
                   ("good", 0.10, 180), ("good", 0.50, 20)],
    }
    cohorts = {variant: audit(variant, cases[variant]) for variant in VARIANTS}
    rates = [row["miss_rate"] for row in cohorts.values()]
    gap = round(max(rates) - min(rates), 12) if None not in rates else None
    ready = all(row["cohort_gates_met"] for row in cohorts.values()) and gap <= GAP_MAX
    print(json.dumps({
        "cohorts": cohorts, "miss_rate_gap": gap,
        "release_recommendation": "PROCEED_TO_HUMAN_REVIEW" if ready else "MANUAL_ONLY",
        "examples": {
            "uncertain": decide("matte", 0.50, 35),
            "late": decide("matte", 0.10, 51),
            "unsupported_finish": decide("unseen", 0.10, 35),
        },
    }, indent=2))


if __name__ == "__main__":
    main()
