# Taskboard: how it runs

## Requirements
- Language: Python (3.9.6 on my Mac; the container will choose its own version)
- Install libraries: `pip install -r requirements.txt`
- Start the app: `gunicorn --bind 0.0.0.0:8080 app:app`
- Port: 8080
- `app:app` means file `app.py`, object `app` inside it

## Database settings (environment variables)
| Variable | Default |
|---|---|
| DB_HOST | localhost |
| DB_PORT | 5432 |
| DB_NAME | taskboard |
| DB_USER | taskboard |
| DB_PASSWORD | taskboard |

## What must be running alongside it
- A Postgres database, reachable at DB_HOST:DB_PORT

## Endpoints
- `/health`: is the app alive? Never touches the database (Kubernetes liveness)
- `/ready`: can the app reach the database? Returns 503 if not (Kubernetes readiness)
- `/metrics`: numbers for Prometheus
- `/api/version`: shows the app version

## What I learned today
- Virtual environment = private folder of libraries for one project
- Image = template, container = running copy of it
- Stopping or restarting a container keeps its data
- Deleting a container deletes its data, so a volume is needed to keep it
- Stopped database: `/health` stays 200, `/ready` returns 503
- If you replace the database under a running app, restart the app
git commit -m "Add git notes"
## Parked: ECR push

Failed with: Not authorized to perform sts:AssumeRoleWithWebIdentity. AWS role, provider and ECR repo exist. Retry in the Terraform weeks.

Steps removed from ci.yml (add back after `Run Trivy`, inside the `build` job):

```yaml
- name: configure AWS credentials
  if: github.ref == 'refs/heads/main'
  uses: aws-actions/configure-aws-credentials@v4
  with:
    role-to-assume: arn:aws:iam::077024820643:role/github-actions-ecr
    aws-region: ap-south-1
```