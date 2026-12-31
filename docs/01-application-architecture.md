# TowDispatch: Application & Data Architecture Plan

## 1. System Overview & Goals
A local microservices sandbox simulating a real-time towing and roadside assistance dispatch platform. Designed to exercise end-to-end data plumbing (transactional storage, search indexing, event streaming, ETL, CI/CD, and observability) without complex domain modeling.

* **Core Entities:** `Trucks`, `Jobs`, `JobEvents`
* **Polyglot Service Split:**
  * **Java (Spring Boot):** Core transactional Dispatch API (PostgreSQL + Flyway + Spring Actuator metrics).
  * **Python (FastAPI & Workers):** Lightweight Search API, mock GPS telemetry generator, Kafka ETL consumer, and Elasticsearch schema scripts.
* **Datastores & Messaging:** PostgreSQL 16 (system of record), Elasticsearch 8 (geospatial & text search), Apache Kafka in KRaft mode (telemetry & domain events).

## 2. Data Architecture

### PostgreSQL (Transactional State)
* `trucks`: `id (UUID)`, `plate_number (VARCHAR)`, `truck_type (FLATBED | WHEEL_LIFT | HEAVY_DUTY)`, `status (AVAILABLE | BUSY | OFFLINE)`, `updated_at (TIMESTAMPTZ)`
* `jobs`: `id (UUID)`, `truck_id (UUID FK)`, `customer_name (VARCHAR)`, `issue_desc (TEXT)`, `pickup_lat (DOUBLE)`, `pickup_lon (DOUBLE)`, `status (PENDING | ASSIGNED | EN_ROUTE | COMPLETED)`, `created_at (TIMESTAMPTZ)`
* `job_events`: `id (UUID)`, `job_id (UUID FK)`, `event_type (VARCHAR)`, `payload (JSONB)`, `created_at (TIMESTAMPTZ)`

### Elasticsearch (Search & Geospatial)
* `tow-jobs-index`: Denormalized job records (`job_id`, `customer_name`, `issue_desc` [text], `pickup_location` [geo_point], `truck_plate`, `status`, `duration_seconds`, `completed_at`).
* `truck-locations-index`: Live coordinates per truck (`truck_id`, `plate_number`, `truck_type`, `status`, `location` [geo_point], `speed_mph`, `timestamp`).

### Kafka Topics (Phase 3)
* `truck.telemetry.raw`: High-frequency mock GPS & status pings from fleet vehicles.
* `dispatch.jobs.events`: Domain state changes emitted when jobs are created, assigned, or completed.
