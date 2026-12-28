# Selective Verification for Cross-Organisational Cyber Containment

## Overview

This research project investigates how organisations can make reliable cybersecurity containment decisions when shared network infrastructure information may be inaccurate.

The research explores selective verification strategies to determine whether isolating a compromised network segment can contain a cyber threat while preserving essential service availability.

The project is motivated by the collaborative cyber defence objectives of the [Horizon Europe LATTICE initiative](https://cordis.europa.eu/project/id/101308832) and is being developed as an independent research project.

## Research Problem

Traditional cybersecurity containment decisions often assume that available infrastructure information is accurate. However, in interconnected organisations, inaccurate connectivity reports and service-dependency information can lead to ineffective containment or unintended service disruptions.

This project investigates whether prioritising decision-relevant infrastructure checks can improve containment decision reliability under limited verification resources.

## Research Objectives

- Evaluate the impact of inaccurate infrastructure reporting on containment decisions.
- Compare random, structure-based and decision-relevant verification strategies.
- Measure decision reliability, verification efficiency and unresolved cases.
- Develop reproducible simulation environments and benchmark datasets for cybersecurity research.

## Preliminary Findings

Exploratory feasibility experiments involving 2,048 single-fact perturbation trials produced the following preliminary decision coverage results:

| Verification Strategy | Definite Decision Coverage |
|---|---:|
| No verification | 55.8% |
| Random verification | 64.5% |
| Dependency-first verification | 76.7% |
| Decision-relevant verification | 87.1% |

These preliminary findings are exploratory and require further independent validation.

## Technologies

- Python
- NumPy
- Network graph modelling
- Statistical analysis
- Discrete simulation
- Automated testing

## Planned Deliverables

- Reproducible cybersecurity simulation framework.
- Independent containment decision evaluator.
- Comparative verification algorithms.
- Synthetic network benchmark datasets.
- Experimental analysis scripts.
- Technical documentation and reproducibility guidelines.

## Project Status

**Early-stage research and development**

Current efforts focus on formalising the experimental methodology, validating preliminary findings and developing a reproducible research framework.

## Research Impact

The project aims to support researchers and developers working in collaborative cybersecurity, distributed incident response, infrastructure resilience and critical service protection.

By making research tools and experimental findings openly accessible, the project seeks to contribute to transparent, reproducible cybersecurity research.

## Researcher

**Taha Shahid**

Research interests: Cybersecurity, collaborative cyber defence, infrastructure verification and distributed systems.

## Acknowledgements

This independent research is inspired by the objectives of the Horizon Europe LATTICE project (Grant Agreement No. 101308832). It is not an official LATTICE software repository or consortium deliverable.
