
## 4. Replace `docs/experiment-log.md`

```markdown
# Experiment Log

This file records experiments, configuration changes, results, and problems.

## Project initialization

**Date:** 2026-12-19

**Status:** Complete

The local repository was initialized and pushed to GitHub.

**Initial commit:** `5a5fe21`

**Repository:** https://github.com/omamishra8051-source/cloud-detection-rule-stress-testing

## Next experiment

The first experiment will be planned after:

- The Python environment is created.
- Dependencies are installed.
- The first AWS technique is selected.
- The test account configuration is documented.

## Experiment entry template

### Experiment ID

`EXP-XXXX`

### Date

`YYYY-MM-DD`

### Objective

Describe what the experiment tests.

### Technique

State the AWS technique and MITRE ATT&CK mapping.

### Configuration

Record model, prompt, AWS region, account configuration, and tool versions.

### Input

Describe the threat report, rule, attack procedure, or variant.

### Expected result

State the expected outcome before execution.

### Actual result

Record what happened.

### Detection result

- Detected: Yes/No
- Alert count:
- Relevant log events:
- False alarms:

### Files created

List generated rules, logs, scripts, and result files.

### Notes

Record problems, changes, and follow-up actions.

## EXP-0001: Baseline versus generalized detection

**Date:** 2026-12-19

**Status:** Complete

### Objective

Test whether an over-specific detection rule misses a valid attack variant while a generalized rule detects both the original attack and the variant.

### Technique

```text
aws.discovery.ec2-download-user-data

## EXP-0002: Held-out variant evaluation

**Date:** 2026-12-19

**Status:** Complete

### Objective

Test whether the generalized rule detects a valid attack variant that was not used during refinement.

### Evaluation split

- Original attack: used for baseline testing.
- Variant 01: observed during refinement.
- Variant 02: held out until final evaluation.
- Benign event: used for false-alarm testing.

### Results

| Rule | Original | Observed Variant 01 | Held-out Variant 02 | Benign event |
|---|---:|---:|---:|---:|
| Over-specific baseline | Detected | Missed | Missed | Ignored |
| Generalized rule | Detected | Detected | Detected | Ignored |

### Interpretation

The baseline rule failed on the held-out variant because it included the original user-agent value. The generalized rule detected the held-out variant because it used the stable CloudTrail behaviour: `DescribeInstanceAttribute` with the `userData` attribute.

The result provides an initial example of generalisation beyond the exact attack procedure. The experiment is limited to one technique and one held-out variant.

## EXP-0003: Benign near-miss false-alarm evaluation

**Date:** 2026-12-19

**Status:** Complete

### Objective

Measure whether the generalized rule creates false alarms when approved activity produces the same CloudTrail event pattern as the simulated attack.

### Added benign activity

An approved operations role requested EC2 user data through:

```text
ec2:DescribeInstanceAttribute
requestParameters.attribute: userData