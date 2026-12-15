#!/usr/bin/env bash
# 1, 2, 4, 6 workers x 3 runs -> benchmarks/results.csv (median, speedup, efficiency)
set -euo pipefail
cd "$(dirname "$0")/.."
SAMPLES="${1:-50000000}"
MPI_RUN="${MPI_RUN:-mpirun --oversubscribe}"
python3 benchmarks/bench.py "$SAMPLES" "$MPI_RUN"
python3 docs/plot_speedup.py
