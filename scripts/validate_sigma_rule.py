import argparse
import uuid
from pathlib import Path

import yaml


REQUIRED_FIELDS = {
    "title",
    "id",
    "status",
    "description",
    "author",
    "date",
    "logsource",
    "detection",
    "falsepositives",
    "level",
}


def validate_rule(path):
    text = path.read_text(encoding="utf-8")

    if "```" in text:
        raise ValueError("Rule must not contain Markdown code fences.")

    if "{{" in text or "}}" in text:
        raise ValueError("Rule contains unresolved template placeholders.")

    try:
        rule = yaml.safe_load(text)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML: {error}") from error

    if not isinstance(rule, dict):
        raise ValueError("Rule must be a YAML mapping.")

    missing = REQUIRED_FIELDS - set(rule)
    if missing:
        raise ValueError(
            f"Missing required fields: {', '.join(sorted(missing))}"
        )

    try:
        uuid.UUID(str(rule["id"]))
    except ValueError as error:
        raise ValueError("The rule id is not a valid UUID.") from error

    logsource = rule["logsource"]

    if logsource.get("product") != "aws":
        raise ValueError("logsource.product must be 'aws'.")

    if logsource.get("service") != "cloudtrail":
        raise ValueError(
            "logsource.service must be 'cloudtrail'."
        )

    detection = rule["detection"]

    if not isinstance(detection, dict):
        raise ValueError("detection must be a YAML mapping.")

    if "condition" not in detection:
        raise ValueError(
            "detection must contain a condition."
        )

    if "selection" not in detection:
        raise ValueError(
            "detection must contain a selection."
        )

    if not isinstance(detection["selection"], dict):
        raise ValueError("detection.selection must be a mapping.")

    if not detection["selection"]:
        raise ValueError(
            "detection.selection must not be empty."
        )

    if not isinstance(rule["falsepositives"], list):
        raise ValueError(
            "falsepositives must be a YAML list."
        )

    return rule


def main():
    parser = argparse.ArgumentParser(
        description="Validate a Sigma rule for this project."
    )
    parser.add_argument("--rule", required=True)
    args = parser.parse_args()

    rule_path = Path(args.rule)

    try:
        rule = validate_rule(rule_path)
    except ValueError as error:
        print(f"INVALID: {error}")
        raise SystemExit(1) from error

    print(f"VALID: {rule_path}")
    print(f"Title: {rule['title']}")
    print(f"Condition: {rule['detection']['condition']}")


if __name__ == "__main__":
    main()