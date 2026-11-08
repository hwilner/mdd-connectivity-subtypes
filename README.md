# MDD Connectivity Subtypes (Paper 2)

This independent research repository plans and tracks the discovery and clinical characterization of connectivity subtypes of major depression using the Paper 1 framework. It ships the subtype-analysis utilities the planned pipelines are built on — the split-half stability machinery behind the k-selection rule and the control-only normative reference model behind the deviation-map route — with synthetic tests for both.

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
- [Open decisions for the owner](docs/DECISIONS.md)
- [Software verification record](docs/VERIFICATION.md)
