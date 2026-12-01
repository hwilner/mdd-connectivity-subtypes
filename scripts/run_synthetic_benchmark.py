#!/usr/bin/env python3
"""Run the synthetic staging benchmark for the MDD connectivity subtypes.

The script exercises the whole analysis chain end to end on synthetic data:
it generates a multi-site stand-in for the REST-meta-MDD Phase II
derivatives, fits the control-only normative reference, scores every
subject's deviation, and computes the split-half stability curve that
decision D2 uses to choose the number of subtypes.

The output is a **software staging report**, not a scientific result. It
contains no real subject data, it says so in its own provenance block, and
none of the numbers in it may be quoted as a finding about depression. Its
purpose is to prove that the machinery runs, that it recovers a planted
effect of known size, and that the committed report still reproduces.

Usage:

    python scripts/run_synthetic_benchmark.py
    python scripts/run_synthetic_benchmark.py --check
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

from mdd_subtypes.normative import (  # noqa: E402  (path set above)
    deviation_scores,
    extrapolation_mask,
    fit_normative_reference,
)
from mdd_subtypes.stability import stability_curve  # noqa: E402
from mdd_subtypes.synthetic import (  # noqa: E402
    DEFAULT_MASTER_SEED,
    simulate_multisite,
)

#: The committed staging report.
DEFAULT_OUTPUT = REPOSITORY_ROOT / "reports" / "synthetic" / "staging_summary.json"

#: The candidate cluster counts of the stability curve.
CANDIDATE_K = (1, 2, 3, 4, 5)

#: The number of decimal places the report keeps, so that the report does
#: not depend on the last bits of a floating point computation.
DECIMALS = 6


def _round(value: Any) -> Any:
    """Return ``value`` with every float rounded for stable comparison.

    Args:
        value: A JSON-compatible value.

    Returns:
        The same value with all floats rounded to ``DECIMALS`` places.
    """
    if isinstance(value, float):
        return round(value, DECIMALS)
    if isinstance(value, (np.floating,)):
        return round(float(value), DECIMALS)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, dict):
        return {key: _round(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_round(item) for item in value]
    return value


def build_report(seed: int = DEFAULT_MASTER_SEED) -> dict:
    """Run the staging pipeline and return the report it produced.

    Args:
        seed: The master seed of the generator.

    Returns:
        The report, as a JSON-compatible dictionary.
    """
    dataset = simulate_multisite(seed=seed)
    controls = dataset.diagnosis == 0
    patients = dataset.diagnosis == 1
    reference = fit_normative_reference(
        dataset.features[controls],
        dataset.covariates[controls],
        feature_names=[f"fc_{index:03d}" for index in range(dataset.features.shape[1])],
    )
    scores = deviation_scores(dataset.features, dataset.covariates, reference)
    extrapolated = extrapolation_mask(dataset.covariates, reference)
    curve = stability_curve(scores[patients], ks=CANDIDATE_K, n_splits=10, seed=seed)
    shifted = dataset.shifted_features
    unshifted = np.setdiff1d(
        np.arange(dataset.features.shape[1]), shifted, assume_unique=False
    )
    observed_z = scores[patients][:, shifted].mean(axis=0)
    expected_z = dataset.shift_direction * dataset.shift_magnitude / reference.residual_sd[shifted]
    recovery = {
        "shifted_features": [int(index) for index in shifted],
        "observed_mean_z": [float(value) for value in observed_z],
        "expected_mean_z": [float(value) for value in expected_z],
        "max_absolute_error": float(np.max(np.abs(observed_z - expected_z))),
        "mean_abs_z_shifted": float(np.mean(np.abs(scores[patients][:, shifted]))),
        "mean_abs_z_unshifted": float(np.mean(np.abs(scores[patients][:, unshifted]))),
    }
    report = {
        "provenance": {
            "synthetic": True,
            "provenance_source": "SYNTHETIC_GENERATOR",
            "generator": "mdd_subtypes.synthetic.simulate_multisite",
            "master_seed": seed,
            "note": (
                "Software staging output on synthetic data. NOT a scientific "
                "result: no real subject data were used and nothing here may "
                "be quoted as a finding about depression."
            ),
        },
        "dataset": {
            "n_subjects": int(dataset.features.shape[0]),
            "n_features": int(dataset.features.shape[1]),
            "n_controls": int(controls.sum()),
            "n_patients": int(patients.sum()),
            "n_sites": int(np.unique(dataset.site).size),
            "n_shifted_features": int(shifted.size),
        },
        "normative_reference": {
            "n_controls": int(reference.n_controls),
            "n_covariates": len(reference.covariate_names),
            "covariate_names": list(reference.covariate_names),
            "residual_sd_min": float(reference.residual_sd.min()),
            "residual_sd_max": float(reference.residual_sd.max()),
            "n_subjects_outside_the_control_range": int(extrapolated.sum()),
        },
        "stability_curve": {
            "ks": list(curve.ks),
            "mean_ari": [float(value) for value in curve.mean_ari],
            "sd_ari": [float(value) for value in curve.sd_ari],
            "best_k": int(curve.best_k),
            "n_splits": int(curve.results[0].n_splits),
        },
        "recovery_diagnostic": recovery,
        "known_limitations": [
            "The generator plants a site offset on every feature. This "
            "repository does not harmonize: ComBat is the companion "
            "repository's job, in "
            "hwilner/mdd-subtyping-replication-framework. The site offset "
            "therefore stays in the deviation scores and inflates the "
            "residual spread, which is why the stability curve below does "
            "not recover the planted two-subtype structure.",
            "The stability curve peaks at k = 1 for every dataset, because a "
            "one-cluster solution cannot disagree with itself. This is the "
            "degeneracy recorded as D-002 in docs/DECISIONS.md.",
            "Nothing in this report is a finding about depression. The "
            "subjects are synthetic.",
        ],
    }
    return _round(report)


def _compare(expected: Any, actual: Any, path: str, problems: list[str]) -> None:
    """Collect the differences between two JSON-compatible values.

    Args:
        expected: The committed value.
        actual: The freshly computed value.
        path: The path of the value, used in the messages.
        problems: The list the differences are appended to.
    """
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            problems.append(f"{path}: expected an object, got {type(actual).__name__}")
            return
        for key in sorted(set(expected) | set(actual)):
            if key not in expected:
                problems.append(f"{path}.{key}: missing from the committed report")
            elif key not in actual:
                problems.append(f"{path}.{key}: missing from the recomputed report")
            else:
                _compare(expected[key], actual[key], f"{path}.{key}", problems)
        return
    if isinstance(expected, list):
        if not isinstance(actual, list):
            problems.append(f"{path}: expected a list, got {type(actual).__name__}")
            return
        if len(expected) != len(actual):
            problems.append(
                f"{path}: the committed report has {len(expected)} entries, "
                f"the recomputed report has {len(actual)}"
            )
            return
        for index, (left, right) in enumerate(zip(expected, actual)):
            _compare(left, right, f"{path}[{index}]", problems)
        return
    if isinstance(expected, float) or isinstance(actual, float):
        if not math.isclose(float(expected), float(actual), rel_tol=1e-9, abs_tol=1e-9):
            problems.append(
                f"{path}: the committed report has {expected!r}, the "
                f"recomputed report has {actual!r}"
            )
        return
    if expected != actual:
        problems.append(
            f"{path}: the committed report has {expected!r}, the recomputed "
            f"report has {actual!r}"
        )


def main(argv: list[str] | None = None) -> int:
    """Run the staging benchmark, or check the committed report.

    Args:
        argv: The command-line arguments, defaulting to ``sys.argv[1:]``.

    Returns:
        0 when the benchmark ran and, in check mode, when the committed
        report reproduced; 1 otherwise.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="where to write the staging report",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare the recomputed report with the committed one instead of "
        "writing it",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_MASTER_SEED,
        help="the master seed of the generator",
    )
    arguments = parser.parse_args(argv)
    report = build_report(seed=arguments.seed)
    if arguments.check:
        if not arguments.output.exists():
            print(f"FAIL: {arguments.output} does not exist", file=sys.stderr)
            return 1
        committed = json.loads(arguments.output.read_text(encoding="utf-8"))
        problems: list[str] = []
        _compare(committed, report, "report", problems)
        if problems:
            print(f"FAIL: {arguments.output} does not reproduce:", file=sys.stderr)
            for problem in problems:
                print(f"  - {problem}", file=sys.stderr)
            return 1
        print(f"OK: {arguments.output} reproduces")
        return 0
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {arguments.output}")
    print(
        "  stability curve (mean split-half ARI): "
        + ", ".join(
            f"k={k}: {value:.3f}"
            for k, value in zip(report["stability_curve"]["ks"], report["stability_curve"]["mean_ari"])
        )
    )
    print(
        "  recovery diagnostic: max |observed - expected| z = "
        f"{report['recovery_diagnostic']['max_absolute_error']:.3f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
