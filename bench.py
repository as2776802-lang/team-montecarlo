import csv, re, statistics, subprocess, sys
samples, mpi = sys.argv[1], sys.argv[2].split()
rows = []
for w in [1, 2, 4, 6]:
    times = []
    for rep in range(3):
        out = subprocess.run(mpi + ["-np", str(w), "python3", "src/distributed/mpi_pi.py", "--samples", samples],
                             capture_output=True, text=True, check=True).stdout
        t = float(re.search(r"time=([\d.]+)", out).group(1))
        times.append(t)
        print(f"workers={w} run={rep+1} time={t:.4f}s", flush=True)
    rows.append((w, times, statistics.median(times)))
base = rows[0][2]
with open("benchmarks/results.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["workers", "run1_s", "run2_s", "run3_s", "median_s", "speedup", "efficiency"])
    for w, t, m in rows:
        wr.writerow([w, *[f"{x:.4f}" for x in t], f"{m:.4f}", f"{base/m:.2f}", f"{base/m/w:.2f}"])
print(open("benchmarks/results.csv").read())
