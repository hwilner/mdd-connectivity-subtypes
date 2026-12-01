# Concept figure — MDD Connectivity Subtypes

**Caption:** Three routes to depression subtypes, one honesty test. Harmonized connectivity matrices from the companion repository `mdd-subtyping-replication-framework` feed (i) HYDRA semi-supervised subtyping (patients grouped by *how* they differ from controls), (ii) normative modeling (patients clustered by shared patterns of deviation from a healthy reference), and (iii) classical unsupervised baselines (k-means / hierarchical). All subtype claims are validated leave-one-site-out; whatever replicates across unseen sites becomes input to later work on SSRI response prediction.

```mermaid
flowchart LR
    A["Harmonized connectivity matrices<br/>(repository output)"] --> H["HYDRA<br/>semi-supervised subtypes"]
    A --> N["Normative modeling<br/>deviation-map subtypes"]
    A --> B["Baselines<br/>k-means / hierarchical"]
    H & N & B --> V{"Leave-one-site-out<br/>validation"}
    V --> R["Cross-site-replicable subtypes?"]
```

## Files

| File | Role |
|---|---|
| `concept_figure.md` | This file: the Mermaid source, which GitHub renders directly. |
| `01-concept-schematic.svg` | The editable drawing that the rendered PNG is produced from. |
| `01-concept-schematic.png` | The raster image that the introduction embeds. |

The PNG and the SVG are generated from the Mermaid diagram above and carry the same labels. The repository guard `tools/check_docs.py` checks that the labels in the Mermaid source and the labels in the SVG still agree, so the two cannot drift apart unnoticed. Regenerate the PNG from the SVG with LibreOffice's headless SVG-to-PNG filter.
