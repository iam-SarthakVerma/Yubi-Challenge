
import time
import statistics
import sys
import platform
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.engines.rule_engine import analyze_conversation
from app.engines.context_engine import filter_contextual_violations


def analyze_transcript(transcript):
    violations = analyze_conversation(transcript)
    return filter_contextual_violations(transcript, violations)


def percentile(values, percentile_value):
    sorted_values = sorted(values)
    index = int((percentile_value / 100) * (len(sorted_values) - 1))
    return sorted_values[index]


def run_once(transcript, iterations=5000):
    latencies = []

    for _ in range(iterations):
        start = time.perf_counter()
        analyze_transcript(transcript)
        latencies.append(time.perf_counter() - start)

    total_time = sum(latencies)

    return {
        "average": statistics.mean(latencies) * 1000,
        "p95": percentile(latencies, 95) * 1000,
        "throughput": iterations / total_time,
    }


def benchmark_category(name, transcript, iterations=5000, runs=3):
    results = []

    for _ in range(runs):
        # Warm-up
        for _ in range(100):
            analyze_transcript(transcript)

        results.append(run_once(transcript, iterations))

    print(f"\n{name}")
    print("-" * 45)
    print(f"Transcript length: {len(transcript):,} characters")
    print(f"Iterations per run: {iterations:,}")
    print(f"Runs: {runs}")
    print(
        f"Median average latency: "
        f"{statistics.median(r['average'] for r in results):.4f} ms"
    )
    print(
        f"Median P95 latency: "
        f"{statistics.median(r['p95'] for r in results):.4f} ms"
    )
    print(
        f"Median throughput: "
        f"{statistics.median(r['throughput'] for r in results):.2f} "
        "transcripts/second"
    )


def run_benchmark():
    short_transcript = (
        "Hello, how can I help you? "
        "We guarantee you a profit."
    )

    medium_transcript = (
        "Hello, welcome to our service. "
        "Please let me explain the investment details. "
        "We guarantee you a profit. "
        "You should review all associated risks. "
    ) * 8

    long_transcript = (
        "Welcome to our investment advisory service. "
        "We will explain the available investment options. "
        "Please review the terms and conditions carefully. "
        "Our team is available to answer your questions. "
    ) * 50

    print("=" * 55)
    print("VOXGUARD AI PERFORMANCE BENCHMARK")
    print("=" * 55)
    print(f"Python version: {platform.python_version()}")
    print(f"Platform: {platform.platform()}")

    benchmark_category("SHORT TRANSCRIPT", short_transcript)
    benchmark_category("MEDIUM TRANSCRIPT", medium_transcript)
    benchmark_category("LONG TRANSCRIPT", long_transcript)

    print("\n" + "=" * 55)
    print("Benchmark completed.")
    print("=" * 55)


if __name__ == "__main__":
    run_benchmark()
