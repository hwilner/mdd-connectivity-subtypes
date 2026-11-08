"""Split-half stability machinery for subtype-model selection.

This module implements decision D2 (Option A) of ``docs/METHODS.md``: split
the training data into two independent halves, cluster each half on its
own, and score the agreement between the two solutions with the adjusted
Rand index (ARI).

The agreement is computed over all subjects at once. Each half-solution is
fitted on its own half only, and then every subject - including the
subjects that half never saw - is projected onto that solution's
centroids. The two resulting labellings cover the same subjects, so the
ARI between them is well defined and measures how much the two halves
disagree about the grouping.

Two properties of this definition are worth stating explicitly, because
both are easy to get wrong downstream:

* **k = 1 is degenerate.** A one-cluster solution assigns every subject to
  the same cluster regardless of which half it came from, so the agreement
  is exactly 1.0 for every split. The k-selection rule in D2 maximises
  this agreement, so the rule as written always selects ``k = 1``. The
  degeneracy is recorded as an open owner decision in ``docs/DECISIONS.md``
  (D-002); this module reports the whole curve so that the choice is made
  with the numbers in front of the reader rather than by an argument about
  the definition.
* **The agreement is a property of the split, not of the data alone.**
  :func:`stability_curve` reuses the same splits for every candidate ``k``
  so that the curve is paired across ``k`` and the comparison is not
  polluted by split noise.

Nothing in this module reads the data use agreement protected
REST-meta-MDD Phase II derivatives, and nothing in it produces a
scientific result on its own.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ._validation import check_feature_matrix, check_labels, require_int

__all__ = [
    "KMeansResult",
    "SplitHalfResult",
    "StabilityCurve",
    "adjusted_rand_index",
    "kmeans",
    "split_half_stability",
    "stability_curve",
]


@dataclass(frozen=True)
class KMeansResult:
    """The outcome of one k-means fit.

    Attributes:
        labels: The cluster index in ``[0, k)`` of each input sample.
        centroids: The cluster centroids, one row per cluster.
        inertia: The summed squared distance of the samples to the
            centroid they were assigned to.
        n_iter: The number of Lloyd iterations that were run.
    """

    labels: np.ndarray
    centroids: np.ndarray
    inertia: float
    n_iter: int


@dataclass(frozen=True)
class SplitHalfResult:
    """The split-half agreement of one clustering solution.

    Attributes:
        k: The number of clusters the solutions were fitted with.
        ari_per_split: The adjusted Rand index of each split.
        mean_ari: The mean of ``ari_per_split``.
        sd_ari: The sample standard deviation of ``ari_per_split``.
        min_ari: The smallest value in ``ari_per_split``.
        n_splits: The number of splits that were run.
        seeds: The seed of each split, in the order the splits were run.
    """

    k: int
    ari_per_split: np.ndarray
    mean_ari: float
    sd_ari: float
    min_ari: float
    n_splits: int
    seeds: tuple[int, ...]


@dataclass(frozen=True)
class StabilityCurve:
    """The split-half agreement for each candidate number of clusters.

    Attributes:
        ks: The candidate cluster counts, in the order they were requested.
        mean_ari: The mean agreement of each candidate.
        sd_ari: The sample standard deviation of each candidate.
        best_k: The candidate with the largest mean agreement.
        results: The full :class:`SplitHalfResult` of each candidate.
    """

    ks: tuple[int, ...]
    mean_ari: np.ndarray
    sd_ari: np.ndarray
    best_k: int
    results: tuple[SplitHalfResult, ...]


def _comb2(counts: np.ndarray) -> np.ndarray:
    """Return ``C(n, 2) = n * (n - 1) / 2`` for every entry of ``counts``."""
    values = np.asarray(counts, dtype=float)
    return values * (values - 1.0) / 2.0


def adjusted_rand_index(labels_a: object, labels_b: object) -> float:
    """Compute the adjusted Rand index between two labellings.

    The adjusted Rand index is the Rand index corrected for the agreement
    that two independent labellings of the same subjects would reach by
    chance (Hubert and Arabie, 1985).

    Args:
        labels_a: The first labelling, a one-dimensional sequence with one
            cluster label per subject.
        labels_b: The second labelling, with the same number of entries as
            ``labels_a``.

    Returns:
        The adjusted Rand index, a float in ``[-1, 1]``. It is 1.0 for
        identical labellings, 0.0 for labellings that agree no more than
        chance, and negative when the labellings agree less than chance.

    Raises:
        ValueError: If either labelling is not one-dimensional, if either
            is empty, or if the two labellings have different lengths.
    """
    first = check_labels(labels_a, "labels_a")
    second = check_labels(labels_b, "labels_b")
    if first.shape[0] != second.shape[0]:
        raise ValueError(
            "labels_a and labels_b must have the same length, got "
            f"{first.shape[0]} and {second.shape[0]}"
        )
    n_samples = first.shape[0]
    if n_samples < 2:
        # A single subject admits exactly one partition, so the two
        # labellings cannot disagree.
        return 1.0
    _, first_codes = np.unique(first, return_inverse=True)
    _, second_codes = np.unique(second, return_inverse=True)
    n_first = int(first_codes.max()) + 1
    n_second = int(second_codes.max()) + 1
    contingency = np.zeros((n_first, n_second), dtype=np.int64)
    np.add.at(contingency, (first_codes, second_codes), 1)
    sum_cells = float(_comb2(contingency).sum())
    sum_rows = float(_comb2(contingency.sum(axis=1)).sum())
    sum_columns = float(_comb2(contingency.sum(axis=0)).sum())
    n_pairs = n_samples * (n_samples - 1) / 2.0
    expected = sum_rows * sum_columns / n_pairs
    maximum = 0.5 * (sum_rows + sum_columns)
    denominator = maximum - expected
    if denominator == 0.0:
        # Both labellings are degenerate in the same way: one cluster, or
        # every subject in its own cluster. They induce the same partition,
        # so the agreement is perfect.
        return 1.0
    return (sum_cells - expected) / denominator


def _assign_to_centroids(
    features: np.ndarray, centroids: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Return the nearest-centroid labels and squared distances.

    Args:
        features: A two-dimensional array of shape ``(n_samples,
            n_features)``.
        centroids: A two-dimensional array of shape ``(k, n_features)``.

    Returns:
        A tuple of the cluster index of each sample and its squared
        distance to that centroid.
    """
    sample_norm = np.einsum("ij,ij->i", features, features)[:, None]
    centroid_norm = np.einsum("ij,ij->i", centroids, centroids)[None, :]
    distances = sample_norm - 2.0 * (features @ centroids.T) + centroid_norm
    # The expanded form can go slightly negative through rounding.
    np.maximum(distances, 0.0, out=distances)
    labels = np.argmin(distances, axis=1)
    return labels, distances[np.arange(features.shape[0]), labels]


def _kmeans_plus_plus(
    features: np.ndarray, k: int, rng: np.random.Generator
) -> np.ndarray:
    """Initialise ``k`` centroids with the k-means++ rule.

    Args:
        features: A two-dimensional array of shape ``(n_samples,
            n_features)``.
        k: The number of centroids to initialise.
        rng: The random generator to draw from.

    Returns:
        An array of shape ``(k, n_features)`` holding the initial
        centroids.
    """
    n_samples = features.shape[0]
    centroids = np.empty((k, features.shape[1]), dtype=float)
    centroids[0] = features[rng.integers(n_samples)]
    offsets = features - centroids[0]
    closest = np.einsum("ij,ij->i", offsets, offsets)
    for index in range(1, k):
        total = float(closest.sum())
        if total <= 0.0:
            # Every remaining point coincides with a chosen centroid, so
            # there is no distance left to weight by. Draw an arbitrary
            # point to keep k distinct centroid positions.
            centroids[index] = features[rng.integers(n_samples)]
        else:
            probabilities = closest / total
            centroids[index] = features[rng.choice(n_samples, p=probabilities)]
        offsets = features - centroids[index]
        closest = np.minimum(closest, np.einsum("ij,ij->i", offsets, offsets))
    return centroids


def _reassign_empty_clusters(
    labels: np.ndarray,
    distances: np.ndarray,
    counts: np.ndarray,
    empty: np.ndarray,
) -> np.ndarray:
    """Move points into the clusters that came out empty.

    A donor point is only taken from a cluster that holds more than one
    member, so the repair can never leave another cluster empty.

    Args:
        labels: The cluster index of each sample.
        distances: The squared distance of each sample to its centroid.
        counts: The number of members of each cluster.
        empty: The indices of the clusters with no members.

    Returns:
        The updated cluster index of each sample.
    """
    updated = labels.copy()
    updated_counts = counts.copy()
    order = np.argsort(distances)[::-1]
    for cluster in empty:
        donor = -1
        for candidate in order:
            if updated_counts[updated[candidate]] > 1:
                donor = int(candidate)
                break
        if donor < 0:
            # Every cluster holds exactly one sample, so nothing can be
            # moved without emptying another cluster.
            break
        updated_counts[updated[donor]] -= 1
        updated_counts[cluster] += 1
        updated[donor] = cluster
    return updated


def _fit_lloyd(
    features: np.ndarray,
    k: int,
    centroids: np.ndarray,
    max_iter: int,
    tol: float,
) -> tuple[np.ndarray, np.ndarray, float, int]:
    """Run Lloyd's algorithm from a given initialisation.

    Args:
        features: A two-dimensional array of shape ``(n_samples,
            n_features)``.
        k: The number of clusters.
        centroids: The initial centroids, of shape ``(k, n_features)``.
        max_iter: The maximum number of iterations to run.
        tol: The largest centroid movement that still counts as
            convergence.

    Returns:
        A tuple of the final centroids, the final labels, the inertia and
        the number of iterations that were run.
    """
    n_iter = 0
    for n_iter in range(1, max_iter + 1):
        labels, distances = _assign_to_centroids(features, centroids)
        counts = np.bincount(labels, minlength=k)
        empty = np.flatnonzero(counts == 0)
        if empty.size:
            labels = _reassign_empty_clusters(labels, distances, counts, empty)
            # The repair moved members between clusters, so the counts have
            # to be recomputed before the centroids are averaged.
            counts = np.bincount(labels, minlength=k)
        sums = np.zeros((k, features.shape[1]), dtype=float)
        np.add.at(sums, labels, features)
        new_centroids = centroids.copy()
        populated = counts > 0
        new_centroids[populated] = sums[populated] / counts[populated, None]
        shift = float(np.max(np.abs(new_centroids - centroids)))
        centroids = new_centroids
        if shift <= tol:
            break
    labels, distances = _assign_to_centroids(features, centroids)
    return centroids, labels, float(distances.sum()), n_iter


def kmeans(
    features: object,
    k: int,
    n_init: int = 10,
    max_iter: int = 300,
    tol: float = 1e-8,
    seed: int = 0,
) -> KMeansResult:
    """Fit k-means clustering by Lloyd's algorithm with k-means++ seeding.

    Args:
        features: A two-dimensional array of shape ``(n_samples,
            n_features)``.
        k: The number of clusters. Must not exceed the number of samples.
        n_init: The number of restarts; the fit with the smallest inertia
            is kept.
        max_iter: The maximum number of Lloyd iterations per restart.
        tol: The largest centroid movement that still counts as
            convergence.
        seed: The seed of the random stream. The same seed gives the same
            fit.

    Returns:
        A :class:`KMeansResult` holding the labels, the centroids, the
        inertia and the number of iterations of the kept fit.

    Raises:
        ValueError: If ``features`` is not a finite two-dimensional array,
            if ``k`` is not a whole number of at least 1 or exceeds the
            number of samples, or if ``n_init`` is not at least 1.
    """
    matrix = check_feature_matrix(features, "features")
    n_samples = matrix.shape[0]
    n_clusters = require_int(k, "k")
    n_restarts = require_int(n_init, "n_init")
    if n_clusters < 1:
        raise ValueError(f"k must be at least 1, got {n_clusters}")
    if n_clusters > n_samples:
        raise ValueError(
            f"k must not exceed the number of samples ({n_samples}), got {n_clusters}"
        )
    if n_restarts < 1:
        raise ValueError(f"n_init must be at least 1, got {n_restarts}")
    best: KMeansResult | None = None
    for restart in range(n_restarts):
        rng = np.random.default_rng([seed & 0xFFFFFFFF, restart])
        centroids = _kmeans_plus_plus(matrix, n_clusters, rng)
        centroids, labels, inertia, n_iter = _fit_lloyd(
            matrix, n_clusters, centroids, max_iter, tol
        )
        if best is None or inertia < best.inertia:
            best = KMeansResult(
                labels=labels.copy(),
                centroids=centroids.copy(),
                inertia=inertia,
                n_iter=n_iter,
            )
    assert best is not None
    return best


def _derive_seed(seed: int, *parts: int) -> int:
    """Return an unsigned 32-bit seed for a derived random stream.

    The master seed and the extra labels select an independent stream, so
    that changing one stage of the pipeline cannot silently change the
    random draws of another stage.

    Args:
        seed: The master seed.
        parts: The labels that distinguish the derived stream.

    Returns:
        The derived seed, as an integer in ``[0, 2**32)``.
    """
    entropy = [require_int(seed, "seed") & 0xFFFFFFFF]
    entropy.extend(int(part) & 0xFFFFFFFF for part in parts)
    return int(np.random.SeedSequence(entropy).generate_state(1, dtype=np.uint32)[0])


def _make_splits(
    n_samples: int, n_splits: int, seed: int
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Return ``n_splits`` disjoint half-splits of the sample indices.

    Args:
        n_samples: The number of samples to split.
        n_splits: The number of splits to produce.
        seed: The seed of the random stream.

    Returns:
        A list of ``(first_half, second_half)`` index arrays.
    """
    rng = np.random.default_rng(seed & 0xFFFFFFFF)
    half = n_samples // 2
    splits = []
    for _ in range(n_splits):
        permutation = rng.permutation(n_samples)
        splits.append((permutation[:half], permutation[half:]))
    return splits


def split_half_stability(
    features: object,
    k: int,
    n_splits: int = 10,
    seed: int = 0,
    splits: list[tuple[np.ndarray, np.ndarray]] | None = None,
) -> SplitHalfResult:
    """Score the agreement between two independently fitted half-solutions.

    Each split halves the sample at random. The two halves are clustered
    separately, and every subject is then projected onto each half's
    centroids, so the two labellings cover the same subjects and their
    adjusted Rand index is well defined.

    Args:
        features: A two-dimensional array of shape ``(n_samples,
            n_features)``.
        k: The number of clusters each half is fitted with.
        n_splits: The number of splits to run.
        seed: The seed of the random stream. The same seed gives the same
            splits.
        splits: Optional pre-computed ``(first_half, second_half)`` index
            pairs, as produced by :func:`stability_curve`, so that every
            candidate ``k`` is evaluated on the same splits.

    Returns:
        A :class:`SplitHalfResult` holding the per-split agreement and its
        summary statistics.

    Raises:
        ValueError: If ``features`` is not a finite two-dimensional array,
            if ``k`` is not a whole number of at least 1, if ``n_splits`` is
            not at least 1, or if a half holds fewer than ``k`` samples.
    """
    matrix = check_feature_matrix(features, "features")
    n_samples = matrix.shape[0]
    n_clusters = require_int(k, "k")
    n_repeats = require_int(n_splits, "n_splits")
    if n_clusters < 1:
        raise ValueError(f"k must be at least 1, got {n_clusters}")
    if n_repeats < 1:
        raise ValueError(f"n_splits must be at least 1, got {n_repeats}")
    if splits is None:
        chosen = _make_splits(n_samples, n_repeats, seed)
    else:
        chosen = [(np.asarray(first), np.asarray(second)) for first, second in splits]
        n_repeats = len(chosen)
    scores = np.empty(n_repeats, dtype=float)
    seeds: list[int] = []
    for index, (first, second) in enumerate(chosen):
        if first.size < n_clusters or second.size < n_clusters:
            raise ValueError(
                f"each half must hold at least k = {n_clusters} samples, got "
                f"{first.size} and {second.size}"
            )
        seed_first = _derive_seed(seed, index, 0)
        seed_second = _derive_seed(seed, index, 1)
        seeds.append(seed_first)
        fit_first = kmeans(matrix[first], n_clusters, seed=seed_first)
        fit_second = kmeans(matrix[second], n_clusters, seed=seed_second)
        labels_first = _assign_to_centroids(matrix, fit_first.centroids)[0]
        labels_second = _assign_to_centroids(matrix, fit_second.centroids)[0]
        scores[index] = adjusted_rand_index(labels_first, labels_second)
    return SplitHalfResult(
        k=n_clusters,
        ari_per_split=scores,
        mean_ari=float(scores.mean()),
        sd_ari=float(scores.std(ddof=1)) if scores.size > 1 else 0.0,
        min_ari=float(scores.min()),
        n_splits=n_repeats,
        seeds=tuple(seeds),
    )


def stability_curve(
    features: object,
    ks: object,
    n_splits: int = 10,
    seed: int = 0,
) -> StabilityCurve:
    """Compute the split-half agreement for each candidate cluster count.

    Every candidate ``k`` is evaluated on the same splits, so the curve is
    paired across ``k`` and the differences between candidates are not
    polluted by split noise.

    Args:
        features: A two-dimensional array of shape ``(n_samples,
            n_features)``.
        ks: The candidate cluster counts.
        n_splits: The number of splits to run for each candidate.
        seed: The seed of the random stream.

    Returns:
        A :class:`StabilityCurve` holding the agreement of each candidate
        and the candidate with the largest mean agreement.

    Raises:
        ValueError: If ``features`` is not a finite two-dimensional array,
            if ``ks`` is empty or holds a value that is not a whole number
            of at least 1, or if ``n_splits`` is not at least 1.
    """
    matrix = check_feature_matrix(features, "features")
    candidates = tuple(require_int(k, "k") for k in ks)
    if not candidates:
        raise ValueError("ks must contain at least one candidate")
    if any(candidate < 1 for candidate in candidates):
        raise ValueError(f"every candidate k must be at least 1, got {candidates}")
    n_repeats = require_int(n_splits, "n_splits")
    if n_repeats < 1:
        raise ValueError(f"n_splits must be at least 1, got {n_repeats}")
    splits = _make_splits(matrix.shape[0], n_repeats, seed)
    results = tuple(
        split_half_stability(matrix, candidate, n_splits=n_repeats, seed=seed, splits=splits)
        for candidate in candidates
    )
    means = np.array([result.mean_ari for result in results], dtype=float)
    deviations = np.array([result.sd_ari for result in results], dtype=float)
    best = int(candidates[int(np.argmax(means))])
    return StabilityCurve(
        ks=candidates,
        mean_ari=means,
        sd_ari=deviations,
        best_k=best,
        results=results,
    )
