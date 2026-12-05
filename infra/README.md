# infra

## Layout
- `scripts/check-local.sh` — the local stack check behind `make check`.
- `docker/` — Dockerfiles: `api`, `worker` (one image, queue chosen by command), `web`.
- `terraform/modules/` — `network` (VPC, subnets), `data` (RDS Postgres 16 + pgvector, ElastiCache Redis, S3),
  `compute` (containers for api, workers, web), `edge` (DNS, TLS, load balancer, WAF), `observability` (logs, metrics, alarms).
- `terraform/envs/{staging,prod}` — compose the modules per environment; region ap-south-1 (Mumbai).

## Rules
- Local development uses the root `docker-compose.yml` (S3 = SeaweedFS locally, AWS S3 in the cloud); Terraform is cloud only.
- Pin every image to a version tag; never `latest`.
- Remote state with locking; never commit `*.tfstate` or real `*.tfvars`.
- RDS bootstrap must create the same three roles as `database/roles/00_roles.sh` (owner, app without BYPASSRLS, NOLOGIN auth lookup).
- Secrets live in the cloud secret manager, never in Terraform variables or images.
- Prod changes go through staging first and a reviewed plan.
