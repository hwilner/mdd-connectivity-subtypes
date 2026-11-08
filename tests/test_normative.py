"""Tests for the control-only normative reference model."""

from __future__ import annotations

import numpy as np
import pytest

from mdd_subtypes.normative import (
    deviation_scores,
    extrapolation_mask,
    fit_normative_reference,
)

#: The master seed fixed by rule 5 of ``docs/METHODS.md``.
SEED = 20250201


def _controls(n_controls=200, n_features=5, age_effect=0.3, sex_effect=0.2, seed=SEED):
    """Return a control sample with a known covariate effect.

    Args:
        n_controls: The number of controls to draw.
        n_features: The number of features to draw.
        age_effect: The coefficient of age.
        sex_effect: The coefficient of sex.
        seed: The seed of the random stream.

    Returns:
        A tuple of the features and the covariates.
    """
    rng = np.random.default_rng(seed)
    age = rng.uniform(18.0, 65.0, size=n_controls)
    sex = rng.binomial(1, 0.5, size=n_controls).astype(float)
    covariates = np.column_stack([age, sex])
    features = (
        covariates[:, [0]] * age_effect
        + covariates[:, [1]] * sex_effect
        + rng.normal(0.0, 0.5, size=(n_controls, n_features))
    )
    return features, covariates


def _coefficient_standard_errors(features, covariates):
    """Return the standard error of each design coefficient.

    The errors come from the ordinary least squares fit of every feature
    on the same design, so a test can assert that a recovered coefficient
    is within a stated number of standard errors of the truth instead of
    relying on a loose tolerance.

    Args:
        features: The features, of shape ``(n_controls, n_features)``.
        covariates: The covariates, of shape ``(n_controls,
            n_covariates)``.

    Returns:
        The standard errors of the intercept and of each covariate, in
        that order.
    """
    design = np.column_stack([np.ones(len(covariates)), covariates])
    coefficients, _, _, _ = np.linalg.lstsq(design, features, rcond=None)
    residuals = features - design @ coefficients
    degrees_of_freedom = len(covariates) - design.shape[1]
    variance = float((residuals**2).sum() / degrees_of_freedom)
    covariance = variance * np.linalg.pinv(design.T @ design)
    return np.sqrt(np.diag(covariance))


class TestFitNormativeReference:
    """Fitting the reference on controls."""

    def test_recovers_the_covariate_effects(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        errors = _coefficient_standard_errors(features, covariates)
        assert abs(reference.coefficients[0, 0] - 0.3) <= 4 * errors[1]
        assert abs(reference.coefficients[1, 0] - 0.2) <= 4 * errors[2]

    def test_records_the_control_covariate_range(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        assert reference.covariate_min[0] == pytest.approx(covariates[:, 0].min())
        assert reference.covariate_max[0] == pytest.approx(covariates[:, 0].max())
        assert reference.n_controls == len(covariates)

    def test_uses_the_supplied_names(self):
        features, covariates = _controls()
        reference = fit_normative_reference(
            features, covariates, feature_names=["a", "b", "c", "d", "e"]
        )
        assert reference.feature_names == ("a", "b", "c", "d", "e")
        assert reference.covariate_names == ("age", "sex")

    def test_rejects_mismatched_row_counts(self):
        features, covariates = _controls()
        with pytest.raises(ValueError, match="same number of rows"):
            fit_normative_reference(features, covariates[:-1])

    def test_rejects_a_sample_without_residual_degrees_of_freedom(self):
        features, covariates = _controls(n_controls=3)
        with pytest.raises(ValueError, match="no residual degrees of freedom"):
            fit_normative_reference(features, covariates)

    def test_rejects_a_constant_covariate(self):
        features, covariates = _controls()
        covariates[:, 1] = 1.0
        with pytest.raises(ValueError, match="rank deficient"):
            fit_normative_reference(features, covariates)

    def test_rejects_a_constant_feature(self):
        features, covariates = _controls()
        features[:, 0] = 4.0
        with pytest.raises(ValueError, match="explained exactly"):
            fit_normative_reference(features, covariates)

    def test_rejects_non_finite_features(self):
        features, covariates = _controls()
        features[3, 2] = np.inf
        with pytest.raises(ValueError, match="non-finite"):
            fit_normative_reference(features, covariates)

    def test_rejects_a_mismatched_name_count(self):
        features, covariates = _controls()
        with pytest.raises(ValueError, match="one name per column"):
            fit_normative_reference(features, covariates, feature_names=["a"])


class TestDeviationScores:
    """Scoring subjects against a fitted reference."""

    def test_control_deviations_are_centred_and_scaled(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        scores = deviation_scores(features, covariates, reference)
        assert np.abs(scores.mean(axis=0)).max() < 0.1
        assert np.abs(scores.std(axis=0, ddof=1) - 1.0).max() < 0.15

    def test_a_planted_shift_moves_the_deviation(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        shifted = features.copy()
        shifted[0, 0] += 3.0 * reference.residual_sd[0]
        scores = deviation_scores(shifted, covariates, reference)
        others = np.abs(scores[1:, 0])
        assert scores[0, 0] > 2.0
        # The shifted subject has to stand out from the control sample,
        # not merely exceed a fixed number.
        assert scores[0, 0] > np.percentile(others, 99)

    def test_the_covariate_effect_is_removed(self):
        # Two subjects with the same connectivity value but different ages
        # must not receive the same deviation score.
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        same = np.repeat(features[:1], 2, axis=0)
        ages = np.array([[20.0, 0.0], [60.0, 0.0]])
        scores = deviation_scores(same, ages, reference)
        assert scores[0, 0] != pytest.approx(scores[1, 0])

    def test_rejects_a_feature_count_mismatch(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        with pytest.raises(ValueError, match="reference was fitted on"):
            deviation_scores(features[:, :2], covariates, reference)

    def test_rejects_a_covariate_count_mismatch(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        with pytest.raises(ValueError, match="reference was fitted on"):
            deviation_scores(features, covariates[:, :1], reference)


class TestExtrapolationMask:
    """Flagging subjects outside the control covariate range."""

    def test_flags_a_subject_beyond_the_control_range(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        inside = np.array([[reference.covariate_min[0], 0.0]])
        outside = np.array([[reference.covariate_max[0] + 10.0, 0.0]])
        assert not extrapolation_mask(inside, reference)[0]
        assert extrapolation_mask(outside, reference)[0]

    def test_does_not_flag_the_controls_themselves(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        assert not extrapolation_mask(covariates, reference).any()

    def test_rejects_a_covariate_count_mismatch(self):
        features, covariates = _controls()
        reference = fit_normative_reference(features, covariates)
        with pytest.raises(ValueError, match="reference was fitted on"):
            extrapolation_mask(covariates[:, :1], reference)
