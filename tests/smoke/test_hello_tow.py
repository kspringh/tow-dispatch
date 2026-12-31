import urllib.request
import urllib.error
import json
import sys
import os

BASE_URL = os.getenv("HELLO_TOW_URL", "http://localhost:8080")


def run_check():
    print(f"=== [SMOKE TEST] Hello Tow Service ({BASE_URL}) ===")
    try:
        with urllib.request.urlopen(f"{BASE_URL}/health", timeout=3) as resp:
            health = json.loads(resp.read().decode())
            assert resp.status == 200 and health.get("status") == "ok"
            print(f"  [PASS] /health -> {health}")

        with urllib.request.urlopen(f"{BASE_URL}/", timeout=3) as resp:
            root = json.loads(resp.read().decode())
            assert resp.status == 200 and "Hello Tow Company" in root.get("message", "")
            print(f"  [PASS] /       -> {root}")

        print("RESULT: PASS\n")
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        print("  [TIP]  Ensure port-forward is running: kubectl port-forward svc/hello-tow -n tow-dispatch 8080:80")
        print("RESULT: FAIL\n")
        return False


if __name__ == "__main__":
    sys.exit(0 if run_check() else 1)
