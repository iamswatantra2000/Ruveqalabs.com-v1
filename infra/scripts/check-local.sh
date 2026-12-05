#!/bin/sh
# T0.2 "done when" check for the local stack (Postgres, Redis, S3). Exits non-zero on the first failure.
set -eu
cd "$(dirname "$0")/../.."

[ -f .env ] && set -a && . ./.env && set +a
DB="${POSTGRES_DB:-ruveqalabs}"
APP="${POSTGRES_APP_USER:-ruveqa_app}"
BUCKET="${S3_BUCKET:-ruveqalabs-local}"

pass() { printf '  ok   %s\n' "$1"; }
fail() { printf '  FAIL %s\n' "$1"; exit 1; }
psql_q() { docker compose exec -T postgres psql -U postgres -d "$DB" -tAc "$1"; }

echo "Local stack check"

for s in postgres redis s3; do
  st=$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q "$s")" 2>/dev/null || echo missing)
  [ "$st" = healthy ] && pass "$s healthy" || fail "$s is $st"
done

[ "$(psql_q "select extversion is not null from pg_extension where extname='vector'")" = t ] \
  && pass "pgvector installed ($(psql_q "select extversion from pg_extension where extname='vector'"))" \
  || fail "pgvector extension missing"

[ "$(psql_q "select current_setting('server_version_num')::int / 10000")" = 16 ] \
  && pass "PostgreSQL 16" || fail "PostgreSQL is not 16"

[ "$(psql_q "select rolsuper or rolbypassrls from pg_roles where rolname='$APP'")" = f ] \
  && pass "app role '$APP': not superuser, no BYPASSRLS" || fail "app role '$APP' missing or can bypass RLS"

[ "$(docker compose exec -T redis redis-cli ping | tr -d '\r')" = PONG ] \
  && pass "redis PONG" || fail "redis did not answer PONG"

# Bucket checks over the S3 API, from inside the compose network (AWS CLI image).
aws_s3() {
  docker run --rm --network ruveqalabs_default \
    -e AWS_ACCESS_KEY_ID="$1" -e AWS_SECRET_ACCESS_KEY="$2" -e AWS_DEFAULT_REGION="${S3_REGION:-ap-south-1}" \
    amazon/aws-cli:2.27.0 --endpoint-url http://s3:8333 s3api head-bucket --bucket "$BUCKET" >/dev/null 2>&1
}
aws_s3 "${S3_ACCESS_KEY_ID:-ruveqa-local}" "${S3_SECRET_ACCESS_KEY:-ruveqa-local-secret}" \
  && pass "bucket '$BUCKET' exists (signed S3 request)" || fail "bucket '$BUCKET' missing or keys rejected"
aws_s3 "wrong-key" "wrong-secret" \
  && fail "S3 accepted wrong keys (auth not enforced)" || pass "S3 rejects wrong keys"

echo "All checks passed."
