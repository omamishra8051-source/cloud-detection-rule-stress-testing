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