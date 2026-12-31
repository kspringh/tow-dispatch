from fastapi import FastAPI, HTTPException, Query
from prometheus_fastapi_instrumentator import Instrumentator
import httpx
import os

app = FastAPI(title="TowDispatch - Search API")
Instrumentator().instrument(app).expose(app)

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://cluster.local")


@app.get("/health")
async def health_check():
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{ES_URL}/_cluster/health", timeout=3.0)
            return {"status": "ok", "elasticsearch": resp.json().get("status")}
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Elasticsearch unreachable: {str(e)}")


@app.get("/trucks/nearby")
async def find_nearby_trucks(
    lat: float = Query(42.8745, description="Pickup latitude (default: Hampstead, NH)"),
    lon: float = Query(-71.1812, description="Pickup longitude"),
    radius_mi: float = Query(10.0, description="Search radius in miles"),
    status: str | None = Query(None, description="Optional filter: AVAILABLE, BUSY, OFFLINE"),
):
    must_clauses = []
    if status:
        must_clauses.append({"term": {"status": status.upper()}})

    query_body = {
        "query": {
            "bool": {
                "must": must_clauses,
                "filter": {
                    "geo_distance": {
                        "distance": f"{radius_mi}mi",
                        "location": {"lat": lat, "lon": lon},
                    }
                },
            }
        },
        "sort": [
            {
                "_geo_distance": {
                    "location": {"lat": lat, "lon": lon},
                    "order": "asc",
                    "unit": "mi",
                }
            }
        ],
    }

    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{ES_URL}/truck-locations-index/_search", json=query_body, timeout=5.0)
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=resp.text)

        hits = resp.json().get("hits", {}).get("hits", [])
        results = []
        for hit in hits:
            doc = hit["_source"]
            doc["distance_miles"] = round(hit["sort"][0], 2) if hit.get("sort") else None
            results.append(doc)

        return {"count": len(results), "trucks": results}


@app.get("/jobs/search")
async def search_jobs(
    q: str = Query(..., description="Keyword search across customer_name and issue_desc"),
    status: str | None = Query(None, description="Optional filter: PENDING, ASSIGNED, EN_ROUTE, COMPLETED"),
):
    must_clauses = [
        {
            "multi_match": {
                "query": q,
                "fields": ["issue_desc^2", "customer_name"],
                "fuzziness": "AUTO",
            }
        }
    ]
    if status:
        must_clauses.append({"term": {"status": status.upper()}})

    query_body = {"query": {"bool": {"must": must_clauses}}}

    async with httpx.AsyncClient() as client:
        resp = await client.post(f"{ES_URL}/tow-jobs-index/_search", json=query_body, timeout=5.0)
        if resp.status_code != 200:
            raise HTTPException(status_code=resp.status_code, detail=resp.text)

        hits = resp.json().get("hits", {}).get("hits", [])
        return {"count": len(hits), "jobs": [hit["_source"] for hit in hits]}
