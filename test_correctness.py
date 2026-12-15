"""Serial vs MPI: same samples, same random streams -> hit counts must be identical."""
import os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NP = 4
MPI = os.environ.get("MPI_RUN", "mpirun --oversubscribe").split()

def run(cmd):
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, check=True).stdout
    line = [l for l in out.splitlines() if l.startswith("RESULT")][-1]
    return dict(kv.split("=") for kv in line.split()[1:])

ok = True
for dim, n in [(2, 1_000_003), (3, 500_001)]:   # odd sizes test the remainder split
    s = run([sys.executable, "src/serial/serial_pi.py", "--samples", str(n), "--dim", str(dim), "--chunks", str(NP)])
    d = run(MPI + ["-np", str(NP), sys.executable, "src/distributed/mpi_pi.py", "--samples", str(n), "--dim", str(dim)])
    same = s["hits"] == d["hits"]
    close = abs(float(d["estimate"]) - float(d["exact"])) < 0.05 * float(d["exact"])
    print(f"dim={dim} n={n}: serial hits={s['hits']} mpi hits={d['hits']} "
          f"est={d['estimate']} exact={d['exact']} -> {'PASS' if same and close else 'FAIL'}")
    ok &= same and close
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
