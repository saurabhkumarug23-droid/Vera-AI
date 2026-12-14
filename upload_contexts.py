
import json
import ssl
import certifi
import time
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

BASE = "https://vera-ai-5ffi.onrender.com"
DATA_DIR = Path("expanded")

SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())

CONFIG = [
    ("categories", "category", "slug"),
    ("merchants", "merchant", "merchant_id"),
    ("customers", "customer", "customer_id"),
    ("triggers", "trigger", "id"),
]

def upload(scope, context_id, payload):
    body = {
        "scope": scope,
        "context_id": context_id,
        "version": 1,
        "payload": payload,
        "delivered_at": datetime.now(timezone.utc).isoformat()
    }

    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE}/v1/context",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(
        req, context=SSL_CONTEXT, timeout=30
    ) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    total = 0
    success = 0
    failed = 0

    for folder, scope, id_field in CONFIG:
        directory = DATA_DIR / folder
        files = sorted(directory.glob("*.json"))

        print(f"\nUploading {scope}: {len(files)} files")

        for file in files:
            total += 1

            try:
                with file.open("r", encoding="utf-8") as f:
                    payload = json.load(f)

                context_id = payload.get(id_field)

                if not context_id:
                    raise ValueError(f"Missing field: {id_field}")

                result = upload(scope, context_id, payload)

                if result.get("accepted"):
                    success += 1
                    print(f"OK  {context_id}")
                else:
                    failed += 1
                    print(f"FAIL {context_id}: {result}")

            except Exception as e:
                failed += 1
                print(f"ERROR {file.name}: {e}")

            time.sleep(0.11)

    print("\n========== UPLOAD SUMMARY ==========")
    print(f"Total:   {total}")
    print(f"Success: {success}")
    print(f"Failed:  {failed}")

    print("\nChecking deployed API health...")

    try:
        req = urllib.request.Request(f"{BASE}/v1/healthz")
        with urllib.request.urlopen(
            req, context=SSL_CONTEXT, timeout=30
        ) as response:
            print(response.read().decode("utf-8"))
    except Exception as e:
        print(f"Health check failed: {e}")

if __name__ == "__main__":
    main()
