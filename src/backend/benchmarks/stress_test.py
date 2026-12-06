
import statistics
import time

from app.engines.rule_engine import analyze_conversation
from app.engines.context_engine import filter_contextual_violations


UNITS = [
    "I guarantee your investment will generate a fixed profit.",
    "There is absolutely no risk of losing your money.",
    "Please share your banking password to verify your account.",
    "All investments involve risk and returns are not guaranteed."
]

WORKLOADS = [10, 25, 50, 100, 200]
REPEATS = 5


def build_transcript(units):
    statements = UNITS * units
    return " ".join(statements)


def process_transcript(transcript):
    raw = analyze_conversation(transcript)
    return filter_contextual_violations(transcript, raw)


def main():
    print("\nVOXGUARD AI - BACKEND STRESS TEST")
    print("=" * 65)
    print(f"Runs per workload: {REPEATS}")
    print("Measurement: rule engine + context filtering")
    print("-" * 65)

    for units in WORKLOADS:
        transcript = build_transcript(units)

        # Warm-up run
        process_transcript(transcript)

        timings = []
        violation_count = 0

        for _ in range(REPEATS):
            start = time.perf_counter()
            violations = process_transcript(transcript)
            elapsed = time.perf_counter() - start

            timings.append(elapsed * 1000)
            violation_count = len(violations)

        median_ms = statistics.median(timings)
        characters = len(transcript)
        throughput = (
            characters / (median_ms / 1000)
            if median_ms > 0 else 0
        )

        print(f"\nWorkload: {units} units")
        print(f"Transcript size: {characters:,} characters")
        print(f"Detected violations: {violation_count}")
        print(f"Median processing time: {median_ms:.3f} ms")
        print(f"Throughput: {throughput:,.0f} characters/second")

    print("\n" + "=" * 65)
    print("STRESS TEST COMPLETED")


if __name__ == "__main__":
    main()
