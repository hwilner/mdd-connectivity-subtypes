"""Synthetic multi-site dataset generator for the staging path.

The generator stands in for the DUA-protected REST-meta-MDD Phase II
derivatives. It produces a dataset with the same shape as the real one -
per-subject connectivity features, age and sex covariates, a diagnosis
label and a site label - and with a planted structure the analysis
utilities can be checked against:

* a control-only generative model for the features, in which age and sex
  carry a known effect;
* a site offset on every feature, of the kind that the companion
  repository's ComBat step removes and that this repository deliberately
  does not model;
* a subtype-specific shift on a subset of the features for the patients,
  so that the deviation route has something to recover.

The output is **not** data and carries **no** scientific meaning. It
exists so that the pipeline can be exercised end to end while the data use
agreement is pending.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ._validation import require_int

__all__ = ["SyntheticDataset", "simulate_multisite"]

#: The master seed fixed by rule 5 of ``docs/METHODS.md``.
DEFAULT_MASTER_SEED = 20250201


@dataclass(frozen=True)
class SyntheticDataset:
    """A synthetic stand-in for the REST-meta-MDD Phase II derivatives.

    Attributes:
        features: The connectivity features, of shape ``(n_subjects,
            n_features)``.
        covariates: The age and sex covariates, of shape ``(n_subjects,
            2)``.
        diagnosis: 1 for an MDD participant, 0 for a healthy control.
        site: The site label of each subject.
        subject_id: A stable identifier of each subject.
        shifted_features: The indices of the features that carry the
            planted patient shift.
        shift_direction: The sign of the planted shift of each shifted
            feature.
        shift_magnitude: The size of the planted shift of each shifted
            feature, in the units of the feature itself.
    """

    features: np.ndarray
    covariates: np.ndarray
    diagnosis: np.ndarray
    site: np.ndarray
    subject_id: np.ndarray
    shifted_features: np.ndarray
    shift_direction: np.ndarray
    shift_magnitude: np.ndarray


def simulate_multisite(
    n_sites: int = 8,
    subjects_per_site: int = 40,
    n_features: int = 30,
    n_shifted: int = 6,
    n_controls_per_site: int = 20,
    seed: int = DEFAULT_MASTER_SEED,
) -> SyntheticDataset:
    """Generate a synthetic multi-site dataset with a planted structure.

    Args:
        n_sites: The number of sites to draw from.
        subjects_per_site: The number of patients per site.
        n_features: The number of connectivity features.
        n_shifted: The number of features that carry the planted patient
            shift.
        n_controls_per_site: The number of healthy controls per site.
        seed: The master seed. The same seed gives the same dataset.

    Returns:
        A :class:`SyntheticDataset`.

    Raises:
        ValueError: If a count is not a whole number of at least 1, or if
            ``n_shifted`` exceeds ``n_features``.
    """
    sites = require_int(n_sites, "n_sites")
    patients = require_int(subjects_per_site, "subjects_per_site")
    features = require_int(n_features, "n_features")
    shifted = require_int(n_shifted, "n_shifted")
    controls = require_int(n_controls_per_site, "n_controls_per_site")
    for name, value in (
        ("n_sites", sites),
        ("subjects_per_site", patients),
        ("n_features", features),
        ("n_controls_per_site", controls),
    ):
        if value < 1:
            raise ValueError(f"{name} must be at least 1, got {value}")
    if shifted < 0:
        raise ValueError(f"n_shifted must not be negative, got {shifted}")
    if shifted > features:
        raise ValueError(
            f"n_shifted must not exceed n_features ({features}), got {shifted}"
        )
    rng = np.random.default_rng(seed & 0xFFFFFFFF)
    total = sites * (patients + controls)
    diagnosis = np.concatenate(
        [np.ones(sites * patients, dtype=int), np.zeros(sites * controls, dtype=int)]
    )
    site = np.concatenate(
        [
            np.repeat(np.arange(sites), patients),
            np.repeat(np.arange(sites), controls),
        ]
    )
    age = rng.uniform(18.0, 65.0, size=total)
    sex = rng.binomial(1, 0.55, size=total).astype(float)
    covariates = np.column_stack([age, sex])
    age_effect = rng.normal(0.0, 0.05, size=features)
    sex_effect = rng.normal(0.0, 0.03, size=features)
    residual_sd = rng.uniform(0.05, 0.20, size=features)
    site_effect = rng.normal(0.0, 0.08, size=(sites, features))
    values = (
        covariates[:, [0]] * age_effect
        + covariates[:, [1]] * sex_effect
        + site_effect[site]
        + rng.normal(0.0, 1.0, size=(total, features)) * residual_sd
    )
    shifted_features = np.sort(rng.choice(features, size=shifted, replace=False))
    patients_mask = diagnosis == 1
    shift_direction = rng.choice([-1.0, 1.0], size=shifted)
    shift_magnitude = 3.0 * residual_sd[shifted_features]
    values[np.ix_(patients_mask, shifted_features)] += (
        shift_direction * shift_magnitude
    )
    subject_id = np.array([f"SUB-{index:05d}" for index in range(total)])
    return SyntheticDataset(
        features=values,
        covariates=covariates,
        diagnosis=diagnosis,
        site=site,
        subject_id=subject_id,
        shifted_features=shifted_features,
        shift_direction=shift_direction,
        shift_magnitude=shift_magnitude,
    )
