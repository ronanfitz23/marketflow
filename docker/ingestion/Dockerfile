FROM python:3.12-slim

COPY docker/ingestion/requirements.txt .

RUN pip install uv
RUN uv pip install --system -r requirements.txt

COPY ingestion/ ./ingestion/