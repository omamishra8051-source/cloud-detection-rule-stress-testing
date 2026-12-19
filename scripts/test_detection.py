import argparse
import json
from pathlib import Path

import yaml


def get_nested_value(event, dotted_key):
    value = event

    for part in dotted_key.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]

    return value


def event_matches(event, selection):
    for field, expected_value in selection.items():
        actual_value = get_nested_value(event, field)

        if actual_value != expected_value:
            return False

    return True

def rule_matches_event(event, detection):
    selection_matches = event_matches(
        event,
        detection["selection"],
    )

    if not selection_matches:
        return False

    condition = detection.get("condition", "selection")

    if condition == "selection":
        return True

    if " and not " in condition:
        excluded_name = condition.split(" and not ", 1)[1].strip()
        excluded_matches = event_matches(
            event,
            detection[excluded_name],
        )
        return not excluded_matches

    raise ValueError(
        f"Unsupported Sigma condition: {condition}"
    )


def load_events(path):
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if "Records" in data:
        return data["Records"]

    return [data]


def main():
    parser = argparse.ArgumentParser(
        description="Run a local smoke test for a simplified Sigma selection."
    )
    parser.add_argument("--rule", required=True)
    parser.add_argument("--logs", required=True)
    args = parser.parse_args()

    with open(args.rule, "r", encoding="utf-8") as file:
        rule = yaml.safe_load(file)

    detection = rule["detection"]
    log_directory = Path(args.logs)

    log_files = sorted(log_directory.rglob("*.json"))

    if not log_files:
        raise SystemExit("No JSON log files found.")

    failures = 0

    for log_file in log_files:
        events = load_events(log_file)
        detected = any(
            rule_matches_event(event, detection)
             for event in events
         )

        category = log_file.parent.name
        expected = category != "benign"

        result = "PASS" if detected == expected else "FAIL"

        if result == "FAIL":
            failures += 1

        print(
            f"{result} | "
            f"category={category} | "
            f"detected={detected} | "
            f"expected={expected} | "
            f"file={log_file.name}"
        )

    if failures:
        raise SystemExit(f"{failures} detection test(s) failed.")

    print("All detection tests passed.")


if __name__ == "__main__":
    main()