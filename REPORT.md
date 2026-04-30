# ACEest Fitness & Gym — DevOps CI/CD Pipeline Report

**Assignment:** Introduction to DevOps (CSIZG514/SEZG514) — Assignment 2  
**Student ID:** 2024tm93501  
**GitHub Repository:** https://github.com/2024tm93501/ACEest-Fitness-Gym  
**Docker Hub:** https://hub.docker.com/r/2024tm93501/aceest-fitness  

---

## 1. CI/CD Architecture Overview

### Application

The ACEest Fitness & Gym management system was converted from a Python/Tkinter desktop application (10 incremental versions, v1.0 to v3.2.4) into a **Flask web application**. The Flask app is split into two modules:

- **`business_logic.py`** — Pure Python functions (BMI calculation, calorie calculation, input validation, program generation) with no framework dependencies, enabling isolated unit testing.
- **`app.py`** — Flask routes for client management (CRUD), JSON API endpoints (`/api/bmi`, `/api/calories`), session-based authentication, and a `/health` endpoint used by Docker and Kubernetes probes.

The application uses an SQLite database (mounted as a Kubernetes PersistentVolumeClaim in container environments) and is served on port 5000.

### Pipeline Architecture

```
Developer Push
      │
      ▼
  GitHub Repo  ──────────────────────────────────────────────────
      │                                                          │
      ▼                                                          │
  Jenkins (poll SCM / webhook)                                   │
      │                                                          │
      ├─ Stage 1: Checkout ─────────────────────────────────────►│
      ├─ Stage 2: Install Dependencies (pip install)             │
      ├─ Stage 3: Test (pytest, coverage, JUnit XML)             │
      ├─ Stage 4: SonarQube Analysis (sonar-scanner)             │
      ├─ Stage 5: Quality Gate (waitForQualityGate)              │
      ├─ Stage 6: Docker Build (docker build, tag)               │
      ├─ Stage 7: Push to Docker Hub (docker push)               │
      └─ Stage 8: Deploy to Kubernetes (kubectl set image)       │
                        │                                        │
                        ▼                                        │
              Minikube Cluster (aceest namespace)                │
                        │                                        │
            ┌───────────┼───────────────────┐                   │
            │           │                   │                   │
      Rolling Update  Blue-Green         Canary               A/B / Shadow
      (Jenkins default) (manual switch)  (replica ratio)     (header routing)
```

### Tools Used

| Tool | Role |
|---|---|
| **Git / GitHub** | Version control, remote repository, branching strategy |
| **Jenkins** | Build server, pipeline orchestration, SCM polling |
| **Pytest + pytest-cov** | Unit and integration testing, coverage reporting |
| **SonarQube** | Static code analysis, quality gate enforcement |
| **Docker** | Application containerization, image layering |
| **Docker Hub** | Container registry, versioned image storage |
| **Minikube / Kubernetes** | Local cluster, pod orchestration, 5 deployment strategies |

### Branching and Tagging Strategy

The repository follows a structured branching model:

- `main` — stable, production-ready code; every push triggers the Jenkins pipeline
- `feature/*` — individual feature branches merged via pull request
- `develop` — integration branch for feature consolidation

Git tags mark each application milestone:
- `v1.0.0` — Flask skeleton with authentication
- `v2.0.0` — Docker + Jenkins pipeline integration
- `v3.0.0` — Kubernetes deployment with all 5 strategies

---

## 2. Challenges Faced and Mitigation Strategies

### Challenge 1: Removing GUI Dependencies for Containerization

**Problem:** The original Tkinter application imported `matplotlib`, `fpdf`, and `tkinter` — none of which run in a headless container environment. Directly packaging the existing code into Docker failed at import time.

**Mitigation:** The application was redesigned as a Flask web application. Business logic (BMI calculation, calorie calculation, program generation) was extracted into `business_logic.py` as pure, stateless functions. GUI-dependent features (matplotlib charts, PDF export) were removed from the containerized version. This decoupling also made the logic independently testable without a running Flask server.

### Challenge 2: SQLite Persistence in Kubernetes

**Problem:** SQLite stores data in a single file (`aceest.db`). In Kubernetes, pods are ephemeral — when a pod restarts, any file written inside the container is lost. This caused the database to reset on every deployment.

**Mitigation:** A `PersistentVolumeClaim` (PVC) named `aceest-sqlite-pvc` was created in the `aceest` namespace (1Gi, `ReadWriteOnce`). All deployment YAMLs mount this PVC at `/data` and the application writes the database to `/data/aceest.db` via the `DB_PATH` environment variable. The `ReadWriteOnce` mode is suitable for Minikube (single node); a multi-node production cluster would require a shared database like PostgreSQL.

### Challenge 3: Blue-Green Deployment with Stateful Data

**Problem:** Blue-Green deployments typically assume stateless applications. With SQLite, switching traffic from the blue slot to the green slot requires both to share or migrate database state.

**Mitigation:** Each slot uses a separate database file (`aceest-blue.db`, `aceest-green.db`) on the shared PVC. Before switching the Service selector, a data migration step would be performed in production. For this assignment, the database files are kept independent and the trade-off is documented. In a production system, this would be resolved by migrating to a shared external database (e.g., PostgreSQL) accessed by both slots.

### Challenge 4: Test Isolation for Flask Routes

**Problem:** Flask's application context and `g` object open a new SQLite connection per request. Using SQLite's `:memory:` mode in tests causes data loss between requests (each request opens and closes a new in-memory database, losing all prior state).

**Mitigation:** The `conftest.py` test fixture uses `pytest`'s `tmp_path` fixture to create a real temporary database file for each test function. This file persists across multiple requests within a single test, is automatically cleaned up by pytest after the test completes, and fully isolates tests from each other. All 35 tests pass consistently with this approach.

### Challenge 5: Merging Remote Repository History

**Problem:** The GitHub repository already contained an earlier version of the project files (different Jenkinsfile structure, different app architecture). Direct push was rejected due to diverged histories.

**Mitigation:** The remote history was merged using `git pull --allow-unrelated-histories`. Conflicts in key files (`app.py`, `Jenkinsfile`, `Dockerfile`, `requirements.txt`, `tests/conftest.py`) were resolved by selecting the more complete local versions, while preserving useful remote additions (README, GitHub Actions workflow, additional route files).

---

## 3. Key Automation Outcomes

### Test Automation

- **35 automated tests** across two test files:
  - `test_business_logic.py` — 22 pure unit tests for BMI, calorie, validation, and program generation logic
  - `test_routes.py` — 13 Flask integration tests covering authentication flows, API endpoints, and client CRUD
- Tests execute in under 1 second with zero external dependencies
- Code coverage is reported as XML (`coverage.xml`) and consumed by SonarQube for quality gate evaluation
- JUnit XML output (`test-results.xml`) integrates with Jenkins' built-in test result trending

### Docker Image Versioning

Each successful Jenkins build produces two Docker images:
- `2024tm93501/aceest-fitness:<BUILD_NUMBER>` — immutable, numbered artifact per build
- `2024tm93501/aceest-fitness:latest` — floating tag always pointing to the most recent successful build

The images are built on `python:3.11-slim`, run as a non-root user (`aceest`), and include a `HEALTHCHECK` directive that polls `/health` every 30 seconds. This health check is mirrored in Kubernetes readiness and liveness probes.

### Kubernetes Deployment Strategies

Five deployment strategies are implemented, each demonstrating a different approach to zero-downtime delivery:

| Strategy | Files | Mechanism | Rollback |
|---|---|---|---|
| **Rolling Update** | `k8s/05-rolling/` | Kubernetes native; `maxSurge:1, maxUnavailable:0` | `kubectl rollout undo` |
| **Blue-Green** | `k8s/01-blue-green/` | Two full deployments; Service selector patch | Re-patch selector to previous slot |
| **Canary** | `k8s/02-canary/` | 4 stable + 1 canary pod; traffic split by replica count (80/20) | Scale canary to 0 |
| **Shadow** | `k8s/03-shadow/` | Production serves users; NGINX mirrors traffic to shadow | Remove shadow deployment |
| **A/B Testing** | `k8s/04-ab-testing/` | Header-based routing (`X-Variant: b`); two Ingress resources | Remove canary Ingress |

The **Rolling Update** strategy is the default used by the Jenkins Deploy stage via `kubectl set image`. All other strategies are applied manually for targeted testing and demonstration.

### Quality Gate Enforcement

SonarQube analyzes `app.py` and `business_logic.py` on every pipeline run. The `Quality Gate` stage in the Jenkinsfile uses `waitForQualityGate abortPipeline: true`, ensuring the pipeline fails and triggers a Kubernetes rollback if code quality drops below the configured threshold. This prevents regressions from reaching the container registry or the cluster.

### Rollback Mechanism

The Jenkins `post { failure }` block automatically executes:
```
kubectl rollout undo deployment/aceest-rolling -n aceest
```
This reverts the Kubernetes deployment to the previously running image version. Because images are tagged with the Jenkins build number, any specific build can also be manually redeployed with `kubectl set image`.

---

## Summary

This assignment demonstrates a complete, industry-grade DevOps pipeline for the ACEest Fitness & Gym application. The pipeline enforces quality at every stage — code must pass 35 automated tests and SonarQube's quality gate before a Docker image is built, pushed, or deployed. Five Kubernetes deployment strategies provide progressively safer release mechanisms, from instant Blue-Green switching to gradual Canary rollouts and deterministic A/B user segmentation. The entire workflow — from a developer's `git push` to a live running pod — is fully automated through Jenkins with no manual intervention required for the happy path.
