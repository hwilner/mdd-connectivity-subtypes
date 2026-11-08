"""Control-only normative reference model and per-subject deviation scores.

This module implements the normative-deviation route of ``docs/METHODS.md``
(decision D3). A reference model of connectivity is fitted on healthy
controls only, conditional on the covariates that describe the control
sample (age and sex by default). Each subject is then compared with the
reference: the deviation score of a feature is the distance between the
subject's observed value and the value the reference predicts for them,
in units of the reference's own residual spread.

Fitting on controls alone is the point of the method, and it is also the
rule the hygiene section of ``docs/METHODS.md`` enforces: the controls of a
held-out site must never be used to fit the reference they are judged
against. The functions here take the control sample as an argument, so the
caller is the one that decides which controls are in scope, and
:func:`deviation_scores` reports the covariate range the reference was
fitted on so that extrapolation can be detected.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ._validation import check_feature_matrix

__all__ = [
    "NormativeReference",
    "deviation_scores",
    "extrapolation_mask",
    "fit_normative_reference",
]

#: Relative tolerance below which a feature's residual spread is treated as
#: zero. A feature that the covariates explain exactly has no deviation
#: scale, and dividing by it would turn the deviation score into infinity.
_RESIDUAL_SD_TOLERANCE = 1e-12


@dataclass(frozen=True)
class NormativeReference:
    """A fitted control-only normative reference, one model per feature.

    Attributes:
        feature_names: The name of each feature, in column order.
        covariate_names: The name of each covariate, in column order.
        coefficients: The covariate coefficients, of shape
            ``(n_covariates, n_features)``.
        intercepts: The intercept of each feature's model, of shape
            ``(n_features,)``.
        residual_sd: The residual spread of each feature's model, of shape
            ``(n_features,)``.
        covariate_min: The smallest control value of each covariate, of
            shape ``(n_covariates,)``.
        covariate_max: The largest control value of each covariate, of
            shape ``(n_covariates,)``.
        n_controls: The number of controls the reference was fitted on.
    """

    feature_names: tuple[str, ...]
    covariate_names: tuple[str, ...]
    coefficients: np.ndarray
    intercepts: np.ndarray
    residual_sd: np.ndarray
    covariate_min: np.ndarray
    covariate_max: np.ndarray
    n_controls: int


def _name_columns(count: int, given: object, name: str) -> tuple[str, ...]:
    """Return the column names, falling back to positional names.

    Args:
        count: The number of columns that need a name.
        given: The names supplied by the caller, or ``None``.
        name: The argument name, used in the error message.

    Returns:
        A tuple of ``count`` names.

    Raises:
        ValueError: If ``given`` is not ``None`` and its length does not
            match ``count``.
    """
    if given is None:
        return tuple(f"{name}_{index}" for index in range(count))
    names = tuple(str(item) for item in given)
    if len(names) != count:
        raise ValueError(
            f"{name} must have one name per column ({count}), got {len(names)}"
        )
    return names


def fit_normative_reference(
    features: object,
    covariates: object,
    feature_names: object = None,
    covariate_names: object = ("age", "sex"),
) -> NormativeReference:
    """Fit the control-only normative reference model.

    One ordinary least squares model is fitted per feature, with the
    covariates and an intercept as predictors. The residual spread of each
    model is what turns a raw difference into a deviation score.

    Args:
        features: The control features, a two-dimensional array of shape
            ``(n_controls, n_features)``.
        covariates: The control covariates, a two-dimensional array of
            shape ``(n_controls, n_covariates)``.
        feature_names: Optional names for the features.
        covariate_names: Optional names for the covariates. Defaults to
            ``("age", "sex")``.

    Returns:
        A :class:`NormativeReference` holding the fitted models.

    Raises:
        ValueError: If either array is not finite and two-dimensional, if
            the two arrays hold a different number of rows, if the control
            sample leaves no residual degrees of freedom, if the covariate
            matrix is rank deficient, or if a feature is so exactly
            explained by the covariates that its deviation scale is zero.
    """
    matrix = check_feature_matrix(features, "features")
    design = check_feature_matrix(covariates, "covariates")
    n_controls = matrix.shape[0]
    if design.shape[0] != n_controls:
        raise ValueError(
            "features and covariates must hold the same number of rows, got "
            f"{n_controls} and {design.shape[0]}"
        )
    n_covariates = design.shape[1]
    n_features = matrix.shape[1]
    if n_controls <= n_covariates + 1:
        raise ValueError(
            f"fitting {n_controls} controls with {n_covariates} covariates "
            "leaves no residual degrees of freedom, so the residual spread "
            "cannot be estimated"
        )
    full_design = np.column_stack([np.ones(n_controls), design])
    if np.linalg.matrix_rank(full_design) < full_design.shape[1]:
        raise ValueError(
            "the covariate matrix is rank deficient: at least one covariate "
            "is constant or collinear with another, so its effect cannot be "
            "separated from the intercept"
        )
    coefficients = np.zeros((n_covariates, n_features), dtype=float)
    intercepts = np.zeros(n_features, dtype=float)
    residual_sd = np.zeros(n_features, dtype=float)
    degrees_of_freedom = n_controls - full_design.shape[1]
    for index in range(n_features):
        beta, _, _, _ = np.linalg.lstsq(full_design, matrix[:, index], rcond=None)
        intercepts[index] = beta[0]
        coefficients[:, index] = beta[1:]
        residuals = matrix[:, index] - full_design @ beta
        residual_sd[index] = float(
            np.sqrt(float(residuals @ residuals) / degrees_of_freedom)
        )
    scale = np.maximum(np.abs(matrix).max(axis=0), 1.0)
    degenerate = np.flatnonzero(residual_sd <= _RESIDUAL_SD_TOLERANCE * scale)
    if degenerate.size:
        names = _name_columns(n_features, feature_names, "feature")
        listed = ", ".join(f"{names[index]}" for index in degenerate)
        raise ValueError(
            "the following features are explained exactly by the covariates, "
            "so their deviation scores have no scale and are undefined: "
            f"{listed}"
        )
    return NormativeReference(
        feature_names=_name_columns(n_features, feature_names, "feature"),
        covariate_names=_name_columns(n_covariates, covariate_names, "covariate"),
        coefficients=coefficients,
        intercepts=intercepts,
        residual_sd=residual_sd,
        covariate_min=design.min(axis=0),
        covariate_max=design.max(axis=0),
        n_controls=n_controls,
    )


def _predict(reference: NormativeReference, covariates: np.ndarray) -> np.ndarray:
    """Return the reference's predicted value for each feature and subject.

    Args:
        reference: The fitted normative reference.
        covariates: A two-dimensional array of shape ``(n_subjects,
            n_covariates)``.

    Returns:
        The predicted values, of shape ``(n_subjects, n_features)``.
    """
    design = np.column_stack([np.ones(covariates.shape[0]), covariates])
    return design @ np.vstack([reference.intercepts, reference.coefficients])


def deviation_scores(
    features: object, covariates: object, reference: NormativeReference
) -> np.ndarray:
    """Return the per-subject deviation z-scores under a normative reference.

    The deviation score of a feature is the distance between the subject's
    observed value and the value the reference predicts for them, divided
    by the reference's residual spread for that feature.

    Args:
        features: The subject features, a two-dimensional array of shape
            ``(n_subjects, n_features)``.
        covariates: The subject covariates, a two-dimensional array of
            shape ``(n_subjects, n_covariates)``.
        reference: The fitted normative reference.

    Returns:
        The deviation z-scores, of shape ``(n_subjects, n_features)``.

    Raises:
        ValueError: If either array is not finite and two-dimensional, if
            the two arrays hold a different number of rows, if the number
            of features or covariates does not match the reference, or if
            a subject's covariates are not finite.
    """
    matrix = check_feature_matrix(features, "features")
    design = check_feature_matrix(covariates, "covariates")
    if matrix.shape[0] != design.shape[0]:
        raise ValueError(
            "features and covariates must hold the same number of rows, got "
            f"{matrix.shape[0]} and {design.shape[0]}"
        )
    n_features = len(reference.feature_names)
    if matrix.shape[1] != n_features:
        raise ValueError(
            f"the reference was fitted on {n_features} features, got {matrix.shape[1]}"
        )
    n_covariates = len(reference.covariate_names)
    if design.shape[1] != n_covariates:
        raise ValueError(
            f"the reference was fitted on {n_covariates} covariates, got {design.shape[1]}"
        )
    predicted = _predict(reference, design)
    return (matrix - predicted) / reference.residual_sd


def extrapolation_mask(covariates: object, reference: NormativeReference) -> np.ndarray:
    """Return a per-subject flag for covariates outside the control range.

    A subject whose covariates fall outside the range the reference was
    fitted on is scored by extrapolation rather than by interpolation, so
    their deviation scores are less trustworthy than the number suggests.

    Args:
        covariates: The subject covariates, a two-dimensional array of
            shape ``(n_subjects, n_covariates)``.
        reference: The fitted normative reference.

    Returns:
        A boolean array of shape ``(n_subjects,)`` that is ``True`` for the
        subjects with at least one covariate outside the control range.

    Raises:
        ValueError: If ``covariates`` is not a finite two-dimensional array
            or does not match the reference's covariate count.
    """
    design = check_feature_matrix(covariates, "covariates")
    n_covariates = len(reference.covariate_names)
    if design.shape[1] != n_covariates:
        raise ValueError(
            f"the reference was fitted on {n_covariates} covariates, got {design.shape[1]}"
        )
    outside = (design < reference.covariate_min) | (design > reference.covariate_max)
    return outside.any(axis=1)
