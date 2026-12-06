# VoxGuard AI backend production image
# Full-stack execution (backend + frontend + sample evaluation):
#   docker compose up --build
# Standalone backend image:
#   docker build -t voxguard-ai-backend .
#   docker run --rm -p 8000:8000 voxguard-ai-backend

FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

WORKDIR /app

COPY src/backend/requirements.lock ./requirements.lock
RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY src/backend/app ./app
COPY tests ./tests
COPY src/backend/benchmarks ./benchmarks
COPY src/backend/sample_evaluator.py .

RUN mkdir -p /data

ENV VOXGUARD_DB_PATH=/data/voxguard.db \
    VOXGUARD_DISABLE_LLM=true \
    PYTHONPATH=/app

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
