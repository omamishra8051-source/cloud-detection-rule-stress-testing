# Stress-Testing LLM-Generated Cloud Detection Rules Against Attack Variants

Om · RV College of Engineering · Project proposal · December 2026

## Abstract

Large language models can turn threat reports into detection rules. A rule that fires on one scripted attack may still miss an attacker who reaches the same goal another way. This project builds two AI agents, a defender that writes Sigma rules and an attacker that tries to evade them, and measures how robust the rules are in a sandbox AWS account.

The novelty of this project is a goal-preserving evaluation method that tests whether LLM-generated AWS detection rules generalise to unseen attack procedures that achieve the same attacker objective. The study will compare ordinary rule refinement with goal-aware refinement and will measure performance on attack variants that were not used during refinement.

## Problem statement

Existing work generates Sigma rules from cloud threat intelligence, and rule evasion has been studied for Windows SIEM rules. This project asks how easily LLM-generated **cloud** rules can be evaded, and whether an adversarial feedback loop improves them.

Existing studies generate detection rules from threat intelligence or evaluate rule evasion. This project focuses on whether LLM-generated cloud rules detect an attacker’s objective rather than only the exact API sequence described in a report. It will generate valid AWS attack variants that achieve the same goal through different procedures and test the rules on variants that were not used during refinement.

## Objectives

1. Generate Sigma rules for AWS attack techniques from threat reports, mapped to MITRE ATT&CK.
2. Verify each rule against an emulated attack.
3. Generate **goal-preserving attack variants** that achieve the same attacker objective through different API sequences or cloud resources.
4. Separate attack variants used for refinement from **held-out variants** used only for final evaluation.
5. Compare ordinary rule refinement with **goal-aware refinement**, where the defender is told why the variant still achieves the same attacker goal.
6. Measure detection, evasion, false alarms, and improvement on held-out variants.

## Methodology

1. **Setup:** An isolated AWS account will be created with CloudTrail logging, a budget limit, restricted permissions, and automatic cleanup controls.

2. **Intelligence input:** Select 8 to 10 techniques supported by Stratus Red Team.

3. **Rule generation:** The defender agent reads a report and writes a Sigma rule.

4. **Baseline test:** Replay the attack with Stratus Red Team and run the rule on the resulting logs.

5. **Goal-preserving evasion:** The attacker agent proposes variants from an approved list of API actions. Each variant must achieve the same attacker goal as the original attack. A person reviews each variant before execution, and the environment verifies that the required outcome was achieved. Variants are divided into training variants and held-out variants.

6. **Refinement:** Compare two approaches. In the first, the defender sees only the missed CloudTrail events. In the second, the defender also receives the attacker goal and an explanation of how the variant differs from the original procedure.

7. **Evaluation:** Test both revised rules on the original attacks, known variants, held-out variants, and normal activity.

MCP servers give the agents controlled access to log queries, rule testing, and attack execution.

**Tools:** Python, an LLM API, MCP, Sigma and pySigma, Stratus Red Team, AWS CloudTrail, and Athena.

## Evaluation metrics

| Metric | Meaning |
| --- | --- |
| Rule validity | Share of rules that parse and run |
| Baseline detection | Share of original attacks detected |
| Evasion rate | Share of successful variants that are missed |
| Held-out detection | Share of valid attack variants detected when they were not shown during refinement |
| Goal-preserving variant validity | Share of generated variants that achieve the same attacker objective as the original attack |
| Improvement | Difference in held-out detection between ordinary refinement and goal-aware refinement |
| False alarms | Alerts raised on normal activity |

The main comparison will be between ordinary refinement and goal-aware refinement. The revised rules will be evaluated on both known variants and held-out variants.

A variant will count as valid only if it achieves the same attacker goal as the original attack. For example, if the original attack obtains access to a protected S3 object, a valid variant must also obtain access to that object or achieve the same defined outcome through a different procedure.

## Expected outcomes

- A working pipeline from threat report to tested detection rule.
- A labelled set of cloud attack variants and their CloudTrail logs.
- A small labelled set of AWS attack variants that achieve the same goal through different procedures.
- A comparison of ordinary refinement and goal-aware refinement.
- Measurements showing whether refinement improves detection of unseen variants or only memorises variants seen during testing.
- Measurements of how often first-version rules are evaded and how much refinement helps.
- Measurements of false alarms on normal activity.
- No result is assumed in advance.

## Scope and limitations

AWS only, with a small set of techniques. Normal activity in a test account is simpler than in a real organisation, so false alarm rates may be optimistic.

The attacker agent will use only approved API actions in an isolated sandbox account. Each proposed variant will be reviewed before execution, and the intended attacker goal will be checked after execution.

The contribution is deliberately narrow: a goal-preserving evaluation method for testing the generalisation of LLM-generated AWS detection rules to unseen attack procedures. The project will not claim novelty for LLM-based rule generation or attack evasion in general.

## Course relevance

Cloud Security: IAM, logging, monitoring, threat detection and cloud penetration testing. Threat Intelligence: threat modelling, adversary playbooks, MITRE ATT&CK and TTPs.

## References

1. [LLMCloudHunter: Harnessing LLMs for Automated Extraction of Detection Rules from Cloud-Based CTI](https://arxiv.org/pdf/2407.05194), WWW 2025.
2. Uetz et al., [You Cannot Escape Me: Detecting Evasions of SIEM Rules in Enterprise Networks](https://www.usenix.org/conference/usenixsecurity24/presentation/uetz), USENIX Security 2024.
3. [From Texts to Rules: Generating Sigma Rules with Large Language Models from Cyber Threat Reports](https://www.usenix.org/system/files/usenixsecurity26-cai.pdf), USENIX Security 2026.
4. [CTI-REALM: Benchmark to Evaluate Agent Performance on Security Detection Rule Generation Capabilities](https://arxiv.org/pdf/2603.13517), arXiv 2026.
5. [Automated Rule Mutation for Emerging Attack Variants using Infrastructure-Aware Technique Proximity](https://arxiv.org/pdf/2610.24162), arXiv 2026.
6. [From Threat Intelligence to Detection: Knowledge-driven Enrichment and Template-based Rule Grounding for Automated Sigma Rule Generation](https://arxiv.org/pdf/2608.19011), arXiv 2026.