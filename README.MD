# Cloud Detection Rule Stress Testing

This project evaluates whether large language models can generate AWS cloud detection rules that generalise beyond the exact attack procedure described in a threat report.

The project uses two agents:

- A defender agent that generates and refines Sigma detection rules.
- An attacker agent that proposes AWS attack variants.

A variant is valid only when it achieves the same attacker goal as the original attack. The project compares ordinary refinement with goal-aware refinement and evaluates both approaches on held-out attack variants.

## Project novelty

The project introduces a goal-preserving evaluation method for testing whether LLM-generated AWS detection rules recognise attacker objectives rather than only memorising exact API sequences.

## Scope

- AWS CloudTrail detection
- Sigma and pySigma rules
- Stratus Red Team attack simulation
- 8 to 10 selected AWS techniques
- Goal-preserving attack variants
- Held-out variant evaluation
- False-alarm measurement

## Repository structure

```text
├── attacks/
│   ├── original/
│   ├── validated/
│   └── variants/
├── config/
├── data/
│   ├── processed/
│   ├── raw/
│   └── schemas/
├── docs/
│   ├── experiment-log.md
│   ├── methodology.md
│   └── proposal.md
├── logs/
├── rules/
│   ├── generated/
│   ├── refined/
│   └── validated/
├── scripts/
├── .gitignore
├── README.MD
└── requirements.txt