import urllib.request
import urllib.error
import json
import sys
import os

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")


def get_json(path: str) -> dict:
    with urllib.request.urlopen(f"{ES_URL}{path}", timeout=3) as resp:
        return json.loads(resp.read().decode())


def run_check():
    print(f"=== [SMOKE TEST] Elasticsearch ({ES_URL}) ===")
    try:
        health = get_json("/_cluster/health")
        status = health.get("status")
        assert status in ("green", "yellow"), f"Unexpected cluster status: {status}"
        print(f"  [PASS] Cluster health -> status={status}, nodes={health.get('number_of_nodes')}")

        for index_name in ["truck-locations-index", "tow-jobs-index"]:
            count_resp = get_json(f"/{index_name}/_count")
            print(f"  [PASS] Index '{index_name}' exists -> {count_resp.get('count')} docs")

        search_resp = get_json("/truck-locations-index/_search?size=2")
        hits = search_resp.get("hits", {}).get("hits", [])
        for h in hits:
            src = h["_source"]
            print(f"  [INFO] Sample doc -> {src.get('plate_number')} @ {src.get('location')} ({src.get('status')})")

        print("RESULT: PASS\n")
        return True
    except Exception as e:
        print(f"  [FAIL] {e}")
        print("  [TIP]  Ensure port-forward is running: kubectl port-forward --address 0.0.0.0 svc/elasticsearch -n tow-dispatch 9200:9200")
        print("RESULT: FAIL\n")
        return False


if __name__ == "__main__":
    sys.exit(0 if run_check() else 1)
