"""Typed, dependency-free dataset records and JSON object parsers."""

from dataclasses import dataclass, field
from datetime import date
from typing import Any, Literal, TypeVar

Split = Literal["train", "validation", "test"]


@dataclass(frozen=True)
class DialogueHistory:
    source_text: str
    target_text: str
    approval: str


@dataclass(frozen=True)
class TranslationRecord:
    sample_id: str
    series_id: str
    chapter_id: str
    page_id: str
    bubble_id: str
    source_text: str
    target_text: str
    source_language: Literal["en"]
    target_language: Literal["vi"]
    split: Split
    provenance_id: str
    translation_status: str
    annotator_id: str | None = None
    speaker_id: str | None = None
    addressee_id: str | None = None
    speaker_confidence: float | None = None
    character_profile: dict[str, Any] = field(default_factory=dict)
    relationship_context: dict[str, Any] | None = None
    dialogue_history: list[DialogueHistory] = field(default_factory=list)
    scene_context: str | None = None
    emotion: str | None = None
    speech_act: str | None = None
    style_guide_id: str | None = None
    reviewer_id: str | None = None
    notes: str | None = None


@dataclass(frozen=True)
class ProvenanceRecord:
    provenance_id: str
    source: str
    copyright_owner: str | None
    license_name: str
    commercial_use: Literal["allowed", "not_allowed", "unknown"]
    derivatives_allowed: Literal["allowed", "not_allowed", "unknown"]
    ml_training_allowed: Literal["allowed", "not_allowed", "restricted", "unknown"]
    attribution_required: bool
    share_alike_required: bool
    collected_at: date
    collected_by: str
    attribution_text: str | None = None
    permission_reference: str | None = None
    notes: str | None = None


T = TypeVar("T")


def _object(data: object, label: str) -> dict[str, Any]:
    if not isinstance(data, dict) or any(not isinstance(key, str) for key in data):
        raise ValueError(f"{label} must be a JSON object with string keys")
    return data


def _validate_keys(data: dict[str, Any], required: set[str], optional: set[str], label: str) -> None:
    missing = sorted(required - data.keys())
    extra = sorted(data.keys() - required - optional)
    if missing or extra:
        details = []
        if missing:
            details.append(f"missing fields: {', '.join(missing)}")
        if extra:
            details.append(f"unexpected fields: {', '.join(extra)}")
        raise ValueError(f"{label} " + "; ".join(details))


def _string(data: dict[str, Any], key: str, *, nullable: bool = False) -> str | None:
    value = data.get(key)
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a non-empty string" + (" or null" if nullable else ""))
    return value.strip()


def _nullable_string(data: dict[str, Any], key: str) -> str | None:
    return _string(data, key, nullable=True)


def _translation(data: object) -> TranslationRecord:
    obj = _object(data, "translation record")
    required = {
        "sample_id", "series_id", "chapter_id", "page_id", "bubble_id", "source_text",
        "target_text", "source_language", "target_language", "split", "provenance_id",
        "translation_status",
    }
    optional = {
        "speaker_id", "addressee_id", "speaker_confidence", "character_profile",
        "relationship_context", "dialogue_history", "scene_context", "emotion", "speech_act",
        "style_guide_id", "reviewer_id", "notes",
        "annotator_id",
    }
    _validate_keys(obj, required, optional, "translation record")
    if obj["source_language"] != "en" or obj["target_language"] != "vi":
        raise ValueError("source_language must be 'en' and target_language must be 'vi'")
    if obj["split"] not in {"train", "validation", "test"}:
        raise ValueError("split must be train, validation, or test")
    confidence = obj.get("speaker_confidence")
    if confidence is not None and (
        isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1
    ):
        raise ValueError("speaker_confidence must be a number between 0 and 1 or null")
    profile = obj.get("character_profile", {})
    relationship = obj.get("relationship_context")
    history = obj.get("dialogue_history", [])
    if not isinstance(profile, dict):
        raise ValueError("character_profile must be an object")
    if relationship is not None and not isinstance(relationship, dict):
        raise ValueError("relationship_context must be an object or null")
    if not isinstance(history, list):
        raise ValueError("dialogue_history must be an array")
    parsed_history = []
    for index, item in enumerate(history):
        item_obj = _object(item, f"dialogue_history[{index}]")
        _validate_keys(item_obj, {"source_text", "target_text", "approval"}, set(), f"dialogue_history[{index}]")
        parsed_history.append(
            DialogueHistory(
                source_text=_string(item_obj, "source_text") or "",
                target_text=_string(item_obj, "target_text") or "",
                approval=_string(item_obj, "approval") or "",
            )
        )
    for key in ("scene_context", "emotion", "speech_act", "style_guide_id", "reviewer_id", "notes"):
        if key in obj:
            _nullable_string(obj, key)
    return TranslationRecord(
        **{key: _string(obj, key) for key in required - {"source_language", "target_language", "split"}},
        source_language="en",
        target_language="vi",
        split=obj["split"],
        speaker_id=_nullable_string(obj, "speaker_id"),
        addressee_id=_nullable_string(obj, "addressee_id"),
        speaker_confidence=float(confidence) if confidence is not None else None,
        character_profile=profile,
        relationship_context=relationship,
        dialogue_history=parsed_history,
        scene_context=_nullable_string(obj, "scene_context"),
        emotion=_nullable_string(obj, "emotion"),
        speech_act=_nullable_string(obj, "speech_act"),
        style_guide_id=_nullable_string(obj, "style_guide_id"),
        reviewer_id=_nullable_string(obj, "reviewer_id"),
        notes=_nullable_string(obj, "notes"),
        annotator_id=_nullable_string(obj, "annotator_id"),
    )


def _provenance(data: object) -> ProvenanceRecord:
    obj = _object(data, "provenance record")
    required = {
        "provenance_id", "source", "copyright_owner", "license_name", "commercial_use",
        "derivatives_allowed", "ml_training_allowed", "attribution_required",
        "share_alike_required", "permission_reference", "collected_at", "collected_by",
    }
    optional = {"attribution_text", "notes"}
    _validate_keys(obj, required, optional, "provenance record")
    for key, choices in {
        "commercial_use": {"allowed", "not_allowed", "unknown"},
        "derivatives_allowed": {"allowed", "not_allowed", "unknown"},
        "ml_training_allowed": {"allowed", "not_allowed", "restricted", "unknown"},
    }.items():
        if obj[key] not in choices:
            raise ValueError(f"{key} must be one of {', '.join(sorted(choices))}")
    for key in ("attribution_required", "share_alike_required"):
        if not isinstance(obj[key], bool):
            raise ValueError(f"{key} must be a boolean")
    try:
        collected_at = date.fromisoformat(_string(obj, "collected_at") or "")
    except ValueError as exc:
        raise ValueError("collected_at must be an ISO date (YYYY-MM-DD)") from exc
    return ProvenanceRecord(
        provenance_id=_string(obj, "provenance_id") or "",
        source=_string(obj, "source") or "",
        copyright_owner=_nullable_string(obj, "copyright_owner"),
        license_name=_string(obj, "license_name") or "",
        commercial_use=obj["commercial_use"],
        derivatives_allowed=obj["derivatives_allowed"],
        ml_training_allowed=obj["ml_training_allowed"],
        attribution_required=obj["attribution_required"],
        share_alike_required=obj["share_alike_required"],
        collected_at=collected_at,
        collected_by=_string(obj, "collected_by") or "",
        attribution_text=_nullable_string(obj, "attribution_text"),
        permission_reference=_nullable_string(obj, "permission_reference"),
        notes=_nullable_string(obj, "notes"),
    )


def parse_record(data: object, record_type: type[T]) -> T:
    """Parse a JSON value into one supported typed dataset record."""
    if record_type is TranslationRecord:
        return _translation(data)  # type: ignore[return-value]
    if record_type is ProvenanceRecord:
        return _provenance(data)  # type: ignore[return-value]
    raise TypeError(f"Unsupported record type: {record_type!r}")
