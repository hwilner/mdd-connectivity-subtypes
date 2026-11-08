# Extended Introduction — MDD Connectivity Subtypes (Paper 2)

> **Series note:** This is **Paper 2 of 3** in the MDD subtyping series. It **builds on Paper 1** (`mdd-subtyping-replication-framework`), which delivers the ComBat harmonization pipeline, the leave-one-site-out (LOSO) replication framework with three replication metrics, a registry of eight published MDD findings, and staging scripts (`make benchmark`). Paper 2's subtype assignments and models are designed to become inputs to Paper 3 (`mdd-ssri-response-prediction`).

This document assumes **no background in neuroscience, medicine, or statistics**. Every technical idea is introduced with a tiny made-up example you can verify with pencil and paper, then the intuition, then — only at the end — the name or formula, used purely as shorthand for the procedure you already did. For a technical summary, see [docs/INTRODUCTION.md](INTRODUCTION.md).

**Concept figure.** Harmonized connectivity matrices (Paper 1's output) flow into three subtyping routes — HYDRA, normative-deviation clustering, and classical baselines — and every claimed subtype must survive leave-one-site-out validation before feeding Paper 3 (standalone version: [figures/concept_figure.md](figures/concept_figure.md)):

```mermaid
flowchart LR
    A["Harmonized connectivity matrices<br/>(Paper 1 output)"] --> H["HYDRA<br/>semi-supervised subtypes"]
    A --> N["Normative modeling<br/>deviation-map subtypes"]
    A --> B["Baselines<br/>k-means / hierarchical"]
    H & N & B --> V{"Leave-one-site-out<br/>validation"}
    V --> R["Cross-site-replicable subtypes?<br/>+ inputs for Paper 3"]
```

## 1. One diagnosis, many conditions?

Imagine two patients. Both walk into a clinic and both receive the same diagnosis: **major depressive disorder (MDD)**.

Patient A can't sleep, feels numb, and her brain scans show unusually quiet connections in a network that usually lights up when the mind is at rest. Patient B sleeps too much, feels crushing anxiety, and his scans show unusually *overactive* connections in the same network. Same label. Arguably opposite biology.

This isn't a hypothetical quirk. The diagnosis of depression is **polythetic**, which is a fancy way of saying: there is a checklist of symptoms, and you qualify if you have enough of them — no matter *which* ones. Two people can both qualify while sharing almost no symptoms at all. If the symptoms can differ that much, it is reasonable to suspect the underlying brain biology differs too, and that "depression" is really an umbrella over several distinct conditions that we currently lump together.

Why does this matter? Because nearly everything researchers and doctors do depends on the grouping. When a study compares "depressed patients" with "healthy controls," it averages patients A and B together — and opposite patterns can literally cancel out, making real effects look like nothing. When a doctor prescribes a treatment, the one-size-fits-all label means the only strategy is trial and error. If we could carve depression into **biologically coherent subtypes**, comparisons would be sharper and, eventually, treatment could be matched to biology instead of to chance.

That is the goal of this paper: find out whether **resting-state connectivity subtypes** of depression exist that reproduce on data the analysis has never seen.

## 2. What is "resting-state connectivity," anyway?

An MRI scanner can measure blood-flow changes in the brain over time (the BOLD signal — active brain regions demand more oxygen, and oxygenated blood responds differently to the magnet). When a person simply lies in the scanner and lets their mind wander — this is called the **resting state** — different brain regions show slow, coordinated fluctuations. If two regions tend to rise and fall together, we say they have high **functional connectivity**. Collect every pairwise connection and you get a **connectivity matrix**: a giant table of correlation-like numbers that acts as a fingerprint of that person's brain organization at rest.

Meta-analyses have established that depression involves disrupted connectivity in large-scale networks — the default mode network (active during mind-wandering and self-focused thought), frontoparietal control networks, and limbic and attention networks [2]. The REST-meta-MDD consortium, pooling scans from many hospitals, found in 1,300 patients and 1,128 controls that connectivity *within* the default mode network is reduced specifically in **recurrent** depression [1]. So the group-level signal is real. What we don't know is whether patients **cluster** into distinct connectivity types or vary continuously — like the difference between discrete music genres and a smooth spectrum of taste.

## 3. Clustering, by hand, on six patients

**Clustering** means automatically discovering groups in data. Nobody tells the algorithm what the groups are; they emerge from the structure. Here is the entire idea on six imaginary patients, each described by just two connectivity numbers — connection 1 ("DMN–DMN") and connection 2 ("DMN–frontoparietal"):

| Patient | Conn 1 | Conn 2 |
|---|---|---|
| U | 0.10 | 0.12 |
| V | 0.14 | 0.08 |
| W | 0.09 | 0.15 |
| X | 0.55 | 0.60 |
| Y | 0.62 | 0.52 |
| Z | 0.58 | 0.58 |

Plot these in your head (or on paper): U, V, W huddle in the bottom-left corner; X, Y, Z huddle top-right. The simplest clustering algorithm, **k-means**, formalizes the huddling:

1. Guess two group centers.
2. Assign each patient to the nearest center (U, V, W to one; X, Y, Z to the other).
3. Move each center to the average of its patients (≈ (0.11, 0.12) and ≈ (0.58, 0.57)).
4. Repeat 2–3 until nothing changes.

Done — two "subtypes." **Hierarchical clustering** is the same idea from the other direction: fuse the closest pair of points, then the next closest pair or group, building a family tree of patients.

**Intuition.** Brain subtyping works exactly like this, with thousands of connections instead of two. The danger is equally visible in our table: if I had *defined* the columns to be "site A scanner reading" and "site B scanner reading," the algorithm would happily discover "subtypes of scanner." Which brings us to the two smarter methods.

## 4. HYDRA's trick: define patients by how they differ from healthy people

Add six healthy controls to the picture: all of them sit near the middle, around (0.35, 0.35). Now look again at the patients: U, V, W are *below-left* of the healthy crowd; X, Y, Z are *above-right*. Naive clustering saw two piles; the anchored view sees **two directions of departure from healthy**.

**HYDRA (Heterogeneity through Discriminative Analysis)** [9] does this at scale. It is called **semi-supervised** because it uses the healthy controls as an anchor rather than ignoring them. Concretely, it learns several straight dividing lines (in high dimensions, flat "hyperplanes") that each separate some patients from the healthy reference group; the lines join into a many-faced shape, and **each face is a candidate subtype**: "patients who are abnormal in *this* direction."

**Intuition.** Rather than sorting a pile of apples by how they look in general, you define groups by "too sour vs. too soft vs. too small" — categories defined relative to a reference standard. Confounds that push patients and controls the same way (age, scanner quirks) tend to cancel, so the discovered subtypes are more likely to reflect disease.

**Notation, as shorthand.** A hyperplane is just the line you drew between clouds of points: a weighted sum of the connections, $`w_1 \cdot \mathrm{conn}_1 + w_2 \cdot \mathrm{conn}_2 + \cdots = b`$, with patients of one direction falling on one side. HYDRA estimates several such $`w`$'s at once — one per subtype face.

## 5. Normative modeling: growth charts for the brain, on six controls

The second method takes a completely different angle. Pediatricians use **growth charts**: curves showing the expected height of a child at each age, with bands for normal variation. A child isn't compared to "other short children"; they're compared to *where they should be* on the curve.

**Normative modeling** [7][10] applies this to the brain. Tiny example: six controls aged 20–60 show that connection 1 averages 0.35 with a typical scatter (standard deviation) of 0.05. Patient U has connection 1 = 0.10. His **deviation score** is: how many typical scatters below expectation? (0.10 − 0.35) / 0.05 = **−5**. Zero means "perfectly typical"; −5 means "dramatically low for his age." Do this for every connection and every patient, and each patient gets a **deviation map** — a pattern of where they are unusually high or low.

Now subtyping becomes: *do patients share patterns of departure from normal?* Two patients might have different raw fingerprints but the same deviation pattern — both too low in the same network — and normative modeling catches what raw similarity misses. Clustering then runs on deviation maps (using the same by-hand k-means procedure as Section 3).

**Notation.** The deviation is a z-score: $`z = (\text{observed} - \text{expected}) / \text{typical spread}`$. Nothing beyond the arithmetic you just did.

```mermaid
flowchart TB
    subgraph "Two routes to subtypes"
        A[Harmonized connectivity matrices<br/>Paper 1 output] --> H[HYDRA<br/>group patients by HOW they<br/>differ FROM healthy controls]
        A --> N[Normative modeling<br/>fit expected curves on controls,<br/>compute per-patient deviation maps,<br/>cluster the deviation patterns]
        A --> B[Baselines: k-means / hierarchical<br/>on raw connectivity]
        H & N & B --> V{Leave-one-site-out validation}
    end
```

## 6. Are the groups real? Stability on a tiny example

A clustering algorithm will *always* return groups — even from pure noise. So we ask: if we split the data in half and cluster each half separately, do the halves agree? Take our six patients: cluster {U, V, X} and {W, Y, Z} independently. If both halves still split into "low pair-like points" and "high pair-like points," and patients keep the same neighbors, the grouping is **stable**. If the halves disagree wildly, the subtypes were a mirage.

The **adjusted Rand index** is just the bookkeeping for this: count, over all pairs of patients, how often the two clusterings agree on "same group or different groups," then correct for the agreement you'd get by chance [9]. 1 means identical groupings; 0 means no better than chance. We pick the number of subtypes *k* by choosing the value with the best split-half stability — not the one that gives the prettiest story.

## 7. The Drysdale lesson: why "it worked on my data" isn't enough

In 2017, Drysdale and colleagues published a landmark result in *Nature Medicine*: four connectivity-defined depression subtypes that even appeared to differ in their response to brain-stimulation treatment [3]. It was front-page news for precision psychiatry.

Two years later, Dinga and colleagues attempted a careful methodological replication in an independent sample — and the result collapsed. Neither the brain–symptom correlations nor the cluster structure survived rigorous statistical testing [4]. This was not an accusation of bad faith; it's a demonstration of a general phenomenon. At typical neuroimaging sample sizes, the error bars on cross-validated results are so wide that impressive-looking accuracy can be a mirage of noise plus analytic flexibility [5].

The field's takeaway: **subtype claims must survive adversarial, out-of-sample testing — ideally on entirely different hospital sites.** A scanner in Beijing and a scanner in Chengdu produce systematically different numbers. If a subtype structure is real biology, it should show up in both. If it only shows up where it was discovered, it's likely an artifact of that site.

This is exactly what Paper 1 built: **leave-one-site-out (LOSO)** validation — hide one hospital completely, learn all subtypes on the remaining N−1, then ask whether held-out patients at the hidden hospital slot into the same subtypes with the same clinical associations. Repeat, hiding each site in turn. Combined with **ComBat harmonization** [6] — which removes each site's systematic scanner offset while preserving biology (worked example in Paper 1's extended introduction) — LOSO is the honesty test this whole series is built around.

```mermaid
flowchart LR
    subgraph "LOSO loop (inherited from Paper 1)"
        T[Train subtype model<br/>on N-1 sites] --> E[Apply to held-out site]
        E --> M[Measure stability &<br/>clinical association there]
        M --> R{Repeat for every site}
        R --> T
    end
    M --> REP[Replication metrics:<br/>does the subtype structure<br/>survive unseen sites?]
```

## 8. The data and the honest dependency

REST-meta-MDD Phase II (~2,400 subjects, ~25 sites [1][8]) is the harmonized multi-site resting-state depression resource this paper uses, and the one whose many separate hospitals make the out-of-site test of Section 7 possible. A larger release from the same consortium now exists; the scope question it raises is recorded in [docs/DECISIONS.md](DECISIONS.md). Access is governed by a **Data Use Agreement (DUA)** through the R-fMRI Maps Project. Until that is in place, everything here runs on synthetic data via the Paper 1 staging pipeline (`make benchmark`), which verifies the machinery end-to-end but cannot answer the scientific question. We say this plainly because pretending otherwise is how the field got into the Drysdale situation.

## 9. Where this paper sits in the series

```mermaid
flowchart LR
    P1["Paper 1<br/>mdd-subtyping-replication-framework<br/>ComBat harmonization + LOSO benchmark<br/>+ registry of 8 published findings"]
    P2["Paper 2 (this repo)<br/>mdd-connectivity-subtypes<br/>HYDRA + normative-deviation subtypes,<br/>validated leave-one-site-out"]
    P3["Paper 3<br/>mdd-ssri-response-prediction<br/>Do subtypes predict SSRI response?"]
    P1 --> P2 --> P3
```

## References

1. Yan C-G, Chen X, Li L, et al. Reduced default mode network functional connectivity in patients with recurrent major depressive disorder. *Proceedings of the National Academy of Sciences* 2019;116(18):9078–9083. doi:10.1073/pnas.1900390116
2. Kaiser RH, Andrews-Hanna JR, Wager TD, Pizzagalli DA. Large-scale network dysfunction in major depressive disorder: a meta-analysis of resting-state functional connectivity. *JAMA Psychiatry* 2015;72(6):603–611. doi:10.1001/jamapsychiatry.2015.0071
3. Drysdale AT, Grosenick L, Downar J, et al. Resting-state connectivity biomarkers define neurophysiological subtypes of depression. *Nature Medicine* 2017;23(1):28–38. doi:10.1038/nm.4246 (PMID: 27918562)
4. Dinga R, Schmaal L, Penninx BWH, et al. Evaluating the evidence for biotypes of depression: methodological replication and extension of Drysdale et al. (2017). *NeuroImage: Clinical* 2019;22:101796. doi:10.1016/j.nicl.2019.101796
5. Varoquaux G. Cross-validation failure: small sample sizes lead to large error bars. *NeuroImage* 2018;180:68–77. doi:10.1016/j.neuroimage.2017.06.061
6. Fortin J-P, Cullen N, Sheline YI, et al. Harmonization of cortical thickness measurements across scanners and sites. *NeuroImage* 2018;167:104–120. doi:10.1016/j.neuroimage.2017.11.024
7. Marquand AF, Rezek I, Buitelaar J, Beckmann CF. Understanding heterogeneity in clinical cohorts using normative models: beyond case–control studies. *Biological Psychiatry* 2016;80(7):552–561. doi:10.1016/j.biopsych.2015.12.023
8. Chen X, Lu B, Li H-X, et al. The DIRECT consortium and the REST-meta-MDD project: towards neuroimaging biomarkers of major depressive disorder. *Psychoradiology* 2022;2(1):32–42. doi:10.1093/psyrad/kkac005
9. Varol E, Sotiras A, Davatzikos C. HYDRA: revealing heterogeneity of imaging and genetic patterns through a multiple max-margin discriminative analysis framework. *NeuroImage* 2017;145:346–364. doi:10.1016/j.neuroimage.2016.02.041
10. Marquand AF, Kia SM, Zabihi M, Wolfers T, Buitelaar JK, Beckmann CF. Conceptualizing mental disorders as deviations from normative functioning. *Molecular Psychiatry* 2019;24(10):1415–1424. doi:10.1038/s41380-019-0441-1
