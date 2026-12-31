import sys
import urllib.request
import urllib.error
import json

ES_URL = "http://localhost:9200"

INDICES = {
    "tow-jobs-index": {
        "mappings": {
            "properties": {
                "job_id": {"type": "keyword"},
                "customer_name": {"type": "text"},
                "issue_desc": {"type": "text"},
                "pickup_location": {"type": "geo_point"},
                "truck_plate": {"type": "keyword"},
                "status": {"type": "keyword"},
                "duration_seconds": {"type": "integer"},
                "completed_at": {"type": "date"}
            }
        }
    },
    "truck-locations-index": {
        "mappings": {
            "properties": {
                "truck_id": {"type": "keyword"},
                "plate_number": {"type": "keyword"},
                "truck_type": {"type": "keyword"},
                "status": {"type": "keyword"},
                "location": {"type": "geo_point"},
                "speed_mph": {"type": "float"},
                "timestamp": {"type": "date"}
            }
        }
    }
}

def request(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body else None
    headers = {"Content-Type": "application/json"} if body else {}
    req = urllib.request.Request(f"{ES_URL}/{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"{method} /{path} -> {resp.status}")
    except urllib.error.HTTPError as e:
        print(f"{method} /{path} -> {e.code}: {e.read().decode()}")

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "init"
    for index_name, mapping in INDICES.items():
        if action == "init":
            request("PUT", index_name, mapping)
        elif action == "drop":
            request("DELETE", index_name)
