# Concept figure — MDD Connectivity Subtypes

**Caption:** Three routes to depression subtypes, one honesty test. Harmonized resting-state connectivity matrices from Paper 1 feed (i) HYDRA semi-supervised subtyping (patients grouped by *how* they differ from controls), (ii) normative modeling (patients clustered by shared patterns of deviation from a healthy reference), and (iii) classical unsupervised baselines (k-means / hierarchical). All subtype claims are validated leave-one-site-out; whatever replicates across unseen sites becomes input to Paper 3 (SSRI response prediction).

```mermaid
flowchart LR
    A["Harmonized connectivity matrices<br/>(Paper 1 output)"] --> H["HYDRA<br/>semi-supervised subtypes"]
    A --> N["Normative modeling<br/>deviation-map subtypes"]
    A --> B["Baselines<br/>k-means / hierarchical"]
    H & N & B --> V{"Leave-one-site-out<br/>validation"}
    V --> R["Cross-site-replicable subtypes?<br/>+ inputs for Paper 3"]
```

*A rendered PNG concept figure was generated for this repository; because binary assets cannot be committed through the tooling used for this update, this file carries the faithful Mermaid source of the same diagram.*
