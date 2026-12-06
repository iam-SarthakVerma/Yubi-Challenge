FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

WORKDIR /app

COPY requirements.lock .

RUN pip install --no-cache-dir --require-hashes -r requirements.lock

COPY app ./app
COPY tests ./tests
COPY benchmarks ./benchmarks
COPY sample_evaluator.py .

RUN mkdir -p /data

ENV VOXGUARD_DB_PATH=/data/voxguard.db
ENV VOXGUARD_DISABLE_LLM=true
ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]