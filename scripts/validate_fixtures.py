import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator


def main():
    parser = argparse.ArgumentParser(
        description="Validate synthetic CloudTrail fixtures."
    )
    parser.add_argument("--schema", required=True)
    parser.add_argument("--logs", required=True)
    args = parser.parse_args()

    schema_path = Path(args.schema)
    log_directory = Path(args.logs)

    with schema_path.open("r", encoding="utf-8") as file:
        schema = json.load(file)

    validator = Draft202012Validator(schema)
    failures = 0
    total = 0

    for log_path in sorted(log_directory.rglob("*.json")):
        total += 1

        with log_path.open("r", encoding="utf-8") as file:
            document = json.load(file)

        errors = sorted(
            validator.iter_errors(document),
            key=lambda error: list(error.path),
        )

        if errors:
            failures += 1
            print(f"INVALID | {log_path}")

            for error in errors:
                location = ".".join(str(item) for item in error.path)
                print(f"  {location}: {error.message}")
        else:
            print(f"VALID   | {log_path}")

    print(f"Checked {total} fixture(s).")

    if failures:
        raise SystemExit(
            f"{failures} fixture(s) failed schema validation."
        )

    print("All fixtures passed schema validation.")


if __name__ == "__main__":
    main()