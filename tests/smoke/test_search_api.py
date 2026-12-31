import urllib.request
import json
import sys
import os

BASE_URL = os.getenv("SEARCH_API_URL", "http://localhost:8081")


def get_json(path: str) -> dict:
    with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=5) as resp:
        assert resp.status == 200, f"HTTP {resp.status}"
        return json.loads(resp.read().decode())


def run_check():
    print(f"=== [SMOKE TEST] Search API ({BASE_URL}) ===")
    try:
        health = get_json("/health")
        assert health.get("status") == "ok"
        print(f"  [PASS] /health -> {health}")

        nearby = get_json("/trucks/nearby?lat=42.8745&lon=-71.1812&radius_mi=10&status=AVAILABLE")
        count = nearby.get("count", 0)
        print(f"  [PASS] /trucks/nearby (AVAILABLE within 10mi) -> {count} trucks found")
        for t in nearby.get("trucks", []):
            print(f"         - {t['plate_number']} ({t['truck_type']}) @ {t['distance_miles']} mi")

        jobs = get_json("/jobs/search?q=flat")
        print(f"  [PASS] /jobs/search?q=flat -> {jobs.get('count', 0)} jobs found")

        print("RESULT: PASS\n")
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        print("  [TIP]  Ensure port-forward is running: kubectl port-forward svc/search-api -n tow-dispatch 8081:80")
        print("RESULT: FAIL\n")
        return False


if __name__ == "__main__":
    sys.exit(0 if run_check() else 1)
