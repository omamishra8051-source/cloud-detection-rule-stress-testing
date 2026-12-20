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