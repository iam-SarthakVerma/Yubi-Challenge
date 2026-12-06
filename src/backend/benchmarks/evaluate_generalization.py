
import json
import sys
from pathlib import Path
from collections import defaultdict

# Add backend directory to Python import path.
BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.engines.rule_engine import analyze_conversation
from app.engines.context_engine import filter_contextual_violations


DATASET_PATH = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path(__file__).with_name("generalization_cases.json")
)


def evaluate():
    cases = json.loads(DATASET_PATH.read_text(encoding="utf-8"))

    true_positive = 0
    false_positive = 0
    false_negative = 0
    exact_matches = 0

    policy_counts = defaultdict(
        lambda: {"tp": 0, "fp": 0, "fn": 0}
    )

    print("\nVOXGUARD AI — GENERALIZATION EVALUATION")
    print("=" * 55)

    for case in cases:
        transcript = case["text"]
        expected = set(case["expected"])

        raw_violations = analyze_conversation(transcript)
        violations = filter_contextual_violations(
            transcript, raw_violations
        )

        predicted = {v["policy"] for v in violations}

        tp = expected & predicted
        fp = predicted - expected
        fn = expected - predicted

        true_positive += len(tp)
        false_positive += len(fp)
        false_negative += len(fn)

        if expected == predicted:
            exact_matches += 1

        for policy in expected | predicted:
            if policy in expected and policy in predicted:
                policy_counts[policy]["tp"] += 1
            elif policy in predicted:
                policy_counts[policy]["fp"] += 1
            else:
                policy_counts[policy]["fn"] += 1

        status = "PASS" if expected == predicted else "MISS"

        print(f"\n[{status}] {case['id']}: {transcript}")
        print(f"  Expected:  {sorted(expected)}")
        print(f"  Predicted: {sorted(predicted)}")

    precision = (
        true_positive / (true_positive + false_positive)
        if true_positive + false_positive else 0
    )

    recall = (
        true_positive / (true_positive + false_negative)
        if true_positive + false_negative else 0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    accuracy = exact_matches / len(cases) if cases else 0

    print("\n" + "=" * 55)
    print("OVERALL RESULTS")
    print("=" * 55)
    print(f"Cases:              {len(cases)}")
    print(f"Exact matches:      {exact_matches}/{len(cases)}")
    print(f"Exact-match accuracy: {accuracy:.2%}")
    print(f"True positives:     {true_positive}")
    print(f"False positives:    {false_positive}")
    print(f"False negatives:    {false_negative}")
    print(f"Precision:          {precision:.2%}")
    print(f"Recall:             {recall:.2%}")
    print(f"F1-score:           {f1:.2%}")

    print("\nPER-POLICY RESULTS")
    for policy, counts in sorted(policy_counts.items()):
        tp = counts["tp"]
        fp = counts["fp"]
        fn = counts["fn"]

        p = tp / (tp + fp) if tp + fp else 0
        r = tp / (tp + fn) if tp + fn else 0
        score = 2 * p * r / (p + r) if p + r else 0

        print(
            f"{policy}: "
            f"Precision={p:.2%}, "
            f"Recall={r:.2%}, "
            f"F1={score:.2%}"
        )


if __name__ == "__main__":
    evaluate()
