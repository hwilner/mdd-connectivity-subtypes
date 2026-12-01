# Introduction — MDD Connectivity Subtypes

This repository **builds directly on the companion repository** `mdd-subtyping-replication-framework`, which provides the harmonized REST-meta-MDD Phase II dataset and the leave-one-site-out replication benchmark used here for subtype discovery and validation.

## Concept figure

The pipeline in one picture — the companion repository's harmonized connectivity matrices feed three subtyping routes (HYDRA, normative-deviation clustering, unsupervised baselines), and every claimed subtype must survive leave-one-site-out validation before feeding later work on treatment-response prediction (standalone version: [figures/concept_figure.md](figures/concept_figure.md)):

![Concept figure: harmonized connectivity matrices feed three parallel subtyping routes, and only subtypes surviving site holdout are kept](figures/01-concept-schematic.png)

*Figure 1: Harmonized connectivity matrices feed three parallel subtyping routes, and only subtypes surviving site holdout are kept. (Editable Mermaid source: [figures/concept_figure.md](figures/concept_figure.md).)*

## Background

Major depressive disorder (MDD) is defined by a polythetic symptom criterion: two patients can share a diagnosis while sharing almost no symptoms, and they can differ dramatically in course and treatment response. This clinical heterogeneity is widely believed to reflect biological heterogeneity, which is the central premise of the "biotyping" research program: carve depression into neurobiologically coherent subtypes so that case–control comparisons, and eventually treatment selection, are performed within more homogeneous populations.

Resting-state functional MRI (R-fMRI) is the modality of choice for this program. Meta-analyses of resting-state connectivity in MDD implicate distributed dysfunction of the default mode network (DMN), frontoparietal control, limbic, and attention networks [2], and the REST-meta-MDD consortium demonstrated in 1,300 patients and 1,128 controls that within-DMN connectivity is reduced specifically in recurrent MDD [1]. But group-average effects do not tell us whether patients form discrete connectivity-defined subtypes or vary continuously.

The biotyping program reached its peak visibility with Drysdale et al. (2017), who clustered resting-state connectivity patterns in a multi-site cohort and reported four neurophysiological subtypes that differed in clinical profiles and in response to transcranial magnetic stimulation [3]. The follow-up was sobering: Dinga et al. (2019) attempted a methodological replication in an independent sample and found that the canonical correlations linking connectivity to symptoms, and the resulting cluster structure, were not statistically significant under rigorous testing [4]. Broader methodological work explains why such failures should be expected: at typical neuroimaging sample sizes, cross-validation error bars are so large that apparently strong subtype or prediction results can arise from noise and analytic flexibility [5]. The lesson is not that subtypes do not exist, but that subtype claims must survive adversarial, out-of-sample — ideally out-of-site — validation.

This paper adopts two complementary strategies designed to be more robust than naive clustering. First, HYDRA (Heterogeneity through Discriminative Analysis) is a semi-supervised method that simultaneously separates patients from controls and partitions patients by identifying multiple max-margin hyperplanes, each face of the resulting polytope corresponding to a candidate disease subtype [9]. Because subtypes are defined by discriminative disease effects rather than overall similarity, HYDRA is less prone to discovering clusters driven by confounds. Second, normative modeling reframes heterogeneity as individual deviation from a normative reference: a model of connectivity as a function of age and sex is fit on controls, and each patient's pattern of deviation (extreme positive or negative z-scores) is used as a fingerprint of their atypicality [7][10]. Subtyping on deviation maps asks whether patients share *patterns of departure from normal*, which need not align with raw-connectivity similarity.

Both strategies depend absolutely on the infrastructure built in the companion repository `mdd-subtyping-replication-framework`: ComBat harmonization removes site/scanner batch effects while preserving biological variance of interest [6], and the leave-one-site-out (LOSO) benchmark ensures that any claimed subtype reproduces on a site the model never saw. REST-meta-MDD Phase II (~2,400 subjects, ~25 sites, harmonized resting-state fMRI) [1][8] is the harmonized multi-site MDD resting-state resource this paper consumes, and its site structure is what makes an out-of-site test possible at all. A larger release from the same consortium has since been assembled, with a different preprocessing pipeline and a different set of cohorts; whether to extend the scope to it is recorded as an open decision in [docs/DECISIONS.md](DECISIONS.md).

## Prior work and gap

Prior MDD connectivity subtyping studies used modest single- or few-site samples, unsupervised clustering (hierarchical clustering, k-means, community detection) on raw connectivity, and internal validation only [3][4]. None has combined (i) a sample of this scale, (ii) rigorous site-level harmonization, (iii) semi-supervised subtyping that explicitly models the patient–control contrast, (iv) normative-deviation subtyping, and (v) leave-one-site-out validation. The gap is therefore not another subtype solution but a definitive answer to whether cross-site-replicable MDD connectivity subtypes exist at all, and which method — if any — yields them.

## Research questions

1. Do reproducible resting-state connectivity subtypes of MDD exist across the ~25 REST-meta-MDD Phase II sites?
2. Does HYDRA semi-supervised subtyping outperform unsupervised clustering baselines under leave-one-site-out validation?
3. Do normative-model deviation scores capture subtype structure that is invisible to raw-connectivity subtyping?
4. Do the resulting subtypes show distinct clinical profiles (severity, episode course, symptom dimensions) that replicate across sites?

## Data

| Dataset | Size | Content | Access |
| --- | --- | --- | --- |
| Harmonized REST-meta-MDD Phase II | ~2,400 subjects, ~25 sites | ComBat-harmonized FC matrices + phenotypes (companion pipeline) | Internal (`mdd-subtyping-replication-framework`) + DUA via R-fMRI Maps Project [8] |

## Methods

- HYDRA semi-supervised subtyping of MDD patients against controls on harmonized connectivity features; number of subtypes *k* selected by cross-validated split-sample stability (adjusted Rand index) [9].
- Normative modeling: control-based reference models of each connectivity edge (conditional on age, sex, site-residual covariates); per-patient deviation z-maps; clustering of deviation patterns with stability-based model selection [7][10].
- Baselines: k-means and hierarchical clustering on raw connectivity, reproducing the Drysdale-style pipeline [3] with the statistical safeguards demanded by Dinga et al. [4].
- All discovery and evaluation nested inside the companion repository's leave-one-site-out benchmark: subtypes are learned on N−1 sites, assigned to the held-out site, and stability/association metrics computed there. Error bars reported per Varoquaux [5].
- Clinical validation: subtype differences in symptom severity, episode status (first-episode vs. recurrent, per the Phase I DMN finding [1]), and symptom dimensions, tested out-of-site.

## Expected contributions

- Either the first cross-site-replicable resting-state connectivity subtypes of MDD, or a rigorous null result with a power analysis defining the effect sizes the field should stop chasing.
- A head-to-head methodological comparison of HYDRA, normative-deviation subtyping, and unsupervised baselines under identical LOSO conditions.
- Open subtype assignments, trained models, and deviation maps that serve as direct inputs to later work on treatment-response prediction.

## Scope and boundary

- Discovery restricted to REST-meta-MDD Phase II; external validation in other public cohorts only where data agreements allow.
- No treatment-response modeling — that is the remit of later work.
- We test dimensional deviation structure as well as discrete subtypes; we do not assume *a priori* that discrete biotypes exist [4][10].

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
