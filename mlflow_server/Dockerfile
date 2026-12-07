FROM python:3.10-slim

# MLflow server + Postgres driver + S3 client (both for Supabase)
# Keep the mlflow version the same as on your PC (pip show mlflow)
RUN pip install --no-cache-dir "mlflow[auth]==3.18.0" psycopg2-binary boto3

WORKDIR /app
COPY start.sh .
# strip Windows line endings (if git converted them), then make it runnable
RUN sed -i "s/\r$//" start.sh && chmod +x start.sh

# Render sets $PORT (default 10000)
EXPOSE 10000
CMD ["./start.sh"]
