# Software verification record

This file records **what was executed** in this repository and **what it does not cover**. It is a statement about the repository, not about depression: every number below comes from synthetic data, and none of it may be quoted as a finding about major depressive disorder.

The date of the run, the environment and the exact commands are recorded so that the record can be reproduced rather than believed.

## What was executed

### The test suite

```bash
python -m pytest -q
```

**Outcome:** 55 tests passed. The run was on Python 3.11.2 with numpy 2.4.6, pytest 9.2.0 and scikit-learn 1.9.1.

The suite covers the two utilities the planned pipelines are built on:

| Module | What is checked |
|---|---|
| `mdd_subtypes.stability` | The adjusted Rand index against known values, against an independent pair-by-pair implementation of the Rand index form, and against the scikit-learn reference implementation; the k-means fit; the split-half agreement; the stability curve. |
| `mdd_subtypes.normative` | That the reference model recovers the covariate effects it was fitted with, that the control deviations are centred and scaled, that a planted shift moves the deviation, and that every documented input error is raised rather than absorbed. |
| `mdd_subtypes.synthetic` | That the staging report carries its synthetic provenance, that it recovers the planted shift, and that the committed report still reproduces. |

### The synthetic staging benchmark

```bash
make benchmark
make check-repro
```

**Outcome:** the report `reports/synthetic/staging_summary.json` was written and then reproduced exactly on a second run.

The dataset is a synthetic stand-in: 480 subjects (320 patients, 160 controls) over 8 sites and 30 connectivity features, 6 of which carry a planted patient shift of known direction and size.

The staging report records:

| Quantity | Value |
|---|---|
| Mean split-half agreement at *k* = 1, 2, 3, 4, 5 | 1.000, 0.171, 0.578, 0.462, 0.702 |
| Standard deviation of the agreement over 10 splits | 0.000, 0.261, 0.218, 0.105, 0.146 |
| *k* selected by the rule of decision D2 | 1 |
| Recovery diagnostic: largest difference between the observed and the expected deviation z-score | 0.113 |
| Subjects with a covariate outside the control range | 8 of 480 |

The recovery diagnostic is the part that matters for the machinery: the pipeline recovers a planted effect of known size to within 0.113 z-units, which is the estimation error of the residual spread rather than a bias.

The agreement at *k* = 1 is exactly 1.000 on every split, and the rule of decision D2 takes the maximum, so the rule selects *k* = 1 whatever the data. That is a defect in the pre-registered rule, not in the data, and it is recorded as open decision **D-002** in [docs/DECISIONS.md](DECISIONS.md). The pre-registration itself is not amended by this record.

### The documentation guard

```bash
python tools/check_docs.py
```

**Outcome:** all 7 checks pass on the current tree.

| Check | What it catches |
|---|---|
| README contents table names existing paths | A table that lists a path the tree does not have. |
| README validation command can run | A documented `python -m pytest -q` with no pytest configuration, no `tests/` directory, or no test file matching pytest's default patterns. |
| REST-meta-MDD counts are not quoted from another dataset | A sentence that attributes one release's participant counts to another. |
| Internal Markdown links resolve | A link target that does not exist. |
| Paths named in backticks exist | A path in the prose that the tree does not have. |
| Figure notes describe the asset as it is | A note that claims an asset could not be committed when it is present. |
| Mermaid figures and their drawings agree | A rendered figure whose labels have drifted from the Mermaid source. |

**The guard was run against the tree as it stood before this work** (commit `6b15922`), where **5 of the 7 checks failed**: the README listed `src/` and `tests/`, which did not exist; the repository had no pytest configuration and no test directory; the README attributed the wrong dataset's participant counts to REST-meta-MDD; and the figure note claimed that the committed PNG could not be committed. The guard is therefore known to be able to fail.

Each individual check was also confirmed to fail on a constructed violation: renaming a label in the SVG fails the figure-parity check, and editing the committed staging report makes `make check-repro` exit non-zero.

### A clean checkout

The repository was cloned fresh from `origin` into an empty directory, installed into a virtual environment that had never seen the working copy, and run there. The package resolved to the fresh clone, the test suite reported 55 passed, all 7 documentation checks passed, and the committed staging report reproduced.

### Continuous integration

The workflow `.github/workflows/ci.yml` runs on every push to `main` and on every pull request.

| Job | What it does |
|---|---|
| `pytest (py3.10, numpy 1.x)` | The test suite on Python 3.10 against NumPy 1.x. |
| `pytest (py3.11, numpy 1.x)` | The test suite on Python 3.11 against NumPy 1.x. |
| `pytest (py3.11, numpy 2.x)` | The test suite on Python 3.11 against NumPy 2.x. |
| `pytest (py3.12, numpy 2.x)` | The test suite on Python 3.12 against NumPy 2.x. |
| `documentation guard and staging reproducibility` | The 7 documentation checks, the staging reproducibility check, and a staging benchmark run into a scratch directory. |
| `install from a clean checkout` | Installs the package without the development extras and checks that the documented public API is importable. |

**Outcome of the run on the merge commit** (`98e4aa4`, run [42456915998](https://github.com/hwilner/mdd-connectivity-subtypes/actions/runs/42456915998)): all 6 jobs succeeded. The log of the pytest job reports 55 passed, and the log of the documentation job reports all 7 checks passed, the committed staging report reproduced, and the benchmark wrote its report to the scratch directory with a recovery diagnostic of 0.113.

## What this record does not cover

- **No real subject data.** No REST-meta-MDD derivative was read, staged, or analysed. The data use agreement is still pending. Nothing here is a result about major depressive disorder.
- **No HYDRA implementation.** Decision D1's first route is not implemented; issue #9 stays open. The staging path exercises the normative-deviation route only.
- **No harmonization.** ComBat is the companion repository's responsibility. The generator plants a site offset on every feature precisely so that the report shows what an unharmonized deviation map looks like, which is why the stability curve does not recover the planted two-subtype structure.
- **No leave-one-site-out evaluation.** The stability machinery splits a sample in half at random; it does not hold out sites. The LOSO framework is inherited from the companion repository and is not re-implemented here.
- **No clinical association analysis.** Decision D4 is not implemented.
- **The k-selection rule is unchanged and still degenerate.** See D-002.
- **The scope of the dataset is undecided.** See D-001.
- **The scikit-learn cross-check of the adjusted Rand index runs only where scikit-learn is installed.** It is declared as a development dependency, so it runs in continuous integration; it does not run for a user who installs the package without the `dev` extra.
- **The staging report is a software artefact.** It records that the machinery runs and recovers a planted effect. It does not measure stability in real data, and its `known_limitations` block says so inside the file itself.
