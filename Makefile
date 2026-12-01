# One-command entry points.
#
# The REST-meta-MDD Phase II data are protected by a data use agreement, so
# every target in this repository runs on synthetic data. `make benchmark`
# is this repository's staging path. The companion repository's `make benchmark`
# is the real-data LOSO run and lives in hwilner/mdd-subtyping-replication-framework.

.PHONY: install test benchmark check-repro

install:
	pip install -e ".[dev]"

test:
	python -m pytest -q

# Run the synthetic staging benchmark and write reports/synthetic/.
benchmark:
	python scripts/run_synthetic_benchmark.py

# Fail if the committed synthetic report no longer reproduces, so the
# numbers in it cannot go stale unnoticed.
check-repro:
	python scripts/run_synthetic_benchmark.py --check
