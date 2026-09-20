# MDD Connectivity Subtypes (Paper 2)

This independent research repository plans and tracks the discovery and clinical characterization of connectivity subtypes of major depression using the Paper 1 framework. It provides subtype-analysis utilities for transparent review and extension.

## Series position

This is **Paper 2** of the MDD subtyping series (3 papers). **It builds on Paper 1** (`mdd-subtyping-replication-framework`): the harmonized Phase II features, framework, and replication splits are its inputs.

## Research plan

| Planned work | Expected outcome |
|---|---|
| Apply Paper 1 framework to REST-meta-MDD Phase II (1,660 MDD / 1,341 HC) | Cross-site-reproducible MDD subtypes. |
| Clinical/cognitive correlates of subtypes | Subtype phenotype profiles. |
| Symptom-dimension mapping | Dimensional vs. categorical characterization. |
| Stability analyses across sites and preprocessing choices | Robustness report. |

**Current status:** planning stage; blocked on Paper 1 framework.

## What is included

| Path | Contents |
|---|---|
| `src/` | Subtype characterization and stability utilities. |
| `tests/` | Synthetic tests. |
| `docs/` | Research status, methods scope, and contribution guidance. |

## Use and validation

```bash
python -m pytest -q
```

## Keywords

depression, connectivity subtypes, precision psychiatry, REST-meta-MDD, reproducible research.

## Documentation

- [Introduction for new readers](docs/INTRODUCTION.md)
- [Extended introduction (no background assumed)](docs/EXTENDED_INTRODUCTION.md)
- [Methods: status, decisions, and hygiene rules](docs/METHODS.md)
