#!/bin/sh
# Writes the MLflow login config from environment variables, then starts the server.
set -e

# the config file treats % specially, so double it
AUTH_URI=$(printf '%s' "${AUTH_DATABASE_URI:-$BACKEND_STORE_URI}" | sed 's/%/%%/g')

cat > /tmp/basic_auth.ini <<INI
[mlflow]
default_permission = READ
database_uri = ${AUTH_URI}
admin_username = ${MLFLOW_ADMIN_USERNAME:-admin}
authorization_function = mlflow.server.auth:authenticate_request_basic_auth
INI
export MLFLOW_AUTH_CONFIG_PATH=/tmp/basic_auth.ini
# MLFLOW_AUTH_ADMIN_PASSWORD (from Render env) sets the admin password on first start

exec mlflow server \
  --host 0.0.0.0 --port "${PORT:-10000}" --workers 1 \
  --app-name basic-auth \
  --backend-store-uri "$BACKEND_STORE_URI" \
  --artifacts-destination "$ARTIFACTS_DESTINATION" \
  --serve-artifacts \
  --allowed-hosts "${ALLOWED_HOSTS:-*.onrender.com}"
