# Extended Introduction — MDD Connectivity Subtypes (Paper 2)

> **Series note:** This is **Paper 2 of 3** in the MDD subtyping series. It **builds on Paper 1** (`mdd-subtyping-replication-framework`), which delivers the ComBat harmonization pipeline, the leave-one-site-out (LOSO) replication framework with three replication metrics, a registry of eight published MDD findings, and staging scripts (`make benchmark`). Paper 2's subtype assignments and models are designed to become inputs to Paper 3 (`mdd-ssri-response-prediction`).

This document is written for readers with **no background in neuroscience or medicine**. Everything is explained from first principles, with analogies. For a more technical summary, see [docs/INTRODUCTION.md](INTRODUCTION.md).

---

## 1. One diagnosis, many conditions?

Imagine two patients. Both walk into a clinic and both receive the same diagnosis: **major depressive disorder (MDD)**.

Patient A can't sleep, feels numb, and her brain scans show unusually quiet connections in a network that usually lights up when the mind is at rest. Patient B sleeps too much, feels crushing anxiety, and his scans show unusually *overactive* connections in the same network. Same label. Arguably opposite biology.

This isn't a hypothetical quirk. The diagnosis of depression is **polythetic**, which is a fancy way of saying: there is a checklist of symptoms, and you qualify if you have enough of them — no matter *which* ones. Two people can both qualify while sharing almost no symptoms at all. If the symptoms can differ that much, it is reasonable to suspect the underlying brain biology differs too, and that "depression" is really an umbrella over several distinct conditions that we currently lump together.

Why does this matter? Because nearly everything researchers and doctors do depends on the grouping. When a study compares "depressed patients" with "healthy controls," it averages patients A and B together — and opposite patterns can literally cancel out, making real effects look like nothing. When a doctor prescribes a treatment, the one-size-fits-all label means the only strategy is trial and error. If we could carve depression into **biologically coherent subtypes**, comparisons would be sharper and, eventually, treatment could be matched to biology instead of to chance.

```mermaid
flowchart LR
    subgraph "Today: one umbrella"
        D[Diagnosis: MDD] --> P1[Patient A<br/>quiet network]
        D --> P2[Patient B<br/>overactive network]
        D --> P3[Patient C<br/>mixed pattern]
        P1 & P2 & P3 --> AVG[Group average<br/>effects cancel out]
    end
    subgraph "Goal: meaningful subtypes"
        S1[Subtype 1] --> T1[Sharper comparisons<br/>+ targeted research]
        S2[Subtype 2] --> T2[Sharper comparisons<br/>+ targeted research]
    end
```

That is the goal of this paper: find out whether **resting-state connectivity subtypes** of depression exist that reproduce on data the analysis has never seen.

## 2. What is "resting-state connectivity," anyway?

An MRI scanner can measure blood-flow changes in the brain over time. When a person simply lies in the scanner and lets their mind wander — this is called the **resting state** — different brain regions show slow, coordinated fluctuations. If two regions tend to rise and fall together, we say they have high **functional connectivity**. Collect every pairwise connection and you get a **connectivity matrix**: a giant table of correlation-like numbers that acts as a fingerprint of that person's brain organization at rest.

Meta-analyses have established that depression involves disrupted connectivity in large-scale networks — the default mode network (active during mind-wandering and self-focused thought), frontoparietal control networks, and limbic and attention networks (Kaiser et al., 2015). The REST-meta-MDD consortium, pooling scans from many hospitals, found in 1,300 patients and 1,128 controls that connectivity *within* the default mode network is reduced specifically in **recurrent** depression (Yan et al., 2019). So the group-level signal is real. What we don't know is whether patients **cluster** into distinct connectivity types or vary continuously — like the difference between discrete music genres and a smooth spectrum of taste.

## 3. Clustering, in plain terms

**Clustering** is the machine-learning term for automatically discovering groups. Think about how a music-streaming service could discover "genres" without anyone telling it what jazz or metal is: it looks at millions of listening histories, notices that listeners who like artist X overwhelmingly also like artist Y, and groups the artists (or listeners) accordingly. Nobody labeled the genres; they emerge from the data's structure.

Brain subtyping works the same way, with connectivity matrices in place of listening histories. We feed in thousands of fingerprints and ask an algorithm: *do these sort naturally into piles?* Classical tools like k-means or hierarchical clustering just measure similarity between fingerprints and draw boundaries.

But there's a catch, and it leads us to the first key method of this paper.

## 4. HYDRA's trick: define patients by how they differ from healthy people

Naive clustering has a blind spot. Suppose the biggest source of variation in the data is not disease at all but age, or scanner quirks, or head motion. A purely unsupervised algorithm will happily discover "subtypes" of head motion — technically real structure, clinically useless.

**HYDRA (Heterogeneity through Discriminative Analysis)** (Varol et al., 2017) uses a clever **semi-supervised** trick. Instead of ignoring the healthy controls, it uses them as an anchor. HYDRA asks: *in how many distinct ways do patients deviate from controls?* Concretely, it learns several dividing surfaces (hyperplanes) that each separate some patients from the healthy reference group, and each face of the resulting shape corresponds to a candidate subtype. Patients are grouped by **which direction they depart from healthy**, not by overall resemblance to each other.

Analogy: rather than sorting a pile of apples by how they look in general, you define groups by "too sour vs. too soft vs. too small" — categories defined relative to a reference standard. Confounding variation that affects patients and controls alike tends to cancel out, so the discovered subtypes are more likely to reflect disease.

## 5. Normative modeling: growth charts for the brain

The second method takes a completely different angle. Pediatricians use **growth charts**: curves showing the expected height of a child at each age, with bands for normal variation. A child isn't compared to "other short children"; they're compared to *where they should be* on the curve.

**Normative modeling** (Marquand et al., 2016; Marquand et al., 2019) applies this to the brain. Using only healthy controls, we fit a model that predicts each connection's expected strength given a person's age and sex. Then, for each patient, we compute a **deviation map**: for every connection, how far — in units of normal variation — is this person from the expected curve? These are **z-scores**: zero means "perfectly typical," +2 or −2 means "unusually high/low."

Now subtyping becomes: *do patients share patterns of departure from normal?* Two patients might have quite different raw fingerprints but the same deviation pattern — both too low in the same network — and normative modeling catches what raw similarity misses.

```mermaid
flowchart TB
    subgraph "Two routes to subtypes"
        A[Harmonized connectivity matrices<br/>Paper 1 output] --> H[HYDRA<br/>semi-supervised:<br/>group patients by how they<br/>differ FROM healthy controls]
        A --> N[Normative modeling<br/>fit expected curves on controls,<br/>compute per-patient z-deviation maps,<br/>cluster the deviation patterns]
        A --> B[Baselines: k-means / hierarchical<br/>on raw connectivity]
        H & N & B --> V{Leave-one-site-out validation}
    end
```

## 6. The Drysdale lesson: why "it worked on my data" isn't enough

In 2017, Drysdale and colleagues published a landmark result in *Nature Medicine*: four connectivity-defined depression subtypes that even appeared to differ in their response to brain-stimulation treatment (Drysdale et al., 2017). It was front-page news for precision psychiatry.

Two years later, Dinga and colleagues attempted a careful methodological replication in an independent sample — and the result collapsed. Neither the brain–symptom correlations nor the cluster structure survived rigorous statistical testing (Dinga et al., 2019). This was not an accusation of bad faith; it's a demonstration of a general phenomenon. At typical neuroimaging sample sizes, the error bars on cross-validated results are so wide that impressive-looking accuracy can be a mirage of noise plus analytic flexibility (Varoquaux, 2018).

The field's takeaway: **subtype claims must survive adversarial, out-of-sample testing — ideally on entirely different hospital sites.** A scanner in Beijing and a scanner in Chengdu produce systematically different numbers. If a subtype structure is real biology, it should show up in both. If it only shows up where it was discovered, it's likely an artifact of that site.

This is exactly what Paper 1 built: **leave-one-site-out (LOSO)** validation. Learn everything on data from N−1 hospitals, then test on the one hospital the algorithm never saw. Repeat, leaving out each site in turn. Combined with **ComBat harmonization** (Fortin et al., 2018) — a statistical technique that removes site/scanner batch effects while preserving biology — LOSO is the honesty test this whole series is built around.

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

## 7. The data and the honest dependency

REST-meta-MDD Phase II (~2,400 subjects, ~25 sites; Yan et al., 2019; Chen et al., 2022) is the largest harmonized multi-site resting-state depression resource available for this kind of test. Access is governed by a **Data Use Agreement (DUA)** through the R-fMRI Maps Project. Until that is in place, everything here runs on synthetic data via the Paper 1 staging pipeline (`make benchmark`), which verifies the machinery end-to-end but cannot answer the scientific question. We say this plainly because pretending otherwise is how the field got into the Drysdale situation.

## 8. Where this paper sits in the series

```mermaid
flowchart LR
    P1["<b>Paper 1</b><br/>mdd-subtyping-replication-framework<br/>ComBat harmonization + LOSO benchmark<br/>+ registry of 8 published findings"]
    P2["<b>Paper 2 (this repo)</b><br/>mdd-connectivity-subtypes<br/>HYDRA + normative-deviation subtypes,<br/>validated leave-one-site-out"]
    P3["<b>Paper 3</b><br/>mdd-ssri-response-prediction<br/>Do subtypes predict SSRI response?"]
    P1 --> P2 --> P3
```

## 9. Key formulas, in one plain sentence each

**Clustering stability (adjusted Rand index).** Split the data in half, cluster each half independently, and the adjusted Rand index tells you how similar the two groupings are beyond what chance would give you — if the subtypes are real, the halves should agree. Friendly explainers: [StatQuest — clustering](https://statquest.org/) and [Khan Academy — statistics & probability](https://www.khanacademy.org/math/statistics-probability).

**Z-deviation score.** A z-score simply measures how many "typical spreads" (standard deviations) a single observation sits away from the average, so a z of −2.5 means "much lower than expected for someone of that age and sex." Friendly explainers: [Seeing Theory — probability distributions](https://seeing-theory.brown.edu/) and [StatQuest — normal distributions and z-scores](https://statquest.org/).

Both ideas are simple, and both are load-bearing: stability tells us whether the groups exist at all, and z-scores turn "is this person odd?" into a number we can cluster and validate.

## References

All references below are reused verbatim from this repository's verified [INTRODUCTION.md](INTRODUCTION.md):

1. Yan C-G, et al. *PNAS* 2019;116(18):9078–9083. doi:10.1073/pnas.1900390116
2. Kaiser RH, et al. *JAMA Psychiatry* 2015;72(6):603–611. doi:10.1001/jamapsychiatry.2015.0071
3. Drysdale AT, et al. *Nature Medicine* 2017;23(1):28–38. doi:10.1038/nm.4246
4. Dinga R, et al. *NeuroImage: Clinical* 2019;22:101796. doi:10.1016/j.nicl.2019.101796
5. Varoquaux G. *NeuroImage* 2018;180:68–77. doi:10.1016/j.neuroimage.2017.06.061
6. Fortin J-P, et al. *NeuroImage* 2018;167:104–120. doi:10.1016/j.neuroimage.2017.11.024
7. Marquand AF, et al. *Biological Psychiatry* 2016;80(7):552–561. doi:10.1016/j.biopsych.2015.12.023
8. Chen X, et al. *Psychoradiology* 2022;2(1):32–42. doi:10.1093/psyrad/kkac005
9. Varol E, Sotiras A, Davatzikos C. *NeuroImage* 2017;145:346–364. doi:10.1016/j.neuroimage.2016.02.041
10. Marquand AF, et al. *Molecular Psychiatry* 2019;24(10):1415–1424. doi:10.1038/s41380-019-0441-1
