# ACEest Fitness & Gym

A Flask-based REST API for managing fitness programs, clients, workouts, and memberships at ACEest Fitness & Gym. Built with a full CI/CD pipeline using GitHub Actions and Jenkins.

---

## Table of Contents

- [Project Overview](#project-overview)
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

ACEest Fitness & Gym is a rapidly scaling startup. This application exposes a REST API that manages:

- **Fitness Programs** — Fat Loss, Muscle Gain, Beginner (with workout plans, diet plans, and calorie targets)
- **Client Profiles** — registration, updates, and deletion
- **Calorie Estimation** — based on client body weight and program
- **Workout Logging** — session tracking per client
- **Membership Management** — status and renewal date tracking

---

## Local Setup

### Prerequisites

- Python 3.11 or higher
- pip

### Steps

```bash
# Clone the repository
git clone https://github.com/<your-username>/aceest-fitness.git
cd aceest-fitness

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Running the Application

```bash
# Development mode
python app.py

# Production mode with gunicorn
gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
```

The API will be available at `http://localhost:5000`.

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
| GET | `/clients/<name>/calories` | Get estimated daily calories |
| GET | `/clients/<name>/workouts` | Get all workouts |
| POST | `/clients/<name>/workouts` | Log a new workout |
| GET | `/clients/<name>/membership` | Get membership status |

### Example: Register a client

```bash
curl -X POST http://localhost:5000/clients \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "program": "Fat Loss", "weight": 65, "age": 28}'
```

---

## Running Tests

```bash
# Run the full test suite
pytest tests/ -v

# Run with coverage report
pytest tests/ -v --cov=app --cov-report=term-missing
```

Tests cover all API endpoints, business logic (calorie calculations), client CRUD operations, workout logging, and membership checks.

---

## Docker Usage

### Build the image

```bash
docker build -t aceest-fitness .
```

### Run the container

```bash
docker run -p 5000:5000 aceest-fitness
```

### Run tests inside the container

```bash
docker run --rm \
  -v $(pwd)/tests:/app/tests \
  --entrypoint pytest \
  aceest-fitness \
  tests/ -v
```

---

## CI/CD Pipeline Overview

### GitHub Actions

The workflow file is located at `.github/workflows/main.yml`. It is triggered on every `push` and `pull_request` to any branch.

**Stages:**

1. **Build and Lint** — Installs dependencies and runs `flake8` to check code style and catch syntax errors.
2. **Docker Image Assembly** — Builds the Docker image using the `Dockerfile`. Confirms the image was created successfully.
3. **Automated Testing** — Mounts the test suite into the built Docker container and runs `pytest` inside it. This validates that the application works correctly in the containerized environment.

Each stage depends on the previous one passing, ensuring a clean and reliable pipeline.

### Jenkins

The `Jenkinsfile` in the root of the repository defines a declarative pipeline for the Jenkins BUILD environment.

**Stages:**

1. **Checkout** — Pulls the latest source code from the connected GitHub repository using SCM configuration.
2. **Install Dependencies** — Creates a Python virtual environment and installs all packages from `requirements.txt`.
3. **Lint** — Runs `flake8` to enforce code quality standards.
4. **Test** — Executes the `pytest` suite and publishes JUnit XML test results in the Jenkins dashboard.
5. **Docker Build** — Builds the Docker image tagged with the Jenkins build number.

The Jenkins server monitors the GitHub repository. On each new commit, it pulls the code and runs the full build pipeline, acting as a secondary validation gate before any deployment step.

**Integration flow:**

```
Developer pushes code
        |
        v
GitHub Actions triggers
    Build & Lint -> Docker Build -> Test in Container
        |
        v
Jenkins BUILD triggers (webhook or polling)
    Checkout -> Install -> Lint -> Test -> Docker Build
```

Both pipelines must pass green before the code is considered ready for the next stage of delivery.
