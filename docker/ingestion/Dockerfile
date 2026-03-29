FROM python:3.12-slim

COPY pyproject.toml .

RUN pip install uv
RUN uv sync --group ingestion

COPY ingestion/ ./ingestion/