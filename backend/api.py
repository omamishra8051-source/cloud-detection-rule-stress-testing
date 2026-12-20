from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


ROOT = Path(__file__).resolve().parents[1]

app = FastAPI(
    title="Cloud Detection Stress Testing API",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


experiments = {}


TECHNIQUE_SLUGS = {
    "aws.discovery.ec2-download-user-data": "aws_ec2_download_userdata",
    "aws.persistence.iam-backdoor-user": "aws_iam_backdoor_user",
}


class ExperimentCreate(BaseModel):
    report: str = Field(min_length=1)
    technique: str = "aws.discovery.ec2-download-user-data"


def update_agent_status(experiment_id, agent_name, status):
    experiments[experiment_id]["agents"][agent_name] = status


def run_command(command):
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    if result.returncode != 0:
        error_message = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(error_message)

    return result.stdout.strip()


def run_defender_agent(experiment_id):
    experiment = experiments[experiment_id]
    technique = experiment["technique"]

    try:
        update_agent_status(experiment_id, "defender", "running")
        experiment["status"] = "running"

        if technique not in TECHNIQUE_SLUGS:
            raise ValueError(
                f"Unsupported technique for the current MVP: {technique}"
            )

        slug = TECHNIQUE_SLUGS[technique]
        experiment_dir = (
            ROOT
            / "data"
            / "processed"
            / "experiments"
            / experiment_id
        )
        experiment_dir.mkdir(parents=True, exist_ok=True)

        report_path = experiment_dir / "threat_report.md"
        prompt_path = experiment_dir / "generation_prompt.md"
        rule_path = experiment_dir / f"{slug}_generated.yml"

        report_path.write_text(
            experiment["report"],
            encoding="utf-8",
        )

        build_prompt_command = [
            sys.executable,
            "scripts/build_rule_prompt.py",
            "--technique",
            technique,
            "--threat-report",
            str(report_path),
            "--output",
            str(prompt_path),
        ]

        prompt_output = run_command(build_prompt_command)

        generate_rule_command = [
            sys.executable,
            "scripts/generate_llm_rule.py",
            "--prompt",
            str(prompt_path),
            "--output",
            str(rule_path),
        ]

        generation_output = run_command(generate_rule_command)

        validate_rule_command = [
            sys.executable,
            "scripts/validate_sigma_rule.py",
            "--rule",
            str(rule_path),
        ]

        validation_output = run_command(validate_rule_command)

        experiment["status"] = "defender_completed"
        experiment["agents"]["defender"] = "completed"
        experiment["artifacts"] = {
            "report": str(report_path.relative_to(ROOT)),
            "prompt": str(prompt_path.relative_to(ROOT)),
            "generated_rule": str(rule_path.relative_to(ROOT)),
        }
        experiment["defender"] = {
            "prompt_builder_output": prompt_output,
            "generation_output": generation_output,
            "validation_output": validation_output,
        }

    except Exception as error:
        experiment["status"] = "failed"
        experiment["agents"]["defender"] = "failed"
        experiment["error"] = str(error)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "cloud-detection-stress-testing-api",
    }


@app.post("/api/experiments")
def create_experiment(
    request: ExperimentCreate,
    background_tasks: BackgroundTasks,
):
    experiment_id = f"EXP-{uuid4().hex[:8].upper()}"

    experiment = {
        "experiment_id": experiment_id,
        "status": "queued",
        "technique": request.technique,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "agents": {
            "defender": "queued",
            "attacker": "waiting",
            "evaluator": "waiting",
        },
        "report": request.report,
    }

    experiments[experiment_id] = experiment

    background_tasks.add_task(
        run_defender_agent,
        experiment_id,
    )

    return experiment


@app.get("/api/experiments/{experiment_id}")
def get_experiment(experiment_id: str):
    experiment = experiments.get(experiment_id)

    if experiment is None:
        return {
            "error": "Experiment not found",
            "experiment_id": experiment_id,
        }

    return experiment