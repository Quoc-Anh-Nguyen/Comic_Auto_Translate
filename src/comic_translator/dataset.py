"""JSONL loading and cross-record dataset validation."""

import json
from pathlib import Path
from typing import TypeVar

from comic_translator.models import ProvenanceRecord, TranslationRecord, parse_record

RecordT = TypeVar("RecordT", TranslationRecord, ProvenanceRecord)


class DatasetValidationError(ValueError):
    """Raised when a dataset contains invalid records or relationships."""


def load_jsonl(path: Path, model: type[RecordT]) -> list[RecordT]:
    """Load and validate non-empty JSONL lines, preserving useful line numbers."""
    records: list[RecordT] = []
    issues: list[str] = []
    try:
        stream = path.open("r", encoding="utf-8")
    except OSError as exc:
        raise DatasetValidationError(f"Cannot open {path}: {exc}") from exc

    with stream:
        for line_number, raw_line in enumerate(stream, start=1):
            if not raw_line.strip():
                continue
            try:
                data = json.loads(raw_line)
                records.append(parse_record(data, model))
            except (json.JSONDecodeError, ValueError, TypeError) as exc:
                issues.append(f"{path}:{line_number}: {exc}")

    if issues:
        raise DatasetValidationError("\n".join(issues))
    return records


def validate_dataset(
    translation_path: Path,
    provenance_path: Path,
    *,
    check_leakage: bool = True,
) -> tuple[list[TranslationRecord], list[ProvenanceRecord]]:
    """Validate translation records, rights metadata, IDs, and split isolation.

    Split isolation is series-level when multiple series are represented. A
    single-series pilot falls back to chapter-level isolation, as specified in
    DATASET_SPEC.md.
    """
    translations = load_jsonl(translation_path, TranslationRecord)
    provenance = load_jsonl(provenance_path, ProvenanceRecord)
    issues: list[str] = []

    provenance_by_id: dict[str, ProvenanceRecord] = {}
    for record in provenance:
        if record.provenance_id in provenance_by_id:
            issues.append(f"Duplicate provenance_id: {record.provenance_id}")
        provenance_by_id[record.provenance_id] = record
        if record.attribution_required and not record.attribution_text:
            issues.append(
                f"Provenance {record.provenance_id}: attribution is required but attribution_text is empty"
            )
        if record.share_alike_required and record.derivatives_allowed == "not_allowed":
            issues.append(
                f"Provenance {record.provenance_id}: share-alike is required but derivatives are not allowed"
            )

    sample_ids: set[str] = set()
    split_by_series: dict[str, set[str]] = {}
    split_by_chapter: dict[tuple[str, str], set[str]] = {}
    for record in translations:
        if record.sample_id in sample_ids:
            issues.append(f"Duplicate sample_id: {record.sample_id}")
        sample_ids.add(record.sample_id)
        if record.provenance_id not in provenance_by_id:
            issues.append(
                f"Sample {record.sample_id}: provenance_id {record.provenance_id!r} has no rights record"
            )
        split_by_series.setdefault(record.series_id, set()).add(record.split)
        split_by_chapter.setdefault((record.series_id, record.chapter_id), set()).add(record.split)

    if check_leakage:
        if len(split_by_series) > 1:
            for series_id, splits in split_by_series.items():
                if len(splits) > 1:
                    issues.append(f"Series leakage: {series_id} appears in splits {sorted(splits)}")
        else:
            for (series_id, chapter_id), splits in split_by_chapter.items():
                if len(splits) > 1:
                    issues.append(
                        f"Chapter leakage: {series_id}/{chapter_id} appears in splits {sorted(splits)}"
                    )

    if issues:
        raise DatasetValidationError("\n".join(issues))
    return translations, provenance
