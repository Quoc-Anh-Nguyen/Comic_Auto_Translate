FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY schemas ./schemas
RUN python -m pip install --no-cache-dir .

COPY data ./data
ENTRYPOINT ["comic-validate-dataset"]
CMD ["--manifest", "data/manifests/translation.jsonl", "--provenance", "data/manifests/provenance.jsonl", "--check-leakage", "--check-provenance"]
