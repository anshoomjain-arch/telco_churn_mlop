#!/bin/sh
# Starts the MLflow tracking server with login, sized for a 512 MB free instance.
#
# Normally you'd run `mlflow server`, but that keeps an extra launcher process (~300 MB)
# and starts background job workers (~2 GB). Here the web server is started directly
# with the same settings `mlflow server` would pass. Tested with mlflow 3.18.0.
set -e

# --- login config (the config file treats % specially, so double it)
AUTH_URI=$(printf '%s' "${AUTH_DATABASE_URI:-$BACKEND_STORE_URI}" | sed 's/%/%%/g')
cat > /tmp/basic_auth.ini <<INI
[mlflow]
default_permission = READ
database_uri = ${AUTH_URI}
admin_username = ${MLFLOW_ADMIN_USERNAME:-admin}
authorization_function = mlflow.server.auth:authenticate_request_basic_auth
INI
export MLFLOW_AUTH_CONFIG_PATH=/tmp/basic_auth.ini
# MLFLOW_AUTH_ADMIN_PASSWORD (12+ chars) and MLFLOW_FLASK_SERVER_SECRET_KEY come from Render env

# --- server settings
export MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false
export MLFLOW_SERVER_ALLOWED_HOSTS="${ALLOWED_HOSTS:-*.onrender.com}"
export _MLFLOW_SGI_NAME=uvicorn
export _MLFLOW_SERVER_FILE_STORE="$BACKEND_STORE_URI"
export _MLFLOW_SERVER_REGISTRY_STORE="$BACKEND_STORE_URI"
export _MLFLOW_SERVER_ARTIFACT_ROOT="mlflow-artifacts:/"
export _MLFLOW_SERVER_SERVE_ARTIFACTS=true
export _MLFLOW_SERVER_ARTIFACT_DESTINATION="$ARTIFACTS_DESTINATION"

exec python -m uvicorn --host 0.0.0.0 --port "${PORT:-10000}" --workers 1 \
  --factory mlflow.server.auth:create_app
