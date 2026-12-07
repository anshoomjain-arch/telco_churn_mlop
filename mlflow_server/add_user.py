"""Create a read-only MLflow login for a teammate (run on your PC).

    $env:MLFLOW_TRACKING_URI      = "https://<your-service>.onrender.com"
    $env:MLFLOW_TRACKING_USERNAME = "admin"
    $env:MLFLOW_TRACKING_PASSWORD = "<admin password>"
    python mlflow_server/add_user.py priya "SomeStrongPass123!"

New users can READ everything (default_permission = READ) but cannot log or delete runs.
"""
import os
import sys

from mlflow.server import get_app_client

if len(sys.argv) != 3:
    sys.exit("usage: python mlflow_server/add_user.py <username> <password>")

uri = os.environ.get("MLFLOW_TRACKING_URI")
if not uri or not uri.startswith("http"):
    sys.exit("Set MLFLOW_TRACKING_URI to the Render URL first (see SETUP.md step 6).")

client = get_app_client("basic-auth", tracking_uri=uri)
client.create_user(username=sys.argv[1], password=sys.argv[2])
print(f"Created read-only user '{sys.argv[1]}' on {uri}")
