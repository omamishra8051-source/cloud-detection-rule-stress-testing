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
technique_id: aws.discovery.ec2-download-user-data
technique_name: Download EC2 Instance User Data
cloudtrail_event_source: ec2.amazonaws.com
cloudtrail_event_name: DescribeInstanceAttribute
attacker_goal: Attempt to retrieve EC2 instance user data
```

## Threat report

# AWS EC2 user-data retrieval

## Source

Stratus Red Team: Download EC2 Instance User Data

https://stratus-red-team.cloud/attack-techniques/AWS/aws.discovery.ec2-download-user-data/

## Technique

- Technique ID: aws.discovery.ec2-download-user-data
- Platform: AWS
- Tactic: Discovery
- Primary service: Amazon EC2
- CloudTrail event source: ec2.amazonaws.com
- CloudTrail event name: DescribeInstanceAttribute

## Attack description

An attacker with access to AWS credentials attempts to retrieve EC2 instance user data. User data may contain installation scripts, configuration values, or secrets that were included during instance deployment.

The attacker calls `DescribeInstanceAttribute` and requests the `userData` attribute for one or more EC2 instances.

## Attacker goal

Attempt to retrieve EC2 instance user data.

## Observable behaviour

The relevant CloudTrail event contains:

```text
eventSource: ec2.amazonaws.com
eventName: DescribeInstanceAttribute
requestParameters.attribute: userData