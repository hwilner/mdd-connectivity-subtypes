"""Shared input validation for the :mod:`mdd_subtypes` utilities.

Every public function in the package validates its inputs and raises
``ValueError`` with an actionable message when an input cannot be used. The
failure mode this package is written to avoid is an input that is silently
mis-handled while still producing a well-formed number: a NaN that flows
into a mean, a cluster count that is truncated instead of rejected, or a
degenerate feature whose deviation score divides by zero.

The helpers here are private to the package; they are not part of the
public API and may change without notice.
"""

from __future__ import annotations

import numpy as np

__all__ = [
    "check_feature_matrix",
    "check_labels",
    "require_int",
]


def require_int(value: object, name: str) -> int:
    """Return ``value`` as an ``int``, rejecting values that are not whole.

    A float such as ``2.5`` is rejected rather than truncated to ``2``,
    because a truncated cluster count silently analyses a different
    question from the one the caller asked.

    Args:
        value: The value to convert.
        name: The argument name, used in the error message.

    Returns:
        ``value`` as a Python ``int``.

    Raises:
        ValueError: If ``value`` is not an integer, or is a float with a
            fractional part.
    """
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer, got a bool")
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        if not float(value).is_integer():
            raise ValueError(f"{name} must be a whole number, got {value!r}")
        return int(value)
    raise ValueError(f"{name} must be an integer, got {type(value).__name__}")


def check_feature_matrix(values: object, name: str) -> np.ndarray:
    """Return ``values`` as a finite two-dimensional float array.

    Args:
        values: The array to validate.
        name: The argument name, used in the error message.

    Returns:
        ``values`` converted to a ``float`` array of shape
        ``(n_samples, n_features)``.

    Raises:
        ValueError: If ``values`` is not numeric, is not two-dimensional,
            has no samples or no features, or contains a non-finite value.
    """
    try:
        array = np.asarray(values, dtype=float)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must be a numeric array: {error}") from error
    if array.ndim != 2:
        raise ValueError(
            f"{name} must be two-dimensional, got {array.ndim} dimension(s) "
            f"with shape {array.shape}"
        )
    if array.shape[0] == 0:
        raise ValueError(f"{name} must contain at least one sample, got shape {array.shape}")
    if array.shape[1] == 0:
        raise ValueError(f"{name} must contain at least one feature, got shape {array.shape}")
    if not np.isfinite(array).all():
        n_bad = int((~np.isfinite(array)).sum())
        raise ValueError(
            f"{name} contains {n_bad} non-finite value(s); impute or drop them "
            "before calling this function"
        )
    return array


def check_labels(labels: object, name: str) -> np.ndarray:
    """Return ``labels`` as a non-empty one-dimensional array.

    Args:
        labels: The labelling to validate.
        name: The argument name, used in the error message.

    Returns:
        ``labels`` converted to a one-dimensional array.

    Raises:
        ValueError: If ``labels`` is ragged, not one-dimensional, or empty.
    """
    try:
        array = np.asarray(labels)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{name} must be a flat sequence of labels: {error}") from error
    if array.ndim != 1:
        raise ValueError(
            f"{name} must be one-dimensional, got {array.ndim} dimension(s) "
            f"with shape {array.shape}"
        )
    if array.shape[0] == 0:
        raise ValueError(f"{name} must contain at least one label, got an empty array")
    return array
