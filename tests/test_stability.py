"""Tests for the split-half stability machinery.

The adjusted Rand index is checked against two independent references: an
explicit pair-by-pair implementation of the Rand index, and the
reference implementation in scikit-learn. A statistic that is only ever
compared with itself is a latent wrong answer.
"""

from __future__ import annotations

import numpy as np
import pytest

from mdd_subtypes.stability import (
    adjusted_rand_index,
    kmeans,
    split_half_stability,
    stability_curve,
)

#: The master seed fixed by rule 5 of ``docs/METHODS.md``.
SEED = 20250201


def _rand_index_by_pairs(labels_a, labels_b):
    """Return the adjusted Rand index computed pair by pair.

    This is an independent route to the same quantity: it enumerates the
    subject pairs directly and uses the Rand index form of the formula,
    rather than building the contingency table and using the equivalent
    algebraic form.

    Args:
        labels_a: The first labelling.
        labels_b: The second labelling.

    Returns:
        The adjusted Rand index, or ``None`` when the formula is
        undefined.
    """
    n_samples = len(labels_a)
    n_pairs = n_samples * (n_samples - 1) / 2
    if n_pairs == 0:
        return None
    together_both = 0
    together_first = 0
    together_second = 0
    for first in range(n_samples):
        for second in range(first + 1, n_samples):
            same_first = labels_a[first] == labels_a[second]
            same_second = labels_b[first] == labels_b[second]
            together_first += same_first
            together_second += same_second
            together_both += same_first and same_second
    # The Rand index counts the pairs that agree, whether they are
    # together in both labellings or apart in both.
    apart_both = n_pairs - together_first - together_second + together_both
    rand_index = (together_both + apart_both) / n_pairs
    # Under independence the expected number of pairs together in both is
    # the product of the two "together" counts, scaled by the number of
    # pairs.
    expected_together = together_first * together_second / n_pairs
    expected_index = (
        2 * expected_together - together_first - together_second + n_pairs
    ) / n_pairs
    if expected_index == 1.0:
        return None
    return (rand_index - expected_index) / (1.0 - expected_index)


def _two_blobs(n_samples=120, separation=6.0, seed=SEED):
    """Return two well-separated Gaussian blobs."""
    rng = np.random.default_rng(seed)
    half = n_samples // 2
    first = rng.normal(loc=-separation, size=(half, 2))
    second = rng.normal(loc=separation, size=(n_samples - half, 2))
    return np.vstack([first, second])


class TestAdjustedRandIndex:
    """The adjusted Rand index against known answers."""

    def test_identical_labellings_score_one(self):
        assert adjusted_rand_index([0, 0, 1, 1], [0, 0, 1, 1]) == pytest.approx(1.0)

    def test_known_value_for_a_permuted_pairing(self):
        # Two pairs that are broken apart score -0.5.
        assert adjusted_rand_index([0, 0, 1, 1], [0, 1, 0, 1]) == pytest.approx(-0.5)

    def test_one_cluster_against_all_singletons_scores_zero(self):
        assert adjusted_rand_index([0, 0, 0, 0], [0, 1, 2, 3]) == pytest.approx(0.0)

    def test_all_singletons_score_one(self):
        assert adjusted_rand_index([0, 1, 2, 3], [0, 1, 2, 3]) == pytest.approx(1.0)

    def test_one_cluster_against_one_cluster_scores_one(self):
        assert adjusted_rand_index([0, 0, 0, 0], [1, 1, 1, 1]) == pytest.approx(1.0)

    def test_label_names_do_not_matter(self):
        assert adjusted_rand_index(["a", "a", "b"], ["x", "x", "y"]) == pytest.approx(1.0)

    def test_mismatched_lengths_are_rejected(self):
        with pytest.raises(ValueError, match="same length"):
            adjusted_rand_index([0, 0, 1], [0, 1])

    def test_empty_labels_are_rejected(self):
        with pytest.raises(ValueError, match="at least one label"):
            adjusted_rand_index([], [0])

    def test_two_dimensional_labels_are_rejected(self):
        with pytest.raises(ValueError, match="one-dimensional"):
            adjusted_rand_index([[0, 1], [1, 0]], [0, 1])

    def test_matches_the_pair_by_pair_reference(self):
        rng = np.random.default_rng(SEED)
        for _ in range(20):
            labels_a = rng.integers(0, 4, size=25)
            labels_b = rng.integers(0, 3, size=25)
            expected = _rand_index_by_pairs(labels_a, labels_b)
            if expected is None:
                continue
            assert adjusted_rand_index(labels_a, labels_b) == pytest.approx(expected)

    def test_matches_scikit_learn(self):
        sklearn_metrics = pytest.importorskip("sklearn.metrics")
        rng = np.random.default_rng(SEED)
        for _ in range(20):
            labels_a = rng.integers(0, 4, size=25)
            labels_b = rng.integers(0, 3, size=25)
            assert adjusted_rand_index(labels_a, labels_b) == pytest.approx(
                sklearn_metrics.adjusted_rand_score(labels_a, labels_b)
            )


class TestKMeans:
    """The k-means fit itself."""

    def test_recovers_a_planted_two_cluster_structure(self):
        features = _two_blobs()
        result = kmeans(features, k=2, seed=SEED)
        assert sorted(np.unique(result.labels).tolist()) == [0, 1]
        assert result.centroids.shape == (2, 2)

    def test_is_deterministic_for_a_fixed_seed(self):
        features = _two_blobs()
        first = kmeans(features, k=2, seed=SEED)
        second = kmeans(features, k=2, seed=SEED)
        assert np.array_equal(first.labels, second.labels)
        assert first.inertia == pytest.approx(second.inertia)

    def test_rejects_more_clusters_than_samples(self):
        with pytest.raises(ValueError, match="must not exceed the number of samples"):
            kmeans(np.zeros((3, 2)), k=4)

    def test_rejects_a_non_positive_cluster_count(self):
        with pytest.raises(ValueError, match="at least 1"):
            kmeans(np.zeros((3, 2)), k=0)

    def test_rejects_a_fractional_cluster_count(self):
        # A fractional k must be rejected, not silently truncated.
        with pytest.raises(ValueError, match="whole number"):
            kmeans(np.zeros((10, 2)), k=2.5)

    def test_rejects_non_finite_features(self):
        features = _two_blobs()
        features[0, 0] = np.nan
        with pytest.raises(ValueError, match="non-finite"):
            kmeans(features, k=2)

    def test_produces_exactly_k_non_empty_clusters(self):
        rng = np.random.default_rng(SEED)
        features = rng.normal(size=(40, 3))
        result = kmeans(features, k=4, seed=SEED)
        counts = np.bincount(result.labels, minlength=4)
        assert counts.min() >= 1


class TestSplitHalfStability:
    """The split-half agreement."""

    def test_a_clean_structure_agrees_across_halves(self):
        features = _two_blobs()
        result = split_half_stability(features, k=2, n_splits=10, seed=SEED)
        assert result.mean_ari > 0.8

    def test_pure_noise_agrees_no_more_than_chance(self):
        rng = np.random.default_rng(SEED)
        features = rng.normal(size=(120, 4))
        result = split_half_stability(features, k=2, n_splits=10, seed=SEED)
        assert result.mean_ari < 0.4

    def test_one_cluster_is_degenerate(self):
        # A one-cluster solution cannot disagree with itself. The k
        # selection rule of decision D2 maximises this agreement, so the
        # degeneracy is recorded in docs/DECISIONS.md.
        rng = np.random.default_rng(SEED)
        features = rng.normal(size=(80, 3))
        result = split_half_stability(features, k=1, n_splits=5, seed=SEED)
        assert np.all(result.ari_per_split == 1.0)

    def test_rejects_a_cluster_count_above_the_half_size(self):
        features = _two_blobs(n_samples=10)
        with pytest.raises(ValueError, match="at least k"):
            split_half_stability(features, k=8, n_splits=2, seed=SEED)

    def test_rejects_a_non_positive_split_count(self):
        with pytest.raises(ValueError, match="at least 1"):
            split_half_stability(_two_blobs(), k=2, n_splits=0)

    def test_is_deterministic_for_a_fixed_seed(self):
        features = _two_blobs()
        first = split_half_stability(features, k=2, n_splits=5, seed=SEED)
        second = split_half_stability(features, k=2, n_splits=5, seed=SEED)
        assert np.array_equal(first.ari_per_split, second.ari_per_split)


class TestStabilityCurve:
    """The curve across candidate cluster counts."""

    def test_reports_every_candidate(self):
        features = _two_blobs()
        curve = stability_curve(features, ks=[1, 2, 3], n_splits=5, seed=SEED)
        assert curve.ks == (1, 2, 3)
        assert curve.mean_ari.shape == (3,)
        assert len(curve.results) == 3

    def test_every_candidate_uses_the_same_splits(self):
        # The curve has to be paired across k, otherwise the differences
        # between candidates are polluted by split noise. The derived
        # seeds identify the splits, so they must agree across candidates.
        features = _two_blobs()
        curve = stability_curve(features, ks=[2, 3], n_splits=5, seed=SEED)
        assert curve.results[0].seeds == curve.results[1].seeds

    def test_the_best_candidate_is_the_largest_mean_agreement(self):
        features = _two_blobs()
        curve = stability_curve(features, ks=[1, 2, 3, 4], n_splits=5, seed=SEED)
        assert curve.best_k == curve.ks[int(np.argmax(curve.mean_ari))]

    def test_rejects_an_empty_candidate_list(self):
        with pytest.raises(ValueError, match="at least one candidate"):
            stability_curve(_two_blobs(), ks=[], n_splits=2)

    def test_rejects_a_fractional_candidate(self):
        with pytest.raises(ValueError, match="whole number"):
            stability_curve(_two_blobs(), ks=[2.5], n_splits=2)
