# Methods — MDD Connectivity Subtypes

This document is for **new contributors**. It records what is already built, what is planned, which decisions are still open (and how we'll decide them), and the hygiene rules every analysis must follow. It complements [docs/INTRODUCTION.md](INTRODUCTION.md) (the scientific pitch) and [docs/EXTENDED_INTRODUCTION.md](EXTENDED_INTRODUCTION.md) (the plain-language version).

## Done

- Repository scaffolding: `src/mdd_subtypes/` subtype-characterization and stability utilities, `tests/` synthetic tests, `scripts/` staging benchmark, `tools/` documentation guard, docs structure.
- The two utilities the planned pipelines are built on: the split-half stability machinery of decision D2 (`mdd_subtypes.stability`) and the control-only normative reference model of decision D3 (`mdd_subtypes.normative`), with synthetic tests for each.
- A synthetic staging path that runs the whole chain end to end (`make benchmark`) and a check that the committed staging report still reproduces (`make check-repro`). **No scientific result exists**: every number the repository produces comes from synthetic data, and the staging report says so in its own provenance block.
- [docs/INTRODUCTION.md](INTRODUCTION.md): verified research plan, questions, and reference list.
- Open issues defining the work plan: **#5** Import harmonized data and LOSO benchmark from the companion repository; **#4** HYDRA semi-supervised subtype discovery; **#1** Normative-model deviation subtyping; **#2** Cross-site subtype validation and release; **#3** Results writeup and handoff to later work.
- Inherited from the companion repository `mdd-subtyping-replication-framework`: the ComBat harmonization pipeline, the leave-one-site-out (LOSO) replication framework with three replication metrics, the registry of eight published MDD findings, and staging scripts (`make benchmark`) whose synthetic demo is green. Nothing here re-implements harmonization or LOSO; we consume the companion repository's outputs.

**Hard dependency:** real-data work is blocked on the REST-meta-MDD Phase II DUA (via the R-fMRI Maps Project). Until then, all pipelines must run end-to-end on synthetic data via the companion repository's staging scripts (`make benchmark`), and any PR that breaks the synthetic path is blocked regardless of how promising the method looks.

## Intended

| Planned work | Tracking issue | Dependency |
|---|---|---|
| Import harmonized features + LOSO splits | #5 | `mdd-subtyping-replication-framework`; DUA for real data |
| HYDRA semi-supervised subtype discovery | #4 | #5 |
| Normative-model deviation subtyping | #1 | #5 |
| Cross-site validation + public release of assignments/models | #2 | #4, #1 |
| Results writeup + handoff of subtype models to later work | #3 | #2 |

## Planned decisions and rationale

### D1. Subtyping method: HYDRA vs. normative-deviation clustering — **both, then compare**

We will not pick a winner in advance. HYDRA (Varol et al., 2017) defines subtypes by the *direction* of patient–control separation, which suppresses confound-driven clusters; normative modeling (Marquand et al., 2016, 2019) defines subtypes by *patterns of departure* from a control-based reference, which can find structure invisible to raw-similarity methods. They answer subtly different questions, so the plan is to run both plus unsupervised baselines (k-means, hierarchical clustering, i.e., the Drysdale-style pipeline with the safeguards demanded by Dinga et al., 2019) and compare them **under identical LOSO conditions** using the companion repository's replication metrics. The comparison itself — which method, if any, yields cross-site-replicable subtypes — is a planned contribution, not a foregone conclusion.

### D2. Choosing the number of subtypes k — split-half stability vs. silhouette

Two candidate rules:

- **Option A: split-half stability (preferred default).** Cluster two independent halves of the training data; choose the k that maximizes the adjusted Rand index between the two solutions. Rationale: directly operationalizes "the subtypes are really there," aligns with the Drysdale/Dinga debate, and works identically for HYDRA, normative-deviation clustering, and baselines.
- **Option B: silhouette score.** Choose k maximizing average within-cluster cohesion vs. between-cluster separation. Rationale: standard, cheap, and deterministic.

**Decision rule:** use split-half stability as the primary criterion (it is the one a skeptic of subtype existence would accept); report silhouette as a secondary diagnostic. If the two disagree materially, that disagreement is itself reported — a k that is stable but poorly separated, or vice versa, weakens the subtype claim and we say so.

### D3. Normative reference model

Fit control-only models per connectivity edge conditional on age and sex, per Marquand et al. (2016). Site is handled by the companion repository's ComBat harmonization *before* modeling; residual site effects are checked in QC rather than modeled twice. Open sub-decision (parametric Gaussian vs. more flexible reference models) is governed by the parametric/non-parametric guide below.

### D4. Clinical characterization

Subtype differences in symptom severity, episode status (first-episode vs. recurrent, per the Phase I DMN finding of Yan et al., 2019), and symptom dimensions are tested **only out-of-site**, using mixed-effects models with site as a random effect where the held-out-site design permits. Medication status is a mandatory covariate: the Phase I result explicitly linked DMN effects to medication usage, so a subtype that merely separates medicated from unmedicated patients is a confound finding, not a biotype finding, and we will say so if that is what we get.

### D5. Dimensional vs. categorical reporting

Per the scope boundary in INTRODUCTION.md, we do not assume *a priori* that discrete biotypes exist (Dinga et al., 2019; Marquand et al., 2019). Every clustering result is therefore reported alongside its dimensional shadow: the continuous deviation scores and assignment-confidence distributions. If cluster structure is weak but continuous deviation structure replicates across sites, that — not a forced k-cluster story — is the paper's headline. This is a pre-committed reporting rule, not an escape hatch we decide on after seeing results.

### D6. How the methods will be compared head-to-head

HYDRA, normative-deviation clustering, and the unsupervised baselines are evaluated on an identical footing: the same LOSO folds, the same k-selection rule (D2), the same companion replication metrics, and the same out-of-site clinical-association battery (D4). A method "wins" only if it (a) produces stable solutions out-of-site **and** (b) yields clinical associations that replicate on held-out sites. Stability without clinical validity, or vice versa, is reported as a partial result, because either alone is exactly the profile of the failed biotype claims this work is designed to avoid.

## Parametric vs. non-parametric decision guide

We default to the option that makes fewer assumptions **unless** a diagnostic justifies the stronger one, because the entire project exists to avoid brittle, assumption-dependent findings.

```mermaid
flowchart TD
    Q1{Does the test's validity<br/>depend on a distributional<br/>assumption?} -->|No / unclear| NP[Use non-parametric default]
    Q1 -->|Yes| Q2{Diagnostic check passes?<br/>e.g. residuals approx. normal,<br/>no extreme outliers}
    Q2 -->|Fails or can't check| NP
    Q2 -->|Passes cleanly| Q3{Does the parametric version<br/>buy real power at our n?}
    Q3 -->|Marginal| NP
    Q3 -->|Substantial| P[Parametric allowed,<br/>report both]
```

Concrete rules:

- **LOSO replication metrics (inherited from the companion repository): default to permutation/sign-based inference.** Null distributions are generated by shuffling, not by assuming normality, because held-out sites are few and their metric values need not be normally distributed. Parametric p-values, if ever shown, must be accompanied by the permutation version.
- **Effect-map correlations (e.g., comparing subtype effect maps across sites): Spearman by default, Pearson reported alongside.** Justification: rank-based (Spearman) correlation is robust to a handful of extreme connectivity values — and connectivity matrices routinely contain outlier edges from residual motion or harmonization edge cases. Pearson is shown because it is the literature's common currency and because large Spearman–Pearson disagreement is itself a QC red flag.
- **Normative reference models:** start with the standard control-only regression per edge (Marquand et al., 2016). If z-map histograms on held-out *controls* are markedly non-standard-normal, treat that as a model-misfit flag and move to more flexible (less parametric) reference models — the reference must be validated on controls before any patient z-score is trusted.
- **Clinical association tests:** mixed-effects models for continuous outcomes; if residual diagnostics fail, fall back to rank-based or permutation tests within the LOSO folds.

The meta-rule: **when parametric and non-parametric answers disagree, the non-parametric one governs the headline claim**, and the discrepancy is reported.

## Hygiene rules (non-negotiable)

1. **Site-aware splitting only.** All discovery, model selection (including choosing k), and tuning happen inside the companion LOSO loop: train on N−1 sites, evaluate on the held-out site. Random k-fold cross-validation across subjects from mixed sites is forbidden for any headline number, because near-duplicate site signals inflate performance (the pseudoreplication-by-site problem; cf. Varoquaux, 2018).
2. **Pseudoreplication.** Multiple scans or repeated measures from the same participant must never straddle a train/test boundary. Splits are defined on participants, and participants nest within sites.
3. **No leakage through harmonization or the normative reference.** ComBat parameters and normative reference models are estimated **on training data only** and then applied to the held-out site; controls from the held-out site are never used to fit the reference they will be judged against. (This is the same leakage rule the companion repository enforces for harmonization; we extend it to normative models.)
4. **Pre-registration plan.** Before the DUA-dependent real-data run, we will pre-register: the two subtyping pipelines, the k-selection rule (D2), the LOSO evaluation, the primary stability metric, and the clinical-association tests with their multiple-comparison correction. Deviations after pre-registration must be labeled exploratory.
5. **Seeds and reproducibility.** Every stochastic step (HYDRA initialization, k-means restarts, split-half partitions, permutations) takes an explicit seed recorded in the run config. Default master seed: `20250201`; split-half and permutation repetitions derive seeds deterministically from it. `python -m pytest -q` and `make benchmark` must pass on synthetic data before any PR touching `src/` is merged.
6. **Negative results are publishable.** Following Dinga et al. (2019), a null LOSO result is reported with the achieved sensitivity, not explained away.

## References

All references are reused from the verified list in [INTRODUCTION.md](INTRODUCTION.md): Yan et al. 2019 (doi:10.1073/pnas.1900390116); Kaiser et al. 2015 (doi:10.1001/jamapsychiatry.2015.0071); Drysdale et al. 2017 (doi:10.1038/nm.4246); Dinga et al. 2019 (doi:10.1016/j.nicl.2019.101796); Varoquaux 2018 (doi:10.1016/j.neuroimage.2017.06.061); Fortin et al. 2018 (doi:10.1016/j.neuroimage.2017.11.024); Marquand et al. 2016 (doi:10.1016/j.biopsych.2015.12.023); Chen et al. 2022 (doi:10.1093/psyrad/kkac005); Varol et al. 2017 (doi:10.1016/j.neuroimage.2016.02.041); Marquand et al. 2019 (doi:10.1038/s41380-019-0441-1).
