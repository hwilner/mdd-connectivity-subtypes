# Open decisions

Two questions surfaced while the repository's own machinery was being built and checked. Neither is answered here, because neither is the sweep's to answer: the first needs the data-use-agreement scope and the owner's call, and the second is a change to a pre-registered decision. Each entry records what was observed, the evidence, and the options, so that the decision can be made against the numbers.

The pre-registration in [docs/METHODS.md](METHODS.md) is not amended by this file. A decision recorded here takes effect only when it is written into `docs/METHODS.md` and the change is labelled.

## D-001. Which multi-site release this paper consumes

**Status:** OPEN — owner decision.

**What was observed.** The README quoted the participant counts of one release while the introduction and the methods quoted the counts of another, and the two releases are not the same dataset.

The resource this paper has always been written against — the one the companion repository stages, the one whose site structure the leave-one-site-out design needs, and the one the R-fMRI Maps Project serves under a data use agreement — holds 1,300 MDD patients and 1,128 healthy controls, 2,428 participants across 25 cohorts.

The later release from the same consortium holds 1,660 MDD patients and 1,341 healthy controls across 23 cohorts, and adds bipolar and schizophrenia participants alongside them. It also changes the preprocessing pipeline.

**Why it matters.** The three counts are used in the introduction, the methods, and every power consideration downstream. A release swap changes the number of sites, the preprocessing, and therefore the harmonization, the site sizes, and the split-half stability of every candidate clustering. It is a scope decision, not a typo.

**Options.**

- **A. Stay with the current resource.** No change to the plan. The counts in the documents are corrected and the later release is recorded as a possible extension.
- **B. Extend the scope to the later release.** The staging layout in the companion repository, the harmonization, and the site structure all have to be revisited; the LOSO folds change with them.
- **C. Do both.** Treat the later release as a replication cohort for the subtypes found in the current one. This adds a second, independent out-of-site test, which is the strongest version of the design.

**What this sweep did.** It corrected the counts in the documents so that they describe the resource the paper actually consumes, and left the scope question open.

## D-002. The k-selection rule always selects one cluster

**Status:** OPEN — owner decision. `docs/METHODS.md` decision D2 is not amended.

**What was observed.** Decision D2 chooses the number of subtypes *k* by taking the one that maximises the split-half adjusted Rand index. The split-half agreement is computed by fitting the clustering on each half of the data and then projecting every subject onto both half-solutions.

At *k* = 1 that agreement is exactly 1.0 on every split, whatever the data: a one-cluster solution puts every subject in the same cluster, so it cannot disagree with itself, and the adjusted Rand index of two such labellings is 1.0 by definition. Since the rule takes the maximum, it returns *k* = 1 for every dataset.

This is visible in the committed staging report: the mean split-half agreement is 1.000 at *k* = 1, and 0.171 at *k* = 2. The selection is decided before the data are looked at, which is exactly the point of a pre-registered rule.

**Why it matters.** A rule that always returns one cluster is not a rule. As written, the paper's primary model-selection criterion is inert, and the headline claim of D5 — that every clustering result is reported alongside its dimensional shadow — would be the only thing left standing.

**Options.**

- **A. Exclude *k* = 1 from the candidate set.** The smallest claim the paper can make is "more than one subtype", so the candidate set becomes {2, 3, 4, 5}. Minimal change, keeps the rule otherwise intact.
- **B. Compare each *k* against the chance level.** Select the smallest *k* whose agreement exceeds what independence would give, rather than the largest agreement. This makes the criterion a test rather than a ranking, and it keeps *k* = 1 eligible, because the agreement at *k* = 1 has no chance level to exceed.
- **C. Use an agreement measure that is not degenerate at *k* = 1.** A split-half measure that compares the *number* of clusters recovered, or one that is computed on the co-association structure rather than on the labelling, does not have this property. It departs further from D2.
- **D. Leave the rule as written and report the whole curve.** Defensible only if the paper never claims to have selected a *k*.

**What this sweep did.** It implemented the rule exactly as pre-registered, reported the whole curve in the staging report, and recorded the degeneracy here rather than quietly changing the rule. The implementation notes the degeneracy in the module docstring so that it cannot be forgotten by the next reader.

## D-003. What `make benchmark` means across repositories

**Status:** OPEN — owner decision, low stakes.

**What was observed.** The companion repository (`mdd-subtyping-replication-framework`) has a `make benchmark` target that runs the leave-one-site-out benchmark on real data, and a separate `make benchmark-demo` that runs it on synthetic data. This repository now has a `make benchmark` that runs the synthetic staging path, because every real-data step here is blocked on the data use agreement and there is no real-data path to run.

**Why it matters.** Two related repositories use the same command for different things, and the methods of this paper tell a contributor that `make benchmark` must pass on synthetic data. A contributor who has read the companion repository will reasonably run the other command.

**Options.**

- **A. Rename this repository's target.** `make staging` or `make benchmark-synthetic` removes the collision, at the cost of a one-word change to a hygiene rule in `docs/METHODS.md`.
- **B. Keep the name and document the difference.** The Makefile header already says which repository's `make benchmark` is the real-data run.

**What this sweep did.** It kept the name, so that hygiene rule 5 of `docs/METHODS.md` holds verbatim, and documented the difference in the Makefile header and in the README.
