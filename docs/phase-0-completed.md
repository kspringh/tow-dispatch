# TowDispatch - Phase 0 Execution & TODO Checklist (Completed)

## Goal
Establish a repeatable, production-like local Kubernetes + CI/CD development loop on Windows 11 / WSL2 using Rancher Desktop (`k3s` + `dockerd`), GitHub Actions, and Private GitHub Container Registry (GHCR), culminating in a live `"Hello Tow Company"` Python microservice.

---

## Completed Tasks
- [x] **WSL2 Best-Practice User Setup:** Created non-root user `kspringh`, added to `sudo`, and configured `/etc/wsl.conf` (`default=kspringh`) so all Docker, Kubernetes, and IDE operations run without root permission friction.
- [x] **Local Kubernetes Cluster Verification:** Installed Rancher Desktop on Windows 11 with `k3s` (`v1.36.1`) and `dockerd` (Moby) enabled, and verified `kubectl get nodes` returns `Ready`.
- [x] **Monorepo Initialization:** Created `~/dev/tow-dispatch` on branch `main` with separate directories for `.github/workflows/`, `services/hello-tow-py/`, and `k8s/apps/`.
- [x] **Python FastAPI Starter Service:** Built `services/hello-tow-py` (`app.py`, `requirements.txt`, `Dockerfile`) exposing `/` and `/health`.
- [x] **GitHub Actions CI/CD Pipeline:** Configured `.github/workflows/build-hello-tow.yml` to validate builds on Pull Requests and push `:latest` + short-SHA tagged images to `ghcr.io` on merge/push to `main`.
- [x] **Private GHCR Authentication & Deployment:** Created the `tow-dispatch` Kubernetes namespace, configured `ghcr-secret` (`docker-registry` secret with a `read:packages` PAT), and deployed `k8s/apps/hello-tow.yaml`.

---

## Phase 0 Completion Recap
* **What We Built:** An end-to-end automated pipeline connecting local IDE development (`~/dev/tow-dispatch`) to a private GitHub repository (`tow-dispatch`), GitHub Actions CI/CD, Private GHCR (`ghcr.io/<username>/hello-tow-py`), and a local Rancher Desktop `k3s` cluster.
* **Verification Status:** **Success.** The GitHub Actions workflow built and pushed the container cleanly, and `kubectl get pods -n tow-dispatch` confirmed `hello-tow` running at `1/1 Ready` with `0` restarts.
* **Key Lessons & Gotchas Resolved:**
  * GitHub Personal Access Tokens require the **`workflow`** scope whenever pushing changes to `.github/workflows/*.yml`.
  * Git's `credential.helper store` only persists credentials after a successful push.
  * Rancher Desktop's `k3s` cluster pulls private GHCR images seamlessly once `imagePullSecrets` references a `docker-registry` secret inside the target namespace.

---

## How to Start & Verify Output (Quick Reference)

1. **Ensure Rancher Desktop is running** on Windows 11 (green status bar).
2. **Verify the namespace and pod status in WSL2:**
   ```bash
   kubectl get pods -n tow-dispatch

kubectl port-forward svc/hello-tow -n tow-dispatch 8080:80

