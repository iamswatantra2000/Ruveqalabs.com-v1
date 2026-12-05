#!/bin/sh
# Runs once, on first start of an empty Postgres volume (docker-entrypoint-initdb.d).
# Creates the two roles the app uses, the dev and test databases, and the extensions
# only a superuser can install.
#   owner role: owns the databases and schema, runs migrations. Subject to RLS (tables use FORCE RLS).
#   app role:   used at runtime by API and workers. Never superuser, never BYPASSRLS, owns nothing.
# Databases: $POSTGRES_DB (dev) and ${POSTGRES_DB}_test (integration tests; safe to wipe).
set -eu

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v owner="$POSTGRES_OWNER_USER" -v owner_pw="$POSTGRES_OWNER_PASSWORD" \
  -v app="$POSTGRES_APP_USER" -v app_pw="$POSTGRES_APP_PASSWORD" \
  -v test_db="${POSTGRES_DB}_test" <<'SQL'
CREATE ROLE :"owner" LOGIN PASSWORD :'owner_pw'
  NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION;
CREATE ROLE :"app" LOGIN PASSWORD :'app_pw'
  NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE NOREPLICATION NOINHERIT;

-- Owns the pre-sign-in lookup functions (email -> tenant, workspace slug -> tenant) and nothing
-- else. It cannot log in; BYPASSRLS applies only inside those SECURITY DEFINER functions.
-- The owner role may SET ROLE to it (needed to hand it function ownership in migrations) but
-- does not inherit it.
CREATE ROLE ruveqa_auth_lookup NOLOGIN BYPASSRLS NOSUPERUSER NOCREATEDB NOCREATEROLE;
GRANT ruveqa_auth_lookup TO :"owner" WITH INHERIT FALSE, SET TRUE;

CREATE DATABASE :"test_db";
SQL

# Same setup in both databases.
for db in "$POSTGRES_DB" "${POSTGRES_DB}_test"; do
  psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$db" \
    -v db="$db" -v owner="$POSTGRES_OWNER_USER" -v app="$POSTGRES_APP_USER" <<'SQL'
ALTER DATABASE :"db" OWNER TO :"owner";
REVOKE ALL ON DATABASE :"db" FROM PUBLIC;
GRANT CONNECT, TEMPORARY ON DATABASE :"db" TO :"app";

-- Schema: owned by the owner role; the app role may only use it.
ALTER SCHEMA public OWNER TO :"owner";
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO :"app";
GRANT USAGE ON SCHEMA public TO ruveqa_auth_lookup;

-- Tables the owner creates later are usable by the app role (RLS still filters rows).
-- Insert-only tables (audit_events) revoke UPDATE/DELETE in their own migration.
ALTER DEFAULT PRIVILEGES FOR ROLE :"owner" IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO :"app";
ALTER DEFAULT PRIVILEGES FOR ROLE :"owner" IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO :"app";

-- Extensions that need a superuser.
CREATE EXTENSION IF NOT EXISTS vector;
SQL
done
