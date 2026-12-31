# TowDispatch: Infrastructure, Kubernetes & CI/CD Notes

## 1. Architecture Decision Records (ADRs)
* **Local Kubernetes Runtime:** **Rancher Desktop (`k3s` + `dockerd`/Moby)** on Windows 11 / WSL2. Matches work tooling, provides built-in Traefik Ingress and `local-path` storage provisioner, and maintains full Docker CLI compatibility.
* **WSL2 User & Filesystem:** Non-root user `kspringh` set as default in `/etc/wsl.conf` and added to the `docker` group. Code lives on native Linux ext4 (`~/dev/tow-dispatch`) rather than `/mnt/c` for fast Git/Docker performance and clean JetBrains WSL integration.
* **Repository Layout:** Monorepo (`tow-dispatch`) with isolated service subdirectories (`services/hello-tow-py`, `services/dispatch-api-java`, `services/search-api-py`) so PyCharm and IntelliJ can open individual service roots while sharing `.git`, `.github/workflows/`, and `k8s/`.
* **Container Registry:** **Private GitHub Container Registry (`ghcr.io`)**, authenticated in `k3s` via a `docker-registry` Secret (`ghcr-secret`) using a GitHub PAT with `read:packages`.

## 2. CI/CD Pipeline Lifecycle
1. **IDE Branch & Commit:** Developer works on a feature branch in PyCharm/IntelliJ/VS Code and opens a Pull Request against `main`.
2. **PR Validation (CI):** GitHub Actions builds the Docker image on PRs touching that service path to verify compilation/packaging without pushing.
3. **Merge to `main` (CD):** GitHub Actions logs into `ghcr.io` using `GITHUB_TOKEN` (`packages: write`), tags the image with both the short commit SHA and `:latest`, and pushes to GHCR.
4. **Local Deployment:** Rancher Desktop pulls the updated image from `ghcr.io` via `ghcr-secret` (currently triggered via `kubectl apply` / rollout; ready for ArgoCD GitOps automation later).
