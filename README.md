# Monte Carlo π and d-ball volume on an MPI cluster: 1.52× faster on 6 workers

## 2. Team
SCx61 Distributed Computing, BFCAI Benha University, Fall 2026

| Name | GitHub |
|---|---|
| عمرو السيد عبدالحكيم ابراهيم (Amr El-Sayed Abdelhakim Ibrahim) | as2776802-lang |

## 3. Demo
- Video: [Project demo on Google Drive](https://drive.google.com/file/d/1OjAXqpd_3F3YOEr9SFzaReOkOm6WBd1G/view?usp=drivesdk)
- Screenshot: ![tests pass](docs/screenshots/test-pass.png)

## 4. The problem
Monte Carlo methods estimate hard quantities (like π, or the volume of a d-dimensional ball) by sampling random points. The error shrinks only as 1/√N, so accurate answers need hundreds of millions of samples. One machine does this slowly, but the samples are independent, so the work can be split across processes with almost no communication.

## 5. Architecture
![architecture](docs/architecture.png)

- One MPI cluster of N processes (ranks), started with Docker.
- Every rank gets its share of the samples. The remainder is spread over the first ranks, so no sample is lost.
- Every rank uses its own seeded random stream and counts how many points fall inside the unit ball.
- Only one number per rank moves over the network: the local hit count.
- `MPI Reduce` sums the hit counts on rank 0, which computes and prints the estimate.

## 6. Quick start
```bash
git clone https://github.com/as2776802-lang/team-montecarlo.git && cd team-montecarlo
docker compose up -d --build
make run        # Windows without make: see commands below
make test
make bench
docker compose down
```
Without `make`:
```bash
docker compose exec mpi python3 src/serial/serial_pi.py --samples 1000000
docker compose exec mpi mpirun --oversubscribe -np 4 python3 src/distributed/mpi_pi.py --samples 1000000
docker compose exec mpi python3 tests/test_correctness.py
docker compose exec mpi bash benchmarks/run_benchmarks.sh
```

## 7. Results
Median of 3 runs, 50,000,000 samples (the default in `benchmarks/run_benchmarks.sh`).

| Workers | Median time (s) | Speedup | Efficiency |
|---|---|---|---|
| 1 | 1.3515 | 1.00 | 1.00 |
| 2 | 1.0461 | 1.29 | 0.65 |
| 4 | 0.8831 | 1.53 | 0.38 |
| 6 | 0.8868 | 1.52 | 0.25 |

![speedup](docs/speedup.png)

Why scaling stops: going from 1 to 2 workers gives 1.29×, but 4 and 6 workers add almost nothing (1.53× and 1.52×), and efficiency drops to 0.25 at 6 workers. The limit comes from the machine, not from MPI: the container sees 8 logical CPUs, but when we ran 4 independent serial copies at the same time (no MPI), each took about 2.5 s instead of about 1 s alone, so the total gain was only about 1.5×, the same ceiling. The likely cause is that logical cores share physical cores and memory bandwidth (each 1M-point chunk is a large NumPy array); we did not measure which one. Timings also vary between runs on our laptop (an earlier run gave 1.35× at 6 workers). Starting MPI processes and the two barriers add a small fixed cost.

## 8. Correctness
`tests/test_correctness.py` runs the serial version with `--chunks 4` and the MPI version with 4 processes. Both use the same seed and the same per-rank random streams, so the total hit counts must be exactly equal. It also checks that the estimate is within 5% of the exact value. It runs for π (dim 2) and for a 3D ball (dim 3), with odd sample sizes to test the remainder split. It prints `PASS` or `FAIL`.

## 9. What broke and how we fixed it
After we moved `mc.py` into `src/distributed/` during the folder restructuring, the serial program crashed with `ModuleNotFoundError: No module named 'mc'`. We fixed the import path in `src/serial/serial_pi.py` and re-ran `tests/test_correctness.py` (all PASS). Details: [docs/FAILURE_LOG.md](docs/FAILURE_LOG.md).

## 10. Our extension
The program estimates the volume of the unit ball in any dimension (`--dim`), not only π (`--dim 2`). For example, `--dim 3` gives 4π/3 ≈ 4.18879. Measured with 5,000,000 samples, seed 42 (serial):

| dim | estimate | exact | abs error |
|---|---|---|---|
| 2 | 3.14169600 | 3.14159265 | 0.00010 |
| 3 | 4.18848640 | 4.18879020 | 0.00030 |
| 5 | 5.25878400 | 5.26378901 | 0.00501 |
| 8 | 4.04111360 | 4.05871213 | 0.01760 |
| 10 | 2.52190720 | 2.55016404 | 0.02826 |

The absolute error grows with dimension because the ball fills a vanishing fraction of the cube (only 12,314 of 5M points land inside at dim 10), so fewer hits mean a noisier estimate.

## 10b. Limitations and next steps
- Distribution helped only up to about 2 workers on our machine: speedup flattens at about 1.5× (efficiency 0.25 at 6 workers) because the hardware shares resources between cores. A machine or cluster with more physical cores and memory bandwidth should scale further.
- High dimensions need many more samples for the same accuracy, since few points fall inside the ball.
- Next: fault tolerance (kill a worker and recover), importance sampling, a Ray version.

## 11. Tech stack
- Python 3.11
- mpi4py 4.0.1
- NumPy 2.1.3
- Matplotlib 3.9.2
- Open MPI (installed in the Docker image)
- Docker / Docker Compose

## 12. Acknowledgements
SCx61 Distributed Computing, Faculty of Computers and AI, Benha University. Thanks to our instructor and TA. No external dataset: points are generated randomly.
