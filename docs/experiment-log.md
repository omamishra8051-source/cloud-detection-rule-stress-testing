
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

## EXP-0004: Context-aware rule refinement

**Date:** 2026-12-19

**Status:** Complete

### Objective

Test whether a context-aware refinement can reduce false alarms without reducing detection of original, observed, or held-out attack variants.

### Rules compared

1. **Baseline rule:** Includes the original user-agent value.
2. **Generalized rule:** Uses only stable CloudTrail event fields.
3. **Context-aware refined rule:** Uses the generalized conditions but excludes the approved `operations-role`.

### Results

| Rule | Detection rate | False-alarm rate | False negatives |
|---|---:|---:|---:|
| Baseline | 0.33 | 0.00 | 2 |
| Generalized | 1.00 | 0.50 | 0 |
| Context-aware refined | 1.00 | 0.00 | 0 |

### Interpretation

The baseline rule detected the original attack but missed both attack variants because it depended on the original user-agent value.

The generalized rule detected all attack events, including the held-out variant, but produced a false alarm on approved operations activity.

The context-aware refined rule excluded the documented approved operations role. It preserved detection of the original, observed, and held-out attack variants while removing the false alarm in this dataset.

The result is limited to one technique, two variants, and two benign events. The exclusion condition may not generalise to every organisation and must be evaluated against additional identities and workflows.

## EXP-0005: IAM access-key detection evaluation

**Date:** 2026-12-20

**Status:** Complete

### Objective

Evaluate baseline, generalized, and context-aware refined rules for the IAM access-key creation technique.

### Technique

```text
aws.persistence.iam-backdoor-user


Then add this summary:

```markdown
## Cross-technique pilot summary

The project has now evaluated two AWS techniques using the same local pipeline.

| Technique | Baseline detection | Generalized detection | Refined detection | Generalized false alarms | Refined false alarms |
|---|---:|---:|---:|---:|---:|
| EC2 user-data retrieval | 0.33 | 1.00 | 1.00 | 0.50 | 0.00 |
| IAM access-key creation | 0.33 | 1.00 | 1.00 | 1.00 | 0.00 |

Across both pilot techniques, the baseline rules missed valid variants. Generalized rules detected the variants but produced false alarms on approved activity. Context-aware refinement restored the false-alarm rate to zero in the current synthetic datasets while preserving attack detection.

These results are preliminary because the evaluation uses synthetic CloudTrail logs and a small number of variants.

@'

## EXP-LLM-EC2-0001 — Gemini-generated rule and context-aware refinement

**Date:** 2026-12-20  
**Technique:** `aws.discovery.ec2-download-user-data`  
**Provider:** Google Gemini API through Google AI Studio Free Tier  
**Model:** `gemini-3.5-flash-lite`  
**Prompt:** `data/processed/prompts/aws_ec2_download_userdata_prompt.md`

### Generated rule

`rules/generated/llm/aws_ec2_download_userdata_llm.yml`

The generated Sigma rule passed local validation. It detected the original attack, the observed variant, and the held-out variant. It also detected the approved `operations-role` user-data retrieval near-miss.

| Case | Result |
|---|---|
| Original attack | Detected |
| Observed variant | Detected |
| Held-out variant | Detected |
| Ordinary benign activity | Ignored |
| Approved operations-role activity | False positive |

Generated-rule detection rate was `1.00` across the three attack cases. The false-alarm rate was `0.50` across the two benign cases.

### Context-aware refinement

`rules/refined/llm/aws_ec2_download_userdata_llm_context_aware.yml`

The refined rule excluded:

```text
userIdentity.sessionContext.sessionIssuer.userName: operations-role

@'

## EXP-LLM-IAM-0001 — Gemini-generated rule and context-aware refinement

**Date:** 2026-12-20  
**Technique:** `aws.persistence.iam-backdoor-user`  
**Provider:** Google Gemini API through Google AI Studio Free Tier  
**Model:** `gemini-3.5-flash-lite`  
**Prompt:** `data/processed/prompts/aws_iam_backdoor_user_prompt.md`

### Generated rule

`rules/generated/llm/aws_iam_backdoor_user_llm.yml`

The generated Sigma rule passed local validation and detected all three IAM attack cases, including the held-out variant. It also detected the approved key-rotation workflow.

| Case | Result |
|---|---|
| Original attack | Detected |
| Observed variant | Detected |
| Held-out variant | Detected |
| Approved key-rotation activity | False positive |

Generated-rule detection rate was `1.00` across the three attack cases. The false-alarm rate was `1.00` across the one benign case.

### Context-aware refinement

`rules/refined/llm/aws_iam_backdoor_user_llm_context_aware.yml`

The refined rule excluded:

```text
userIdentity.sessionContext.sessionIssuer.userName: operations-role