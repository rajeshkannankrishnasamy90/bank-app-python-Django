% Deployment & DevOps — FinanceTools
% Team Demo

# Deployment & DevOps

## Overview

- Dockerfile and docker-compose provided for local containerization
- Production guidance: Gunicorn + Nginx, AWS ECS Fargate with RDS for DB and S3 for static/media

---

## Key files

- `Dockerfile`, `docker-compose.yml`, `entrypoint.sh`
- `banking_project/settings.py` — environment-driven configuration recommended

---

## Demo steps

1. Build Docker image locally: `docker build -t financetools .`
2. Run with docker-compose for local testing

---

## Notes

- Ensure `ml/outputs/model.joblib` is available to the container (S3 or baked-in)
- Add CI pipeline to run tests and build images
