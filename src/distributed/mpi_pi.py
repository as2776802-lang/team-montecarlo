"""MPI version: each rank samples its own share, then Reduce sums the hits."""
import argparse, os, sys
import numpy as np
from mpi4py import MPI
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mc import split, count_hits, estimate, exact_volume

p = argparse.ArgumentParser()
p.add_argument("--samples", type=int, default=1_000_000)
p.add_argument("--dim", type=int, default=2)
p.add_argument("--seed", type=int, default=42)
a = p.parse_args()

comm = MPI.COMM_WORLD
rank, size = comm.Get_rank(), comm.Get_size()
my_n = split(a.samples, size)[rank]          # remainder spread over first ranks

comm.Barrier()
t0 = MPI.Wtime()
local = np.array([count_hits(my_n, a.dim, a.seed, rank)], dtype="i8")
total = np.zeros(1, dtype="i8")
comm.Reduce(local, total, op=MPI.SUM, root=0)   # the one communication step
comm.Barrier()
t = MPI.Wtime() - t0

if rank == 0:
    hits = int(total[0])
    est, ex = estimate(hits, a.samples, a.dim), exact_volume(a.dim)
    print(f"RESULT workers={size} dim={a.dim} samples={a.samples} hits={hits} "
          f"estimate={est:.8f} exact={ex:.8f} abs_error={abs(est-ex):.8f} time={t:.4f}")
