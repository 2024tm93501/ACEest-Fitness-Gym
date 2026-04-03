# ACEest Fitness & Gym

A modular Flask REST API for managing fitness programs, clients, workouts, and memberships at ACEest Fitness & Gym — with a full CI/CD pipeline via GitHub Actions and Jenkins.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Project Structure](#project-structure)
- [Local Setup](#local-setup)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Running Tests](#running-tests)
- [Docker Usage](#docker-usage)
- [CI/CD Pipeline Overview](#cicd-pipeline-overview)
  - [GitHub Actions](#github-actions)
  - [Jenkins](#jenkins)

---

## Project Overview

ACEest Fitness & Gym is a rapidly scaling startup. This application exposes a REST API managing:

- **Fitness Programs** — Fat Loss, Muscle Gain, Beginner (workout plans, diet plans, calorie targets)
- **Client Profiles** — registration, updates, and deletion
- **Calorie Estimation** — based on body weight and program type
- **Workout Logging** — session tracking per client
- **Membership Management** — status and renewal date tracking

The `legacy/` folder contains the original tkinter desktop application versions (v1.0 through v3.2.4) that served as the baseline for this Flask migration.

---

## Project Structure

```
ACEest-Fitness-Gym/
├── app.py                  # App factory — registers blueprints and error handlers
├── models/
│   └── store.py            # In-memory PROGRAMS catalogue and clients store
├── utils/
│   ├── calculations.py     # Calorie estimation logic
│   └── helpers.py          # Shared helpers (find_client)
├── routes/
│   ├── health.py           # GET /health
│   ├── programs.py         # GET /programs, GET /programs/<name>
│   ├── clients.py          # CRUD /clients, GET /clients/<name>/calories
│   ├── workouts.py         # GET/POST /clients/<name>/workouts
│   └── membership.py       # GET /clients/<name>/membership
├── tests/
│   ├── conftest.py         # Shared pytest fixtures
│   ├── test_health.py
│   ├── test_programs.py
│   ├── test_clients.py
│   ├── test_workouts.py
│   ├── test_membership.py
│   └── test_calculations.py
├── legacy/                 # Original tkinter desktop app versions (v1.0 – v3.2.4)
├── Dockerfile              # Multi-stage: base / test / production
├── Jenkinsfile             # Declarative Jenkins pipeline
├── requirements.txt
├── setup.cfg               # flake8 configuration
└── .github/
    └── workflows/
        └── main.yml        # GitHub Actions CI/CD pipeline
```

---

## Local Setup

**Prerequisites:** Python 3.11+, pip

```bash
git clone https://github.com/2024tm93501/ACEest-Fitness-Gym.git
cd ACEest-Fitness-Gym

python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

---

## Running the Application

```bash
# Development
python app.py

# Production (gunicorn)
gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
```

API available at `http://localhost:5000`.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Liveness check |
| GET | `/programs` | List all programs |
| GET | `/programs/<name>` | Get program details |
| GET | `/clients` | List all clients |
| POST | `/clients` | Register a new client |
| GET | `/clients/<name>` | Get client profile |
| PUT | `/clients/<name>` | Update client fields |
| DELETE | `/clients/<name>` | Remove a client |
| GET | `/clients/<name>/calories` | Estimated daily calories |
| GET | `/clients/<name>/workouts` | List all workouts |
| POST | `/clients/<name>/workouts` | Log a workout session |
| GET | `/clients/<name>/membership` | Membership status |

**Example — register a client:**

```bash
curl -X POST http://localhost:5000/clients \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "program": "Fat Loss", "weight": 65, "age": 28}'
```

---

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# With coverage report
pytest tests/ -v --cov=. --cov-report=term-missing

# Run a specific module
pytest tests/test_clients.py -v
```

Tests are organised by module — one file per route group plus a dedicated unit test file for the calorie calculation utility.

---

## Docker Usage

### Build production image

```bash
docker build --target production -t aceest-fitness .
```

### Run the container

```bash
docker run -p 5000:5000 aceest-fitness
```

### Run tests inside Docker

```bash
docker build --target test -t aceest-fitness:test .
```

The `test` stage runs `pytest` as part of the build — the build fails if any test fails.

---

## CI/CD Pipeline Overview

### GitHub Actions

File: `.github/workflows/main.yml`  
Trigger: every `push` and `pull_request` on any branch

| Stage | What it does |
|---|---|
| **Build and Lint** | Installs dependencies, runs `flake8` on all source and test files |
| **Docker Image Assembly** | Builds the production Docker image, verifies it was created |
| **Automated Testing** | Builds the `test` Docker target — pytest runs inside the container; build fails if tests fail |

Each stage depends on the previous one passing.

### Jenkins

File: `Jenkinsfile` (declarative pipeline)  
Connect Jenkins to this repository via SCM (GitHub webhook or polling).

| Stage | What it does |
|---|---|
| **Checkout** | Pulls latest source from GitHub |
| **Install Dependencies** | Creates a Python venv and installs `requirements.txt` |
| **Lint** | Runs `flake8` across all source and test files |
| **Test** | Runs `pytest`, publishes JUnit XML results in the Jenkins dashboard |
| **Docker Build** | Builds the production image tagged with the Jenkins build number |

**Integration flow:**

```
Developer pushes code
        |
        v
GitHub Actions (automated)
  Build & Lint --> Docker Image Assembly --> Test in Container
        |
        v
Jenkins BUILD (triggered via webhook / polling)
  Checkout --> Install --> Lint --> Test --> Docker Build
```

Both pipelines must pass green before the code is considered ready for delivery.
