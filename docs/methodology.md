
## 2. Replace `docs/proposal.md`

Copy the minimal updated proposal we prepared earlier into this file.

## 3. Replace `docs/methodology.md`

```markdown
# Methodology

## 1. Environment

The project will use an isolated AWS account or sandbox environment with:

- AWS CloudTrail enabled
- Restricted IAM permissions
- Budget alerts
- No production data
- Human approval before attack execution
- Automatic cleanup of created resources

## 2. Technique selection

The project will select 8 to 10 AWS techniques supported by Stratus Red Team.

Each technique will be documented with:

- MITRE ATT&CK mapping
- Attacker goal
- Required permissions
- Required AWS resources
- Expected CloudTrail events
- Success condition

## 3. Rule generation

The defender agent will receive a threat report and generate a Sigma rule for the associated AWS CloudTrail activity.

Each rule will be stored in:

```text
rules/generated/