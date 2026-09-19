# Introduction — MDD Connectivity Subtypes

**Series note:** This is **Paper 2 of 3** in the MDD subtyping series. **It builds directly on Paper 1** (`mdd-subtyping-replication-framework`), which provides the harmonized REST-meta-MDD Phase II dataset and the leave-one-site-out replication benchmark used here for subtype discovery and validation.

## Background

Prior MDD connectivity subtypes (e.g., Drysdale et al.) famously failed to replicate. Using the harmonized data and honest cross-site validation from Paper 1, we can test whether biotypes emerge at all — and whether semi-supervised methods (HYDRA) or normative modeling yield more robust subtypes than naive clustering.

## Research questions

1. Do reproducible resting-state connectivity subtypes of MDD exist across sites?
2. Does HYDRA (semi-supervised disease-effect clustering) outperform unsupervised clustering under leave-one-site-out validation?
3. Do normative-model deviation scores capture subtype structure missed by raw connectivity?

## Data

| Dataset | Size | Content | Access |
| --- | --- | --- | --- |
| Harmonized REST-meta-MDD Phase II | ~2,400 subjects | FC matrices + phenotypes (from Paper 1 pipeline) | Internal (Paper 1) + DUA |

## Methods

- HYDRA semi-supervised subtyping (patients vs. controls as reference).
- Normative modeling of connectivity with deviation-score subtyping.
- All evaluation under the Paper 1 leave-one-site-out benchmark.

## Expected contributions

- Either the first cross-site-replicable MDD connectivity subtypes, or a rigorous null result with power analysis.
- Open subtype assignments + models feeding Paper 3.

## Scope and boundary

- Discovery restricted to REST-meta-MDD; external validation only if public cohorts allow.
- No treatment-response modeling (that is Paper 3).
