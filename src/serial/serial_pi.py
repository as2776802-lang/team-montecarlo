"""Serial baseline (one process). --chunks K reproduces the exact random streams
of a K-process MPI run, so results can be compared for exact equality."""
import argparse, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "distributed"))
from mc import split, count_hits, estimate, exact_volume

p = argparse.ArgumentParser()
p.add_argument("--samples", type=int, default=1_000_000)
p.add_argument("--dim", type=int, default=2, help="dimension (2 = pi)")
p.add_argument("--seed", type=int, default=42)
p.add_argument("--chunks", type=int, default=1)
a = p.parse_args()

t0 = time.perf_counter()
hits = sum(count_hits(n, a.dim, a.seed, s) for s, n in enumerate(split(a.samples, a.chunks)))
t = time.perf_counter() - t0
est, ex = estimate(hits, a.samples, a.dim), exact_volume(a.dim)
print(f"RESULT workers=1 dim={a.dim} samples={a.samples} hits={hits} "
      f"estimate={est:.8f} exact={ex:.8f} abs_error={abs(est-ex):.8f} time={t:.4f}")
