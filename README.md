# Telco churn - end-to-end ML project

Layout follows the "Build & Deploy ML Churn model with FastAPI, MLflow, Docker & AWS" video
(Anas Riad), filled with the code from `Backtobasics_mlflow_dvc.ipynb`.

```
telco_churn_mlops/
  .github/workflows/ci.yml     CI: tests + Docker build on every push
  data/raw/                    put telco_churn.csv here (tracked by DVC)
  data/processed/              train.csv / test.csv (made by the pipeline)
  notebooks/EDA.ipynb          your original notebook
  reports/                     metrics.json, cv_metrics.json
  scripts/
    prepare_processed_data.py  stage 1: clean + split
    run_pipeline.py            run all stages without DVC
    test_pipeline.py           quick tests (made-up data)
    test_fastapi.py            send 2 customers to the API
  src/
    data/        load_data.py, preprocess.py
    features/    build_features.py   (add_features + scaling + encoding)
    models/      train.py, evaluate.py, tune.py
    serving/     inference.py, model/model.pkl
    app/         main.py  (FastAPI)
    utils/       utils.py, validate_data.py
  params.yaml   all settings (split, C, class_weight, threshold)
  dvc.yaml      pipeline: prepare -> train -> evaluate
  Dockerfile    API image (also runs on AWS Lambda)
  requirements.txt        API libraries (pinned)
  requirements-train.txt  + mlflow, dvc, xgboost, notebook tools
```

Run every command from the `telco_churn_mlops` folder.

## 1. Setup (once)
```powershell
cd "D:\Claude ML\New folder\.venv\telco_churn_mlops"
& "D:\Claude ML\New folder\.venv\Scripts\Activate.ps1"
pip install -r requirements-train.txt
```

## 2. Add the data
```powershell
copy "D:\Claude ML\churn_project\data\raw\telco_churn.csv" data\raw\
python -m dvc init --no-scm
python -m dvc add data/raw/telco_churn.csv
```
(If you use git: `git init` first, then plain `dvc init`.)

## 3. Run the pipeline
```powershell
python -m dvc repro          # or: python scripts/run_pipeline.py
python -m dvc metrics show
```
Re-running `dvc repro` only reruns stages whose code, data or params changed.

## 4. See the runs in MLflow
```powershell
mlflow ui --backend-store-uri "sqlite:///D:/Claude ML/New folder/.venv/telco_churn_mlops/mlflow.db"
```
Open http://127.0.0.1:5000, experiment **telco-churn**.

## 5. Re-tune (optional)
```powershell
python -m src.models.tune
```
Copy the best LR `C` / `class_weight` into `params.yaml`, then `dvc repro`.

## 6. Run the API
```powershell
uvicorn src.app.main:app
python scripts/test_fastapi.py        # in a second window
```
Test page: http://127.0.0.1:8000/docs

## 7. Docker / AWS
```powershell
docker build --provenance=false -t churn-api-mlops .
docker run -p 8000:8000 churn-api-mlops
```
Push to ECR and update Lambda the same way as before (region ap-southeast-2).

## 8. CI/CD with GitHub Actions
File: `.github/workflows/ci.yml`

| When | What runs |
|---|---|
| Every push / pull request | **CI:** install, `test_pipeline.py`, model loads and predicts, Docker image builds |
| Push to `main` (only if CI passed) | **CD:** build image, push to ECR (`churn-api-new`, Sydney), update Lambda `churn-api`, check `/health` |

`model.pkl` is committed to git (DVC `cache: false`), so CI/CD ships the model you trained locally.
Retrain = `dvc repro`, then commit and push the new `model.pkl`.

### One-time setup
1. **AWS user for GitHub** (IAM > Users > Create user `github-actions`), attach:
   - `AmazonEC2ContainerRegistryPowerUser`
   - an inline policy allowing `lambda:UpdateFunctionCode` and `lambda:GetFunction` on `churn-api`
   - Create an **access key** for it (Security credentials > Create access key > "Third-party service").
2. **Put the project on GitHub**
   ```powershell
   git init
   git add .
   git commit -m "Telco churn MLOps project"
   git branch -M main
   git remote add origin https://github.com/YOURNAME/telco_churn_mlops.git
   git push -u origin main
   ```
   (Create the empty repo on github.com first. Data, `mlflow.db` and `.dvc/cache` are ignored.)
3. **Add secrets** (repo > Settings > Secrets and variables > Actions):
   - Secrets: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`
   - Variables (optional, for the live check): `LAMBDA_FUNCTION_URL` = your Function URL
4. Push any change to `main` and watch it run in the **Actions** tab.

If your ECR repo or Lambda function has a different name, change `ECR_REPOSITORY` / `LAMBDA_FUNCTION` at the top of `ci.yml`.
