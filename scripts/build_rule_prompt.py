import argparse
from pathlib import Path

import yaml


def load_yaml(path):
    with path.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def find_technique(techniques, technique_id):
    for technique in techniques:
        if technique["id"] == technique_id:
            return technique

    raise ValueError(
        f"Technique not found in config/techniques.yaml: {technique_id}"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Build an LLM-ready Sigma rule-generation prompt."
    )

    parser.add_argument("--technique", required=True)
    parser.add_argument(
        "--threat-report",
        help="Optional report path relative to the project root.",
    )
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]

    prompt_template_path = root / "prompts/sigma_rule_generation.md"
    generation_config_path = root / "config/rule_generation.yaml"
    techniques_config_path = root / "config/techniques.yaml"

    prompt_template = prompt_template_path.read_text(encoding="utf-8")
    generation_config = load_yaml(generation_config_path)
    techniques_config = load_yaml(techniques_config_path)

    technique = find_technique(
        techniques_config["techniques"],
        args.technique,
    )

    if args.threat_report:
        report_path = Path(args.threat_report)

        if not report_path.is_absolute():
            report_path = root / report_path
    else:
        report_path = root / next(
            item["report"]
            for item in generation_config["techniques"]
            if item["id"] == args.technique
        )

    if not report_path.exists():
        raise FileNotFoundError(
            f"Threat report not found: {report_path}"
        )

    threat_report = report_path.read_text(encoding="utf-8")

    replacements = {
        "{{TECHNIQUE_ID}}": technique["id"],
        "{{TECHNIQUE_NAME}}": technique["name"],
        "{{EVENT_SOURCE}}": technique["cloudtrail_event_source"],
        "{{EVENT_NAME}}": technique["cloudtrail_event_name"],
        "{{ATTACKER_GOAL}}": technique["attacker_goal"],
        "{{THREAT_REPORT}}": threat_report,
    }

    rendered_prompt = prompt_template

    for placeholder, value in replacements.items():
        rendered_prompt = rendered_prompt.replace(
            placeholder,
            str(value),
        )

    unresolved = [
        placeholder
        for placeholder in replacements
        if placeholder in rendered_prompt
    ]

    if unresolved:
        raise ValueError(
            f"Unresolved placeholders: {', '.join(unresolved)}"
        )

    output_path = root / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered_prompt, encoding="utf-8")

    print(f"Prompt written to {output_path}")


if __name__ == "__main__":
    main()