# Minikube Calculator

A small **FastAPI calculator API** deployed on **Minikube** with **PostgreSQL** for persistent calculation history. Supports addition, subtraction, multiplication, and division.

## Run locally with Minikube

Requires Docker, Minikube, and kubectl. From the project root:

```bash
minikube start
minikube image build -t calculator-api:1.0 .
kubectl apply -f k8s/secret.yaml -f k8s/postgres.yaml -f k8s/calculator.yaml
kubectl rollout status deployment/postgres
kubectl rollout status deployment/calculator
kubectl port-forward service/calculator 8000:80
```

The API is now available at `http://localhost:8000` (interactive docs: `/docs`). Keep the port-forward command running while using the API.

## API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Check API and database connectivity |
| `POST` | `/calculate` | Perform and save a calculation |
| `GET` | `/calculations` | Retrieve recent calculations (`limit`: 1–100) |

Example:

```bash
curl -X POST http://localhost:8000/calculate \
  -H 'Content-Type: application/json' \
  -d '{"a":12,"b":3,"operation":"divide"}'
```

Valid operations: `add`, `subtract`, `multiply`, `divide`.

## Tests

Tests use an in-memory SQLite database and do not require Minikube:

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## Project structure

```text
calculator_service/  FastAPI endpoints, models, and database access
k8s/                 Kubernetes manifests for the API and PostgreSQL
tests/               API tests
Dockerfile            API container image
requirements*.txt     Python dependencies
```

**Note:** `k8s/secret.yaml` contains demo database credentials. Replace them before using this setup outside a local development environment.
