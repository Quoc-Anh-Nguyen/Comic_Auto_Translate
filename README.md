# AI Comic Translator

Portfolio prototype for context-aware English-to-Vietnamese comic localization. Sprint 1 provides dataset contracts, provenance checks, and repeatable local/container validation. The broader pipeline and research direction are defined in [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md), [DATASET_SPEC.md](DATASET_SPEC.md), and [EXPERIMENT_PLAN.md](EXPERIMENT_PLAN.md).

## Requirements

- Python 3.11 (the project targets this version for the planned ML ecosystem)
- `pip`; Docker is optional for containerized validation

The current workspace interpreter is Python 3.14. Use a Python 3.11 environment for project execution and dependency resolution.

## Setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

The project dependencies are declared in `pyproject.toml`. Once `uv` is available, generate and commit the exact resolution with `uv lock`, then use `uv sync --extra dev` for clean installs. The runtime image uses Python 3.11 and installs the same declared project dependencies.

## Validate dataset manifests

```powershell
python scripts/validate_dataset.py `
  --manifest data/manifests/translation.jsonl `
  --provenance data/manifests/provenance.jsonl `
  --check-leakage `
  --check-provenance
```

JSONL is UTF-8, one JSON object per line. Translation records are checked against `schemas/translation.schema.json`'s equivalent typed model. Provenance records must declare license name/version, source, collection date and collector, commercial and derivative status, ML training status, attribution and share-alike obligations, and any permission reference. The validator checks required metadata and record links; it does not make a legal rights determination. Unknown or restricted rights must be resolved by the project before using assets for training or public demos.

Leakage validation is series-level when multiple series are present. For a one-series pilot it falls back to chapter-level isolation, matching the dataset policy. Splits should be assigned before extracting bubbles or derivative crops.

## Docker

```powershell
docker compose run --rm dataset-validator
```

The sample manifests contain only project-authored synthetic text. They demonstrate structure and validation; they are not research data or evidence that external comic assets have been cleared.

## Tests

```powershell
python -m unittest discover -s tests -v
```
