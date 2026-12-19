# Taskboard: practice app for your DevOps pipeline

A to-do list web app. The app is done; **you write everything around it**:
Dockerfile, Compose file, GitHub Actions, Kubernetes YAML, Helm, Terraform, Argo CD, monitoring. Testing core troubleshooting 

## What's inside

| Part | Tech | Why it's useful for DevOps practice |
|---|---|---|
| Web page + API | Python, Flask, gunicorn | Something real to containerize and deploy |
| Database | PostgreSQL | Needs a second container, secrets, storage and a startup order |
| Health endpoints | `/health`, `/ready` | Kubernetes liveness and readiness probes |
| Metrics | `/metrics` | Prometheus scraping, Grafana dashboards, alerts |
| Version | `/api/version` (env `APP_VERSION`) | Show a new version after a deploy; try canary or rollback |
| Tests | `pytest` in `tests/` | A real test stage in CI (no database needed) |

## Configuration (environment variables)

| Variable | Default | Notes |
|---|---|---|
| `DB_HOST` | `localhost` | In Compose this is the service name; in Kubernetes the Service name |
| `DB_PORT` | `5432` | |
| `DB_NAME` | `taskboard` | |
| `DB_USER` | `taskboard` | Put in a Secret in Kubernetes, never in Git |
| `DB_PASSWORD` | `taskboard` | Same: use a Secret |
| `APP_VERSION` | `1.0.0` | Change it per release to see deployments happen |
| `PORT` | `8080` | Only used when running `python app.py` |

## Commands you will need

Run tests (no database required):

    pip install -r requirements.txt
    pytest

Run the app the way a container should (production-style server):

    gunicorn --bind 0.0.0.0:8080 app:app

Quick local database for your first test, before you write the Compose file:

    docker run -d --name pg -e POSTGRES_USER=taskboard -e POSTGRES_PASSWORD=taskboard \
      -e POSTGRES_DB=taskboard -p 5432:5432 postgres:16

## Endpoints

- `GET /` web page
- `GET /api/tasks`, `POST /api/tasks`, `PATCH /api/tasks/<id>`, `DELETE /api/tasks/<id>`
- `GET /health` always 200 if the process is up
- `GET /ready` 200 only if the database is reachable, otherwise 503
- `GET /metrics` Prometheus format
- `GET /api/version`

## Things to figure out yourself (these are interview questions)

1. Why does `/health` not check the database but `/ready` does?
2. What happens to the app if Postgres starts after it? How do Compose and Kubernetes handle that?
3. Why use gunicorn instead of `python app.py` in a container?
4. Where should the DB password live in Compose, in Kubernetes, and in AWS?
5. What do you lose if the Postgres container is deleted? How do you keep the data?
## Built as a DevOps practice project
test121 
