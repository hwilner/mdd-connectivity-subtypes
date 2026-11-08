"""Tests for the synthetic staging benchmark.

The benchmark is the end-to-end check of the analysis chain, so its own
output is verified here: the report must carry its synthetic provenance,
the chain must recover the planted effect, and the committed report must
still reproduce.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent


def _load_benchmark_module():
    """Import the benchmark script, which lives outside the package.

    Returns:
        The imported module.
    """
    path = REPOSITORY_ROOT / "scripts" / "run_synthetic_benchmark.py"
    spec = importlib.util.spec_from_file_location("run_synthetic_benchmark", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def report():
    """Return a freshly built staging report."""
    return _load_benchmark_module().build_report()


class TestStagingReport:
    """The shape and the content of the staging report."""

    def test_carries_its_synthetic_provenance(self, report):
        assert report["provenance"]["synthetic"] is True
        assert report["provenance"]["provenance_source"] == "SYNTHETIC_GENERATOR"
        assert "NOT a scientific result" in report["provenance"]["note"]

    def test_records_the_pipeline_configuration(self, report):
        assert report["dataset"]["n_subjects"] > 0
        assert report["dataset"]["n_controls"] > 0
        assert report["dataset"]["n_patients"] > 0
        assert report["stability_curve"]["n_splits"] > 0

    def test_recovers_the_planted_shift(self, report):
        recovery = report["recovery_diagnostic"]
        assert recovery["max_absolute_error"] < 0.25

    def test_the_planted_shift_is_larger_than_the_background(self, report):
        recovery = report["recovery_diagnostic"]
        assert recovery["mean_abs_z_shifted"] > recovery["mean_abs_z_unshifted"]

    def test_one_cluster_is_degenerate(self, report):
        # The k-selection rule of decision D2 maximises this agreement, so
        # the curve always peaks at k = 1. See docs/DECISIONS.md.
        curve = report["stability_curve"]
        assert curve["mean_ari"][0] == pytest.approx(1.0)
        assert curve["best_k"] == 1

    def test_lists_the_known_limitations(self, report):
        assert report["known_limitations"]


class TestCommittedReport:
    """The committed report has to keep reproducing."""

    def test_the_committed_report_exists(self):
        path = REPOSITORY_ROOT / "reports" / "synthetic" / "staging_summary.json"
        assert path.exists()

    def test_the_committed_report_reproduces(self):
        result = subprocess.run(
            [sys.executable, str(REPOSITORY_ROOT / "scripts" / "run_synthetic_benchmark.py"), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stdout + result.stderr

    def test_a_tampered_report_is_detected(self, tmp_path):
        # The check has to be able to fail, otherwise it is decoration.
        path = tmp_path / "staging_summary.json"
        original = json.loads(
            (REPOSITORY_ROOT / "reports" / "synthetic" / "staging_summary.json").read_text(
                encoding="utf-8"
            )
        )
        original["stability_curve"]["mean_ari"][2] = 0.999
        path.write_text(json.dumps(original, indent=2), encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                str(REPOSITORY_ROOT / "scripts" / "run_synthetic_benchmark.py"),
                "--check",
                "--output",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 1
        assert "does not reproduce" in result.stderr
