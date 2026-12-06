
import json
import time
import statistics
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed


BASE_URL = "http://127.0.0.1:8000"
TOTAL_REQUESTS = 100

CONCURRENCY_LEVELS = [1, 5, 10, 20]

TRANSCRIPT = (
    "Hello, welcome to our investment advisory service. "
    "We will explain the available investment options. "
    "Please review all terms and conditions carefully."
)


def percentile(values, percentile_value):
    if not values:
        return 0

    sorted_values = sorted(values)
    position = (len(sorted_values) - 1) * percentile_value / 100

    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)

    weight = position - lower

    return (
        sorted_values[lower] * (1 - weight)
        + sorted_values[upper] * weight
    )


def send_request(request_number):
    payload = {
        "call_id": f"LOAD-TEST-{request_number}",
        "transcript": TRANSCRIPT,
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        f"{BASE_URL}/api/analyze",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    start = time.perf_counter()

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response.read()
            success = response.status == 200

        return {
            "latency": time.perf_counter() - start,
            "success": success,
            "error": None,
        }

    except Exception as error:
        return {
            "latency": time.perf_counter() - start,
            "success": False,
            "error": str(error),
        }


def run_test(concurrency):
    print(f"\nTesting concurrency: {concurrency}")

    results = []
    start = time.perf_counter()

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [
            executor.submit(send_request, i)
            for i in range(TOTAL_REQUESTS)
        ]

        for future in as_completed(futures):
            results.append(future.result())

    total_time = time.perf_counter() - start

    successful = [r for r in results if r["success"]]
    failed = [r for r in results if not r["success"]]

    latencies = [r["latency"] for r in successful]

    print(f"Total requests: {TOTAL_REQUESTS}")
    print(f"Successful requests: {len(successful)}")
    print(f"Failed requests: {len(failed)}")
    print(f"Total test duration: {total_time:.2f} seconds")

    if latencies:
        print(
            f"Average latency: "
            f"{statistics.mean(latencies) * 1000:.2f} ms"
        )

        print(
            f"P95 latency: "
            f"{percentile(latencies, 95) * 1000:.2f} ms"
        )

        print(
            f"Throughput: "
            f"{len(successful) / total_time:.2f} requests/second"
        )

    if failed:
        print("First error:", failed[0]["error"])


def main():
    try:
        with urllib.request.urlopen(f"{BASE_URL}/", timeout=5) as response:
            if response.status != 200:
                print("Backend health check failed.")
                return

    except Exception as error:
        print("Backend is unavailable:", error)
        return

    print("=" * 55)
    print("VOXGUARD AI API LOAD TEST")
    print("=" * 55)
    print(f"Total requests per test: {TOTAL_REQUESTS}")

    for concurrency in CONCURRENCY_LEVELS:
        run_test(concurrency)

    print("\nBenchmark completed.")


if __name__ == "__main__":
    main()
