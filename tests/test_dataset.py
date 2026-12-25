import json
import sys
import tempfile
from pathlib import Path
from typing import Callable

import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from comic_translator.dataset import DatasetValidationError, load_jsonl, validate_dataset
from comic_translator.models import TranslationRecord

ROOT = Path(__file__).resolve().parents[1]


class DatasetTests(unittest.TestCase):
    def test_pilot_manifests_validate(self) -> None:
        records, provenance = validate_dataset(
            ROOT / "data/manifests/translation.jsonl",
            ROOT / "data/manifests/provenance.jsonl",
            check_leakage=True,
        )
        self.assertEqual(len(records), 3)
        self.assertEqual(len(provenance), 1)


    def test_rejects_duplicate_sample_ids(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            translation_path = self.mutated_manifest(directory, lambda rows: rows[1].update(sample_id=rows[0]["sample_id"]))
            with self.assertRaisesRegex(DatasetValidationError, "Duplicate sample_id"):
                validate_dataset(translation_path, ROOT / "data/manifests/provenance.jsonl", check_leakage=False)


    def test_rejects_chapter_leakage_in_single_series(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            translation_path = self.mutated_manifest(directory, lambda rows: rows[1].update(chapter_id=rows[0]["chapter_id"]))
            with self.assertRaisesRegex(DatasetValidationError, "Chapter leakage"):
                validate_dataset(translation_path, ROOT / "data/manifests/provenance.jsonl", check_leakage=True)


    def test_rejects_missing_provenance_reference(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            translation_path = self.mutated_manifest(directory, lambda rows: rows[0].update(provenance_id="missing"))
            with self.assertRaisesRegex(DatasetValidationError, "has no rights record"):
                validate_dataset(translation_path, ROOT / "data/manifests/provenance.jsonl", check_leakage=False)


    def test_loader_reports_invalid_jsonl_line(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.jsonl"
            path.write_text('{"sample_id":\n', encoding="utf-8")
            with self.assertRaisesRegex(DatasetValidationError, r"bad.jsonl:1"):
                load_jsonl(path, TranslationRecord)

    @staticmethod
    def mutated_manifest(directory: str, mutate: Callable[[list[dict[str, object]]], None]) -> Path:
        source = ROOT / "data/manifests/translation.jsonl"
        rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines()]
        mutate(rows)
        path = Path(directory) / "translation.jsonl"
        path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows), encoding="utf-8")
        return path


if __name__ == "__main__":
    unittest.main()
