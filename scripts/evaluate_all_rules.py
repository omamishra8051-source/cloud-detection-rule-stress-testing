import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml


EXPECTED_BY_CATEGORY = {
    "original": True,
    "variants": True,
    "held-out": True,
    "benign": False,
}


def get_nested_value(event, dotted_key):
    value = event

    for part in dotted_key.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]

    return value


def matches_conditions(event, detection):
    selection_matches = all(
        get_nested_value(event, field) == expected
        for field, expected in detection["selection"].items()
    )

    if not selection_matches:
        return False

    condition = detection.get("condition", "selection")

    if condition == "selection":
        return True

    if " and not " in condition:
        excluded_name = condition.split(" and not ", 1)[1].strip()

        excluded_matches = all(
            get_nested_value(event, field) == expected
            for field, expected in detection[excluded_name].items()
        )

        return not excluded_matches

    raise ValueError(f"Unsupported condition: {condition}")


def load_events(path):
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data.get("Records", [data])


def evaluate_rule(rule_name, rule_path, log_directory):
    with rule_path.open("r", encoding="utf-8") as file:
        rule = yaml.safe_load(file)

    detection = rule["detection"]
    records = []

    for log_path in sorted(log_directory.rglob("*.json")):
        category = log_path.parent.name

        if category not in EXPECTED_BY_CATEGORY:
            continue

        detected = any(
            matches_conditions(event, detection)
            for event in load_events(log_path)
        )

        expected = EXPECTED_BY_CATEGORY[category]

        records.append(
            {
                "rule": rule_name,
                "file": str(log_path),
                "category": category,
                "detected": detected,
                "expected": expected,
                "correct": detected == expected,
            }
        )

    true_positives = sum(
        item["detected"] and item["expected"]
        for item in records
    )
    false_negatives = sum(
        not item["detected"] and item["expected"]
        for item in records
    )
    false_positives = sum(
        item["detected"] and not item["expected"]
        for item in records
    )
    true_negatives = sum(
        not item["detected"] and not item["expected"]
        for item in records
    )

    positive_count = true_positives + false_negatives
    benign_count = false_positives + true_negatives

    return {
        "rule": rule_name,
        "rule_path": str(rule_path),
        "metrics": {
            "total_files": len(records),
            "true_positives": true_positives,
            "false_negatives": false_negatives,
            "false_positives": false_positives,
            "true_negatives": true_negatives,
            "detection_rate": (
                true_positives / positive_count
                if positive_count
                else 0.0
            ),
            "false_alarm_rate": (
                false_positives / benign_count
                if benign_count
                else 0.0
            ),
        },
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--generalized", required=True)
    parser.add_argument("--refined", required=True)
    parser.add_argument("--logs", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    log_directory = Path(args.logs)

    results = {
        "experiment_id": "EXP-0004",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "evaluations": [
            evaluate_rule(
                "baseline",
                Path(args.baseline),
                log_directory,
            ),
            evaluate_rule(
                "generalized",
                Path(args.generalized),
                log_directory,
            ),
            evaluate_rule(
                "context_aware_refined",
                Path(args.refined),
                log_directory,
            ),
        ],
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)

    for evaluation in results["evaluations"]:
        metrics = evaluation["metrics"]
        print(
            f"{evaluation['rule']}: "
            f"detection_rate={metrics['detection_rate']:.2f}, "
            f"false_alarm_rate={metrics['false_alarm_rate']:.2f}, "
            f"false_negatives={metrics['false_negatives']}"
        )

    print(f"Results written to {output_path}")


if __name__ == "__main__":
    main()