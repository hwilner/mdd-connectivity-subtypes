"""Utilities for the MDD connectivity-subtype pipelines (Paper 2).

The package holds the analysis utilities that ``docs/METHODS.md`` plans to
use: the split-half stability machinery behind the k-selection rule (D2)
and the control-only normative reference model behind the deviation-map
route (D3).

Every function here is a pure utility. It takes arrays from the caller
and returns arrays, and none of them reads the data use agreement
protected REST-meta-MDD Phase II derivatives. The synthetic generator in
:mod:`mdd_subtypes.synthetic` exists so that the pipeline can be exercised
end to end before those data are available.
"""

from __future__ import annotations

from .normative import (
    NormativeReference,
    deviation_scores,
    extrapolation_mask,
    fit_normative_reference,
)
from .stability import (
    KMeansResult,
    SplitHalfResult,
    StabilityCurve,
    adjusted_rand_index,
    kmeans,
    split_half_stability,
    stability_curve,
)
from .synthetic import SyntheticDataset, simulate_multisite

__all__ = [
    "KMeansResult",
    "NormativeReference",
    "SplitHalfResult",
    "StabilityCurve",
    "SyntheticDataset",
    "adjusted_rand_index",
    "deviation_scores",
    "extrapolation_mask",
    "fit_normative_reference",
    "kmeans",
    "simulate_multisite",
    "split_half_stability",
    "stability_curve",
]
