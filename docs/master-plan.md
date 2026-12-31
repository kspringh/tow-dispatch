# TowDispatch: Local Microservices Lab — Master Architecture & Progress Log (12/29/2026)

## Project Status Summary
* **Phase 0 (Foundation, CI/CD & "Hello Tow Company"):** **COMPLETED**
* **Phase 1 (PostgreSQL, Elasticsearch & Schema Add/Drop Automation):** **COMPLETED**
* **Phase 2 (Spring Boot Dispatch API & Python Search API):** **NEXT / UPCOMING**
* **Phase 3 (Apache Kafka Streaming & ETL Workers):** **PLANNED**
* **Phase 4 (ArgoCD GitOps & Lightweight Ops UI):** **PLANNED**
* **Phase 5 (Prometheus & Grafana Observability):** **PLANNED**

---

## 1. System Overview & Goals `[LOCKED IN]`
A local microservices sandbox simulating a real-time towing and roadside assistance dispatch platform. Designed to exercise end-to-end data plumbing (transactional storage, search indexing, event streaming, ETL, CI/CD, and observability) without complex domain modeling.

* **Core Entities:** `Trucks`, `Jobs`, `JobEvents`
* **Polyglot Service Split:**
  * **Java (Spring Boot):** Core transactional Dispatch API (PostgreSQL + Flyway + Spring Actuator metrics).
  * **Python (FastAPI & Workers):** Lightweight Search API, mock GPS telemetry generator, Kafka ETL consumer, and Elasticsearch schema scripts.
* **Datastores & Messaging:** PostgreSQL 16 (system of record), Elasticsearch 8 (geospatial & text search), Apache Kafka in KRaft mode (telemetry & domain events).
* **Observability & CI/CD:** GitHub Actions → Private GHCR → Rancher Desktop (`k3s` + `dockerd`) → Prometheus + Grafana.

---

## 2. Infrastructure & CI/CD Architecture Decisions `[COMPLETED & LOCKED IN]`
* **Local Kubernetes Runtime:** **Rancher Desktop (`k3s` + `dockerd`/Moby)** on Windows 11 / WSL2. Matches work tooling, provides built-in Traefik Ingress and `local-path` storage provisioner, and maintains full Docker CLI compatibility.
* **WSL2 User & Filesystem:** Non-root user `kspringh` set as default in `/etc/wsl.conf` and added to the `docker` group. Code lives on native Linux ext4 (`~/dev/tow-dispatch`) rather than `/mnt/c` for fast Git/Docker performance and clean JetBrains WSL integration.
* **Repository Layout:** Monorepo (`tow-dispatch`) with isolated service subdirectories (`services/hello-tow-py`, `services/dispatch-api-java`, `services/search-api-py`) so PyCharm and IntelliJ can open individual service roots while sharing `.git`, `.github/workflows/`, and `k8s/`.
* **Container Registry:** **Private GitHub Container Registry (`ghcr.io`)**, authenticated in `k3s` via a `docker-registry` Secret (`ghcr-secret`) using a GitHub PAT with `read:packages`.
* **CI/CD Pipeline Lifecycle:**
  1. **PR Validation (CI):** GitHub Actions builds the Docker image on Pull Requests touching a service path to verify compilation/packaging without pushing.
  2. **Merge to `main` (CD):** GitHub Actions logs into `ghcr.io` using `GITHUB_TOKEN` (`packages: write`), tags the image with both the short commit SHA and `:latest`, and pushes to GHCR.
  3. **Local Deployment:** Rancher Desktop pulls the updated image from `ghcr.io` via `ghcr-secret`.

---

## 3. Data Architecture `[SCHEMA IMPLEMENTED IN PHASE 1]`

### PostgreSQL (Transactional State — Live in Cluster)
* `trucks`: `id (UUID)`, `plate_number (VARCHAR)`, `truck_type (FLATBED | WHEEL_LIFT | HEAVY_DUTY)`, `status (AVAILABLE | BUSY | OFFLINE)`, `updated_at (TIMESTAMPTZ)`
* `jobs`: `id (UUID)`, `truck_id (UUID FK)`, `customer_name (VARCHAR)`, `issue_desc (TEXT)`, `pickup_lat (DOUBLE)`, `pickup_lon (DOUBLE)`, `status (PENDING | ASSIGNED | EN_ROUTE | COMPLETED)`, `created_at (TIMESTAMPTZ)`
* `job_events`: `id (UUID)`, `job_id (UUID FK)`, `event_type (VARCHAR)`, `payload (JSONB)`, `created_at (TIMESTAMPTZ)`

### Elasticsearch (Search & Geospatial — Live in Cluster)
* `tow-jobs-index`: Denormalized job records (`job_id`, `customer_name`, `issue_desc` [text], `pickup_location` [geo_point], `truck_plate`, `status`, `duration_seconds`, `completed_at`).
* `truck-locations-index`: Live coordinates per truck (`truck_id`, `plate_number`, `truck_type`, `status`, `location` [geo_point], `speed_mph`, `timestamp`).

### Kafka Topics `[PLANNED — PHASE 3]`
* `truck.telemetry.raw`: High-frequency mock GPS & status pings from fleet vehicles.
* `dispatch.jobs.events`: Domain state changes emitted when jobs are created, assigned, or completed.

---

## 4. Phase 0: Foundation, CI/CD & "Hello Tow Company" `[COMPLETED]`

### Completed Checklist
- [x] **WSL2 Best-Practice User Setup:** Created non-root user `kspringh`, added to `sudo`, and configured `/etc/wsl.conf` (`default=kspringh`).
- [x] **Local Kubernetes Cluster Verification:** Installed Rancher Desktop on Windows 11 with `k3s` (`v1.36.1`) and `dockerd` (Moby) enabled; verified `kubectl get nodes` returns `Ready`.
- [x] **Monorepo Initialization:** Created `~/dev/tow-dispatch` on branch `main` with `.github/workflows/`, `services/hello-tow-py/`, and `k8s/apps/`.
- [x] **Python FastAPI Starter Service:** Built `services/hello-tow-py` (`app.py`, `requirements.txt`, `Dockerfile`) exposing `/` and `/health`.
- [x] **GitHub Actions CI/CD Pipeline:** Configured `.github/workflows/build-hello-tow.yml` to validate builds on PRs and push `:latest` + short-SHA tagged images to `ghcr.io` on push to `main`.
- [x] **Private GHCR Authentication & Deployment:** Created the `tow-dispatch` namespace, configured `ghcr-secret`, and deployed `k8s/apps/hello-tow.yaml`.

### Completion Recap & Gotchas Resolved
* **Outcome:** Verified working end-to-end (`hello-tow` pod reached `1/1 Running` with `0` restarts and returned the expected JSON payload).
* **Gotchas:**
  * GitHub PATs require the **`workflow`** scope whenever pushing changes to `.github/workflows/*.yml`.
  * Git `credential.helper store` only saves credentials after a successful push.

### Quick Start & Verify
```bash
kubectl get pods -n tow-dispatch
kubectl port-forward svc/hello-tow -n tow-dispatch 8080:80
# In a second terminal: curl http://localhost:8080
