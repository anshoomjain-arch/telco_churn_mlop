# Shared MLflow server (free): Supabase + Render

```
your PC (dvc repro) --logs--> MLflow server on Render (login required)
                                   |--> Supabase Postgres : runs, metrics, user accounts
                                   |--> Supabase Storage  : model files
teammates --> https://<service>.onrender.com  (username + password you give them)
```
Access control = MLflow's built-in login. You are admin; teammates get read-only accounts.

Files in this folder: `Dockerfile`, `start.sh` (writes the login config and starts MLflow),
`add_user.py` (creates teammate accounts).

---

## Step 1 - Supabase project
1. supabase.com (free plan) > **New project** `mlflow`.
2. Database password: **letters and numbers only**. Save it.

## Step 2 - Database connection string
1. **Connect** (top bar) > **Direct / Connection string** tab > method **Session pooler** > type **URI**.
2. It looks like
   `postgresql://postgres.<project-ref>:[YOUR-PASSWORD]@aws-0-<region>.pooler.supabase.com:5432/postgres`
3. Put your password in (no brackets) and add `?sslmode=require` at the end.
   (Host must contain `pooler.supabase.com`; the direct `db.<ref>.supabase.co` one is IPv6-only.)

## Step 3 - Storage bucket + S3 keys
1. **Storage > New bucket** `mlflow-artifacts`, **Private**.
2. **Storage > S3** settings: copy the **Endpoint**
   (`https://<project-ref>.storage.supabase.co/storage/v1/s3`) and **Region**,
   then **New access key** and copy the key ID + secret (shown once).

## Step 4 - Push this folder to GitHub
The `mlflow_server/` folder is part of your project repo:
```powershell
cd "D:\Claude ML\New folder\.venv\telco_churn_mlops"
git add mlflow_server src/utils/utils.py
git commit -m "Add shared MLflow server for Render"
git push
```
(No secrets are in these files.)

## Step 5 - Render web service
1. render.com > sign up with GitHub > **New + > Web Service** > pick the `telco_churn_mlop` repo.
2. Settings:
   - **Language / Runtime:** Docker
   - **Root Directory:** `mlflow_server`
   - **Instance type:** Free
   - **Name:** e.g. `telco-mlflow` (your URL becomes `https://telco-mlflow.onrender.com`)
3. **Environment variables** (Advanced > Add Environment Variable):

| Key | Value |
|---|---|
| `BACKEND_STORE_URI` | Supabase session pooler URI from Step 2 |
| `ARTIFACTS_DESTINATION` | `s3://mlflow-artifacts` |
| `MLFLOW_S3_ENDPOINT_URL` | Supabase S3 endpoint |
| `AWS_DEFAULT_REGION` | Supabase S3 region |
| `AWS_ACCESS_KEY_ID` | Supabase S3 access key ID |
| `AWS_SECRET_ACCESS_KEY` | Supabase S3 secret key |
| `MLFLOW_AUTH_ADMIN_PASSWORD` | admin password, **at least 12 characters** (used on first start) |
| `MLFLOW_FLASK_SERVER_SECRET_KEY` | click **Generate** (random value) |

   If your Render URL is not `*.onrender.com` (custom domain), also add
   `ALLOWED_HOSTS` = your domain.
4. **Create Web Service**. First build takes ~5 minutes. Open the URL and log in as
   `admin` / your admin password.

## Step 6 - Log runs from your PC
```powershell
cd "D:\Claude ML\New folder\.venv\telco_churn_mlops"
& "D:\Claude ML\New folder\.venv\Scripts\Activate.ps1"
$env:MLFLOW_TRACKING_URI      = "https://telco-mlflow.onrender.com"
$env:MLFLOW_TRACKING_USERNAME = "admin"
$env:MLFLOW_TRACKING_PASSWORD = "<admin password>"
python -m dvc repro --force
```
Without these variables, runs still go to the local `mlflow.db`.

## Step 7 - Give teammates access (read-only)
Same PowerShell window as Step 6:
```powershell
python mlflow_server/add_user.py priya "StrongPass123!"
```
Send them the URL, username and password. They log in from any browser - nothing to install.
They can see all experiments, runs and model files but cannot change or delete anything.

---

### Troubleshooting (Render > your service > Logs)
| Error | Fix |
|---|---|
| `could not translate host name` / `Network is unreachable` | use the **Session pooler** URI, not Direct |
| `password authentication failed` | wrong DB password; reset it to letters+numbers |
| `A static secret key needs to be set` | add `MLFLOW_FLASK_SERVER_SECRET_KEY` |
| `Password must be at least 12 characters` / admin password error | set `MLFLOW_AUTH_ADMIN_PASSWORD` to 12+ characters |
| `Invalid Host header` | add your domain to `ALLOWED_HOSTS` |
| `NoSuchBucket` / `AccessDenied` (artifacts) | bucket name, endpoint or region doesn't match Supabase |
| 401 from your PC | wrong `MLFLOW_TRACKING_USERNAME` / `MLFLOW_TRACKING_PASSWORD` |

### Notes
- Render free services **sleep after ~15 minutes idle**; the next visit takes about a minute to wake.
- Free Supabase projects **pause after about a week without activity**; un-pause from the dashboard.
- The admin password is only read on the very first start. To change it later, use the MLflow UI
  or API, not the env variable.
- Old runs in the local `mlflow.db` are not copied. `dvc repro --force` re-creates them.
- Never commit passwords or keys. They live only in Render env vars and your terminal.
- Free-tier limits change over time - check Render and Supabase plan pages.
