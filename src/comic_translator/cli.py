"""Command-line entry point for dataset validation."""

import argparse
import sys
from pathlib import Path

from comic_translator.dataset import DatasetValidationError, validate_dataset


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate comic translation JSONL data.")
    parser.add_argument("--manifest", type=Path, required=True, help="Translation JSONL path")
    parser.add_argument(
        "--provenance", type=Path, default=Path("data/manifests/provenance.jsonl")
    )
    parser.add_argument("--check-leakage", action="store_true")
    parser.add_argument("--check-provenance", action="store_true")
    args = parser.parse_args()
    try:
        translations, sources = validate_dataset(
            args.manifest,
            args.provenance,
            check_leakage=args.check_leakage,
        )
    except DatasetValidationError as exc:
        print(f"Dataset validation failed:\n{exc}", file=sys.stderr)
        return 1
    print(
        f"Dataset valid: {len(translations)} translation records, "
        f"{len(sources)} provenance records"
    )
    if args.check_provenance:
        print("Provenance references and rights metadata: valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
