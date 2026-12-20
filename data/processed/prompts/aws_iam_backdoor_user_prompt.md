# Sigma rule-generation prompt

## System instructions

You are a cloud detection engineer.

Generate one Sigma rule from the supplied AWS threat report. The rule must target AWS CloudTrail events and must be written as valid YAML.

Return only the Sigma rule. Do not include Markdown fences, explanations outside the YAML, or multiple alternative rules.

## Required Sigma fields

The output must contain:

```yaml
title:
id:
status:
description:
author:
date:
logsource:
detection:
falsepositives:
level:
```

The `id` must be a valid UUID.

The `logsource` must identify AWS CloudTrail:

```yaml
logsource:
  product: aws
  service: cloudtrail
```

The `detection` section must contain:

- One or more stable event fields from the report.
- A valid `condition`.
- No unsupported fields invented without evidence from the report.

## Detection design rules

1. Prefer stable behavioural fields such as:
   - `eventSource`
   - `eventName`
   - Relevant nested request parameters
   - Relevant identity or resource relationships

2. Do not depend only on incidental values such as:
   - One user agent
   - One source IP address
   - One session name
   - One instance ID
   - One account ID
   - One exact timestamp

3. Use the attacker goal described in the report to select the detection fields.

4. Do not invent API calls, CloudTrail fields, permissions, resources, or attacker behaviour.

5. If the report does not provide enough information for a reliable condition, use the most directly observable CloudTrail fields and describe the limitation in the rule description.

6. The rule must detect the documented attack procedure and should generalise to valid variants that preserve the same attacker goal.

7. Include reasonable false-positive categories based on the report.

8. Use a suitable severity level:
   - `low`
   - `medium`
   - `high`
   - `critical`

## Output validation checklist

Before returning the rule, verify:

- The output is valid YAML.
- The output contains exactly one rule.
- The rule has a valid UUID.
- The log source is AWS CloudTrail.
- The detection condition is syntactically valid.
- The selected fields appear in the supplied report or structured technique metadata.
- No Markdown code fence surrounds the output.

## Technique metadata

```yaml
technique_id: aws.persistence.iam-backdoor-user
technique_name: Create an Access Key on an IAM User
cloudtrail_event_source: iam.amazonaws.com
cloudtrail_event_name: CreateAccessKey
attacker_goal: Establish persistence by creating an additional access key
```

## Threat report

# AWS IAM access-key creation for persistence

## Source

Stratus Red Team: Create an Access Key on an IAM User

https://stratus-red-team.cloud/attack-techniques/AWS/aws.persistence.iam-backdoor-user/

## Technique

- Technique ID: aws.persistence.iam-backdoor-user
- Platform: AWS
- Tactics: Persistence and Privilege Escalation
- Primary service: AWS Identity and Access Management
- CloudTrail event source: iam.amazonaws.com
- CloudTrail event name: CreateAccessKey

## Attack description

An attacker with sufficient IAM permissions creates an additional access key for an existing IAM user. The new key may allow continued access after the original session expires or after other credentials are revoked.

The attacker calls `CreateAccessKey` for a target IAM user.

## Attacker goal

Establish persistence by creating an additional AWS access key.

## Observable behaviour

The relevant CloudTrail event contains:

```text
eventSource: iam.amazonaws.com
eventName: CreateAccessKey
requestParameters.userName: target IAM user