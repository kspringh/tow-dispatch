# TowDispatch - Phase 2 Execution & TODO Checklist

## Goal
Build and deploy the two core polyglot microservices—the **Java Spring Boot Dispatch API** (`services/dispatch-api-java`) backed by PostgreSQL and the **Python FastAPI Search API** (`services/search-api-py`) backed by Elasticsearch—complete with GitHub Actions CI/CD workflows, private GHCR images, and Rancher Desktop Kubernetes manifests.

---

## Architecture & Service Responsibilities
* **`dispatch-api-java` (Java 21 / Spring Boot 3.4):**
  * System of record API talking to `postgres.tow-dispatch.svc.cluster.local:5432`.
  * Manages `trucks` and `jobs` state transitions (`PENDING` → `ASSIGNED` → `EN_ROUTE` → `COMPLETED`) and writes audit rows to `job_events`.
  * Exposes `/actuator/health` and `/actuator/prometheus` for Phase 5 observability.
* **`search-api-py` (Python 3.12 / FastAPI):**
  * Read/query API talking to `elasticsearch.tow-dispatch.svc.cluster.local:9200`.
  * Exposes `/search/trucks/nearby` (`geo_distance` query) and `/search/jobs` (full-text + status filter queries), plus `/metrics` for Prometheus.

---

## Execution Checklist

### Step 1: Build & Deploy `search-api-py` (Python FastAPI + Elasticsearch)
- [ ] Scaffold `services/search-api-py/` (`app.py`, `requirements.txt`, `Dockerfile`).
- [ ] Implement `/health`, `/trucks/nearby?lat=...&lon=...&radius_mi=...`, and `/jobs/search?q=...`.
- [ ] Add `.github/workflows/build-search-api.yml` to build and push `ghcr.io/<username>/search-api-py`.
- [ ] Add `k8s/apps/search-api.yaml` (Deployment + ClusterIP Service) and deploy to `tow-dispatch`.
- [ ] Verify via port-forward (`kubectl port-forward svc/search-api -n tow-dispatch 8081:80`) against your seeded NH fleet.

### Step 2: Build & Deploy `dispatch-api-java` (Spring Boot + PostgreSQL)
- [ ] Scaffold `services/dispatch-api-java/` (Maven `pom.xml` with Spring Web, Spring Data JPA, PostgreSQL Driver, Actuator + Micrometer Prometheus, multi-stage `Dockerfile`).
- [ ] Implement entities & repositories for `Truck`, `Job`, and `JobEvent` mapped to our existing Flyway schema (`V1__init_tow_schema.sql`).
- [ ] Implement REST endpoints:
  * `GET /api/trucks` & `POST /api/trucks`
  * `POST /api/jobs` (creates `PENDING` tow request + `JOB_CREATED` event)
  * `PATCH /api/jobs/{id}/assign/{truckId}` (transitions job to `ASSIGNED`, truck to `BUSY`, logs `JOB_ASSIGNED`)
  * `PATCH /api/jobs/{id}/complete` (transitions job to `COMPLETED`, truck to `AVAILABLE`, logs `JOB_COMPLETED`)
- [ ] Add `.github/workflows/build-dispatch-api.yml` to run `mvn test` on PRs and push `ghcr.io/<username>/dispatch-api-java` on merge to `main`.
- [ ] Add `k8s/apps/dispatch-api.yaml` (reading `postgres-secret` env vars) and deploy to `tow-dispatch`.

### Step 3: End-to-End Phase 2 Verification
- [ ] Port-forward `dispatch-api` (`8082:80`) and `search-api` (`8081:80`).
- [ ] Create a mock breakdown job via `POST /api/jobs`, assign it to `NH-TOW-01`, and complete it.
- [ ] Query `psql` to verify `jobs`, `trucks`, and `job_events` updated transactionally.
- [ ] Query `search-api` (`/trucks/nearby?lat=42.8745&lon=-71.1812&radius_mi=5`) to verify spatial search returns your nearby NH trucks.
