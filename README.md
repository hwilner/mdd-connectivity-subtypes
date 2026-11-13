# MDD Connectivity Subtypes (Paper 2)

This independent research repository plans and tracks the discovery and clinical characterization of connectivity subtypes of major depression using the Paper 1 framework. It ships the subtype-analysis utilities the planned pipelines are built on — the split-half stability machinery behind the k-selection rule and the control-only normative reference model behind the deviation-map route — with synthetic tests for both.

## Introduction

Major depressive disorder is defined by a polythetic symptom criterion: two patients can share the diagnosis while sharing almost no symptoms. The "biotyping" program bets that this clinical heterogeneity reflects biological heterogeneity that resting-state connectivity can carve into subtypes — but the field's flagship result, the four Drysdale et al. (2017) connectivity subtypes, did not survive the Dinga et al. (2019) replication. This paper therefore asks the prior question: do cross-site-replicable MDD connectivity subtypes exist at all, and which method — HYDRA semi-supervised subtyping, normative-deviation clustering, or the classical baselines — yields them under leave-one-site-out validation. The full scientific pitch, the prior-work gap, the four research questions, and the verified reference list are in [docs/INTRODUCTION.md](docs/INTRODUCTION.md).

![Concept figure: harmonized connectivity matrices feed three parallel subtyping routes, and only subtypes surviving site holdout are kept](docs/figures/01-concept-schematic.png)

*Figure 1: Harmonized connectivity matrices (Paper 1's output) feed three parallel subtyping routes, and only subtypes surviving site holdout are kept. Editable source: [docs/figures/concept_figure.md](docs/figures/concept_figure.md).*

## Extended introduction

[docs/EXTENDED_INTRODUCTION.md](docs/EXTENDED_INTRODUCTION.md) tells the same story assuming no background in neuroscience, medicine, or statistics: every technical idea (clustering, HYDRA, normative "growth charts for the brain", split-half stability, leave-one-site-out validation) is introduced with a tiny worked example you can verify with pencil and paper before the name or formula appears.

## Materials and methods

The pre-registered design is in [docs/METHODS.md](docs/METHODS.md); the open owner decisions are in [docs/DECISIONS.md](docs/DECISIONS.md). In brief:

- **D1 — run both routes, then compare.** HYDRA defines subtypes by the direction of patient–control separation; normative modeling defines them by patterns of departure from a control-based reference. Both, plus unsupervised baselines, are compared head-to-head under identical LOSO conditions.
- **D2 — k by split-half stability.** The primary k-selection rule maximizes the split-half adjusted Rand index; silhouette is the secondary diagnostic, and a material disagreement is itself reported. The rule's degeneracy at k = 1 is open decision D-002.
- **D3 — control-only normative reference.** One model per connectivity edge, conditional on age and sex, fitted on controls only; site is handled by Paper 1's ComBat harmonization before modeling.
- **D4 — clinical characterization out-of-site only**, with medication status as a mandatory covariate.
- **D5 — dimensional shadow always reported.** Every clustering result is accompanied by the continuous deviation scores; weak cluster structure with replicating continuous deviation structure is the headline, not a forced k-cluster story.
- **D6 — identical footing.** Same LOSO folds, same k-selection rule, same replication metrics, same clinical battery; a method wins only if it is both stable and clinically valid out-of-site.

The hygiene rules are non-negotiable: site-aware splitting only, participants never straddle train/test, no leakage through harmonization or the normative reference, pre-registration before the real-data run, explicit seeds (master seed `20250201`), and negative results are publishable.

### Research plan as issues

The planned work is tracked as atomic GitHub issues with dependency notes (umbrellas decomposed into [XS]/[S] children; #19–#21 were the completed engineering sweep):

| Issue | Task | Depends on |
|---|---|---|
| #5 | Import Paper 1 harmonized data and LOSO benchmark | Paper 1 outputs (external; DUA for real data) |
| #4 | HYDRA semi-supervised subtype discovery (umbrella) | #5 |
| #9 | HYDRA implementation with synthetic validation | #5 |
| #13 | HYDRA subtype runs for k = 2..5 with stability metrics | #9 |
| #17 | HYDRA k selection via split-half reproducibility | #13 |
| #1 | Normative-model deviation subtyping (umbrella) | #5 |
| #8 | Fit normative connectivity models on controls | #5 |
| #12 | Patient deviation (z) matrix from normative models | #8 |
| #16 | Deviation-based clustering and overlap vs HYDRA | #12; HYDRA comparison also #4 |
| #2 | Cross-site subtype validation and release (umbrella) | #4, #1 |
| #7 | LOSO subtype reproducibility evaluation | #4, #1 |
| #10 | Final subtype assignment release (CSV + model) | #7 |
| #15 | Null-result contingency power analysis | #7 |
| #3 | Results writeup and later work handoff (umbrella) | #2 |
| #6 | Figure and table scripts | #2 |
| #11 | Reproducibility re-run and code release | #6 |
| #14 | Manuscript draft | #6 |
| #18 | Later work handoff README | #6 |
| #19–#21 | Engineering sweep: scaffolding, documentation guard, CI | — (closed 2026-11-08) |

## Results

The repository is at the planning stage: **no scientific result exists yet**, and every number the repository produces comes from synthetic data. The committed staging report (`reports/synthetic/staging_summary.json`) verifies that the machinery runs and recovers a planted effect of known size; the captioned paper-style tables — completed staging tables, pre-registered result shells linked to their authorizing issues, and the validation record — are in [docs/RESULTS.md](docs/RESULTS.md).

*Table 1: Synthetic staging summary (software verification, not a scientific result). The pipeline recovers the planted shift to within 0.113 z-units; the k-selection rule selects k = 1 as pre-registered, a degeneracy recorded as open decision D-002.*

| Quantity | Value |
|---|---|
| Staging dataset | 480 subjects (320 patients, 160 controls), 8 sites, 30 features, 6 with a planted shift |
| Split-half ARI at k = 1..5 (mean over 10 splits) | 1.000, 0.171, 0.578, 0.462, 0.702 |
| k selected by rule D2 | 1 (degenerate — see D-002) |
| Recovery diagnostic: max abs. error vs expected z | 0.113 |
| Reproducibility | `make check-repro` reproduces the committed report exactly |

## Series position

This is **Paper 2** of the MDD subtyping series (3 papers). **It builds on Paper 1** (`mdd-subtyping-replication-framework`): the harmonized Phase II features, framework, and replication splits are its inputs.

## Research plan

| Planned work | Expected outcome |
|---|---|
| Apply Paper 1 framework to REST-meta-MDD Phase II (1,300 MDD / 1,128 HC; 2,428 participants across 25 cohorts) | Cross-site-reproducible MDD subtypes. |
| Clinical/cognitive correlates of subtypes | Subtype phenotype profiles. |
| Symptom-dimension mapping | Dimensional vs. categorical characterization. |
| Stability analyses across sites and preprocessing choices | Robustness report. |

**Current status:** planning stage. The utilities and their synthetic tests are in place; every real-data step is blocked on the REST-meta-MDD Phase II data use agreement.

**Data.** REST-meta-MDD Phase II is the harmonized multi-site resting-state resource this paper consumes: 1,300 MDD patients and 1,128 healthy controls, 2,428 participants across 25 cohorts (<http://rfmri.org/REST-meta-MDD>). Access is governed by a data use agreement through the R-fMRI Maps Project. Whether to extend the scope to the later release from the same consortium is recorded as an open decision in [docs/DECISIONS.md](docs/DECISIONS.md).

## What is included

| Path | Contents |
|---|---|
| `src/mdd_subtypes/` | Subtype characterization and stability utilities. |
| `tests/` | Synthetic tests for the utilities and the staging report. |
| `scripts/` | The synthetic staging benchmark, end to end. |
| `reports/synthetic/` | The committed staging report. |
| `tools/` | The guard that checks the documentation against the tree. |
| `docs/` | Research status, methods scope, decisions, and contribution guidance. |

## Use and validation

```bash
python -m pytest -q
make benchmark
make check-repro
python tools/check_docs.py
```

## Keywords

depression, connectivity subtypes, precision psychiatry, REST-meta-MDD, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods: status, decisions, and hygiene rules](docs/METHODS.md)
- [Results: staging tables and pre-registered result shells](docs/RESULTS.md)
- [Open decisions for the owner](docs/DECISIONS.md)
- [Software verification record](docs/VERIFICATION.md)
