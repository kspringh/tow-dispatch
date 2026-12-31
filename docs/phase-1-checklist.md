# TowDispatch - Phase 1 Execution & TODO Checklist

## Goal
Stand up persistent **PostgreSQL** and **Elasticsearch** instances inside the `tow-dispatch` Kubernetes namespace on Rancher Desktop, and build repeatable, automated **schema add/drop and seeding workflows** (`Makefile` + Flyway + Python scripts) without any application code bloat.

---

## Architecture & Tooling Decisions
* **PostgreSQL 16 (`postgres:16-alpine`):** System of record for transactional entities (`trucks`, `jobs`, `job_events`), backed by a `2Gi` PersistentVolumeClaim using Rancher Desktop's built-in `local-path` storage provisioner.
* **Elasticsearch 8 (`elasticsearch:8.17.0`):** Single-node development deployment (`discovery.type=single-node`, `xpack.security.enabled=false`, JVM heap capped at `512m`) for geospatial (`geo_point`) and full-text search.
* **Schema Management (Add/Drop):**
  * **Postgres:** **Flyway** (`flyway/flyway:10-alpine` via Docker) running versioned SQL migrations (`V1__init_tow_schema.sql`) for `migrate` (add) and `clean` (drop).
  * **Elasticsearch:** Python script (`scripts/elastic_schema.py`) using standard `urllib` (zero external dependencies) to create (`init`) and delete (`drop`) `tow-jobs-index` and `truck-locations-index`.

---

## Execution Checklist

### Step 1: Scaffold Phase 1 Directories & Manifests
- [ ] Create `k8s/infra/`, `migrations/postgres/`, and `scripts/` inside `~/dev/tow-dispatch`.
- [ ] Add `k8s/infra/postgres.yaml` (Secret, PVC, Deployment, ClusterIP Service).
- [ ] Add `k8s/infra/elasticsearch.yaml` (Deployment with `512m` heap limit, ClusterIP Service).

### Step 2: Deploy Datastores to Rancher Desktop
- [ ] Apply manifests via `make infra-up` (or `kubectl apply -f k8s/infra/`).
- [ ] Verify both pods reach `1/1 Running`:
  ```bash
  kubectl get pods -n tow-dispatch -w

