# Selective Verification for Cross-Organisational Cyber Containment

An exploratory cybersecurity research pilot investigating whether selective verification of infrastructure reports can improve the reliability of cross-organisational network containment decisions.

## Research problem

When organisations share infrastructure reports, some facts about connectivity or mandatory service dependencies may be inaccurate. Isolating a network segment may prevent malicious reachability yet interrupt essential services. This pilot explores whether prioritising the most decision-relevant facts can reduce uncertainty without requiring complete verification.

The research is motivated by the collaborative cyber defence and pre-deployment evaluation objectives of the [Horizon Europe LATTICE initiative](https://cordis.europa.eu/project/id/101308832) (grant agreement 101308832). This is independent research, not an official LATTICE repository, platform integration or consortium deliverable.

## What this repository contains

- A synthetic 18-node, two-organisation topology generator and graph evaluator.
- A preliminary verification-budget experiment covering zero or one reporting error and zero to three checks.
- Random, dependency-first, entropy-based and finite-horizon planning benchmark policies.
- Archived synthetic trial-level datasets and summaries for the primary no-attestation setting and an attested sensitivity setting.
- A separate concrete breadth-first-search reference audit of zero- and one-check results.

## Preliminary result

The no-attestation pilot uses 16 seeded topologies, 256 outcome-balanced cases and all eight single-bit reporting-error perturbations for each case (2,048 single-error trials). The table reports unweighted definite decision coverage, i.e. the proportion of cases in which the isolation verdict can be conservatively determined under the assumed error bound.

| Strategy | Check budget | Definite decision coverage |
| --- | ---: | ---: |
| No verification | 0 | 55.8% |
| Uniform random | 1 | 64.5% |
| Dependency-first | 1 | 76.7% |
| Decision-relevant (entropy-based) | 1 | 87.1% |
| Exact finite-horizon planning benchmark | 1 | 86.9% |

The planning benchmark maximises expected resolution under a uniform candidate-world distribution; it is not an upper bound on realised coverage in the outcome-balanced pilot sample. No incorrect definite verdicts were observed in the audited one-error trials, conditional on the correct error bound and reliable verification responses.

These results are exploratory, not confirmatory or estimates of real-world performance. The pilot's unrestricted random policy averages uniformly across fixed-size fact subsets; future work will use an adaptive informative-random baseline, new topology generators, and topology-clustered uncertainty analysis.

## Reproduce the pilot

Python 3.12 was used for the current validation. Create a virtual environment from the repository root.

```bash
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS/Linux, or `.venv\Scripts\activate` on Windows Command Prompt, and install the dependencies:

```bash
python -m pip install -r requirements.txt
cd pilot
python check_one.py
```

The audit reads the archived primary CSV in the current directory and checks it against a separate concrete reference evaluator.

To regenerate the experiment datasets (these commands overwrite the corresponding CSVs in `pilot/`):

```bash
python budgetpilot.py
python budgetpilot.py --attested
```

The two scripts are intended for the exploratory study; `run_pilot.py` supplies the topology and evaluation functions imported by the budget experiment.

## Repository layout

```text
collaborative-cyber-containment/
├── README.md
├── requirements.txt
├── .gitignore
├── pilot/
│   ├── run_pilot.py
│   ├── budgetpilot.py
│   ├── check_one.py
│   ├── budgetpilot_noattest.csv
│   └── budgetpilot_attested.csv
└── docs/
    ├── README.txt
    ├── AUDIT_README.txt
    ├── noattest_summary.txt
    ├── attested_summary.txt
    ├── audit_results.txt
    ├── rerun.txt
    └── reproduction_check.txt
```

## Current limitations

The pilot uses synthetic static topologies, at most one inaccurate Boolean report, four accurate local facts, eight remote facts, fixed candidate connections, unit-cost reliable checks and a simplified dependency model. It does not evaluate live attacks, operational networks, adversarial deception, real-world error prevalence or privacy protocols. It is not production software.

## Research direction

Future work will evaluate selective verification across independently generated network scenarios, stronger comparison policies and sensitivity conditions. Planned deliverables include a reproducible simulation framework, reference evaluator, documented benchmark datasets, analysis scripts and comparative findings.

**Researcher:** Taha Shahid

**Status:** Early-stage research and development.
