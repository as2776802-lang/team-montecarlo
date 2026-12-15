# Monte Carlo π and d-Ball Volume with MPI (SCX61 Capstone)

Estimating π (and the volume of a d-dimensional ball) with Monte Carlo sampling, serial vs. MPI-distributed.

## Team
| Name | GitHub |
|---|---|
| amr elsayed abdelhakim ibrahim | as2776802-lang |

## Demo
Video: _(add link here)_

## Problem
Estimate π by sampling random points in the unit square and counting how many fall inside the quarter circle. π ≈ 4 × hits / samples. The work is embarrassingly parallel, so it is a good fit for MPI.

## Architecture
- `src/serial/serial_pi.py`: single-process baseline.
- `src/distributed/mpi_pi.py`: each rank samples its share of points (remainder spread over the first ranks), then `MPI.Reduce` sums the hits on rank 0.
- `src/distributed/mc.py`: shared sampling helper.
- `tests/test_correctness.py`: runs serial and MPI and compares hit counts.
- `benchmarks/run_benchmarks.sh`: runs 1, 2, 4, 6 workers, 3 runs each, writes `benchmarks/results.csv` and `docs/speedup.png`.

## Quick start
```
docker compose up -d --build
docker compose exec mpi python3 src/serial/serial_pi.py --samples 1000000
docker compose exec mpi mpirun --oversubscribe -np 4 python3 src/distributed/mpi_pi.py --samples 1000000
docker compose exec mpi python3 tests/test_correctness.py
docker compose exec mpi bash benchmarks/run_benchmarks.sh
docker compose down
```

## Results
Measured on a laptop with 4 physical cores / 8 logical processors (Task Manager), Docker on Windows, 50M samples.

| Workers | Run 1 (s) | Run 2 (s) | Run 3 (s) | Median (s) | Speedup | Efficiency |
|---|---|---|---|---|---|---|
| 1 | 0.9335 | 0.9578 | 0.9540 | 0.9540 | 1.00 | 1.00 |
| 2 | 0.7788 | 0.7123 | 0.7296 | 0.7296 | 1.31 | 0.65 |
| 4 | 0.6642 | 0.6703 | 0.7058 | 0.6703 | 1.42 | 0.36 |
| 6 | 0.6961 | 0.7150 | 0.7714 | 0.7150 | 1.33 | 0.22 |

![speedup](docs/speedup.png)

Speedup is far below ideal and stops improving at 4 workers. We checked that this is not a small-problem effect: with 200M samples, 1 worker took 3.60 s and 4 workers took 2.56 s (speedup about 1.40), the same as with 50M. So fixed startup cost is not the main cause. We did not isolate the exact cause. Plausible explanations (not verified): hyperthreading (only 4 physical cores), laptop CPU frequency throttling under multi-core load, and Docker-on-Windows VM overhead.

## Correctness
`tests/test_correctness.py` runs serial and MPI with the same total samples and compares hit counts:
- dim=2, n=1000003: serial hits=785459, MPI hits=785459 → PASS
- dim=3, n=500001: serial hits=261922, MPI hits=261922 → PASS

## What broke and how we fixed it
_(Write only real problems you hit. Example: uploading the folder through the GitHub web page flattened the folders, so we re-copied the project through GitHub Desktop and fixed the structure. Add real code/runtime bugs here if you hit any.)_

## Limitations
- Speedup is limited (about 1.4× at 4 workers) on our hardware.
- Results come from one machine under Docker on Windows.
- Estimates are statistical; error shrinks roughly as 1/√n.

## Our extension
`--dim d` estimates the volume of a d-dimensional unit ball (not only π). Example: `--dim 3` gives about 4.19 (exact 4.18879).

## Tech stack
Python 3.11, mpi4py==4.0.1, numpy==2.1.3, matplotlib==3.9.2, Docker, Open MPI.

## Acknowledgments
Course instructor and TAs. AI assistance (Claude) was used for code scaffolding, debugging guidance and README drafting.
