import subprocess
import urllib.request
import json
import uuid
from datetime import datetime, timezone

TRUCKS = [
    ("NH-TOW-01", "FLATBED", "AVAILABLE", 42.8745, -71.1812),
    ("NH-TOW-02", "WHEEL_LIFT", "AVAILABLE", 42.8810, -71.1950),
    ("NH-TOW-03", "FLATBED", "BUSY", 42.8650, -71.1600),
    ("NH-TOW-04", "HEAVY_DUTY", "AVAILABLE", 42.8900, -71.2100),
    ("NH-TOW-05", "WHEEL_LIFT", "OFFLINE", 42.8500, -71.1700),
]

def run_psql(sql):
    cmd = [
        "kubectl", "exec", "-i", "-n", "tow-dispatch", "deploy/postgres", "--",
        "psql", "-U", "towadmin", "-d", "towdispatch", "-c", sql
    ]
    subprocess.run(cmd, check=True)

def index_es(index_name, doc_id, doc):
    req = urllib.request.Request(
        f"http://localhost:9200/{index_name}/_doc/{doc_id}",
        data=json.dumps(doc).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="PUT"
    )
    with urllib.request.urlopen(req) as resp:
        pass

if __name__ == "__main__":
    print("Seeding PostgreSQL & Elasticsearch...")
    now = datetime.now(timezone.utc).isoformat()
    for plate, t_type, status, lat, lon in TRUCKS:
        t_id = str(uuid.uuid4())
        run_psql(f"INSERT INTO trucks (id, plate_number, truck_type, status) VALUES ('{t_id}', '{plate}', '{t_type}', '{status}') ON CONFLICT (plate_number) DO NOTHING;")
        index_es("truck-locations-index", t_id, {
            "truck_id": t_id,
            "plate_number": plate,
            "truck_type": t_type,
            "status": status,
            "location": {"lat": lat, "lon": lon},
            "speed_mph": 0.0 if status != "BUSY" else 45.5,
            "timestamp": now
        })
    print("Seed complete!")
