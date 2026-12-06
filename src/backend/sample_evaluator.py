
import json
import time
import uuid
import urllib.request
import urllib.error
from datetime import datetime, timezone

API_URL = "http://backend:8000/api/analyze"

sample_payload = {
    "call_id": f"VOXGUARD-DEMO-{uuid.uuid4().hex[:8].upper()}",
    "transcript": (
        "Agent: Our investment guarantees you a profit. "
        "You cannot lose money. "
        "Customer: Is this investment completely safe?"
    )
}


def main():
    print("VoxGuard AI - Automatic Sample Evaluation")
    print("-" * 45)

    # Wait for the backend to become available.
    for attempt in range(30):
        try:
            request = urllib.request.Request(
                API_URL,
                data=json.dumps(sample_payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

            with urllib.request.urlopen(request, timeout=10) as response:
                result = json.loads(response.read().decode("utf-8"))

            print("\nSample evaluation completed successfully.")
            print(json.dumps(result, indent=2))
            return

        except urllib.error.HTTPError as error:
            print(f"API returned HTTP {error.code}")
            print(error.read().decode("utf-8"))
            raise

        except (urllib.error.URLError, TimeoutError, OSError) as error:
            print(f"Waiting for backend ({attempt + 1}/30)...")
            time.sleep(2)

    raise RuntimeError("Backend did not become available in time.")


if __name__ == "__main__":
    main()
