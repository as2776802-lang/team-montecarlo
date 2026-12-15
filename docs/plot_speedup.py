import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
r = list(csv.DictReader(open("benchmarks/results.csv")))
w = [int(x["workers"]) for x in r]
s = [float(x["speedup"]) for x in r]
plt.plot(w, s, "o-", label="measured")
plt.plot(w, w, "--", label="ideal")
plt.xlabel("workers"); plt.ylabel("speedup = T(1)/T(N)"); plt.legend(); plt.grid(True)
plt.title("Monte Carlo speedup")
plt.savefig("docs/speedup.png", dpi=150, bbox_inches="tight")
print("saved docs/speedup.png")
