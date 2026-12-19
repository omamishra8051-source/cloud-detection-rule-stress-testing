from pathlib import Path

from scripts.test_detection import event_matches, load_events


ROOT = Path(__file__).resolve().parents[1]

GENERALIZED_RULE = ROOT / "rules/generated/aws_ec2_download_userdata.yml"
BASELINE_RULE = ROOT / "rules/generated/aws_ec2_download_userdata_baseline.yml"

ORIGINAL_LOG = (
    ROOT
    / "data/raw/cloudtrail/original/ec2_download_userdata_original.json"
)
OBSERVED_VARIANT_LOG = (
    ROOT
    / "data/raw/cloudtrail/variants/ec2_download_userdata_variant_01.json"
)
HELD_OUT_VARIANT_LOG = (
    ROOT
    / "data/raw/cloudtrail/held-out/ec2_download_userdata_variant_02.json"
)
BENIGN_LOG = (
    ROOT
    / "data/raw/cloudtrail/benign/ec2_describe_instance_benign.json"
)


def load_rule_selection(rule_path):
    import yaml

    with rule_path.open("r", encoding="utf-8") as file:
        rule = yaml.safe_load(file)

    return rule["detection"]["selection"]


def rule_detects(rule_path, log_path):
    selection = load_rule_selection(rule_path)
    events = load_events(log_path)

    return any(
        event_matches(event, selection)
        for event in events
    )


def test_generalized_rule_detects_original():
    assert rule_detects(GENERALIZED_RULE, ORIGINAL_LOG)


def test_generalized_rule_detects_observed_variant():
    assert rule_detects(GENERALIZED_RULE, OBSERVED_VARIANT_LOG)


def test_generalized_rule_detects_held_out_variant():
    assert rule_detects(GENERALIZED_RULE, HELD_OUT_VARIANT_LOG)


def test_generalized_rule_ignores_benign_event():
    assert not rule_detects(GENERALIZED_RULE, BENIGN_LOG)


def test_baseline_rule_misses_observed_variant():
    assert not rule_detects(BASELINE_RULE, OBSERVED_VARIANT_LOG)


def test_baseline_rule_misses_held_out_variant():
    assert not rule_detects(BASELINE_RULE, HELD_OUT_VARIANT_LOG)


def test_baseline_rule_detects_original():
    assert rule_detects(BASELINE_RULE, ORIGINAL_LOG)


def test_baseline_rule_ignores_benign_event():
    assert not rule_detects(BASELINE_RULE, BENIGN_LOG)