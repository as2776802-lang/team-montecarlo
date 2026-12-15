"""Shared Monte Carlo core: estimate the volume of the unit d-ball (d=2 -> pi)."""
import math
import numpy as np


def split(n, p):
    """Split n samples over p workers; the remainder goes to the first workers."""
    base, rem = divmod(n, p)
    return [base + (1 if r < rem else 0) for r in range(p)]


def count_hits(n, dim, seed, stream, chunk=1_000_000):
    """Count random points in [-1,1]^dim that fall inside the unit ball."""
    rng = np.random.default_rng([seed, stream])
    hits, left = 0, n
    while left > 0:
        m = min(chunk, left)
        pts = rng.random((m, dim)) * 2.0 - 1.0
        hits += int(np.count_nonzero(np.einsum("ij,ij->i", pts, pts) <= 1.0))
        left -= m
    return hits


def estimate(hits, n, dim):
    return (2 ** dim) * hits / n


def exact_volume(dim):
    return math.pi ** (dim / 2) / math.gamma(dim / 2 + 1)
