"""Step 3: SIMULATED sweep over load, for Poisson traffic and bursts of 5.
Checks the simulation against the M/M/1 formula and tests the hypothesis."""
import csv
from common import MU_TRUE, BURST, run_reps, mean_ci, theory_risk

LOADS = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
SEED_SWEEP = 31_415

with open("sweep.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["load", "theory", "poisson", "poisson_low", "poisson_high",
                "burst", "burst_low", "burst_high", "poisson_mean_ms", "burst_mean_ms"])
    for L in LOADS:
        p = run_reps(L, 1, SEED_SWEEP + int(L * 1000))
        b = run_reps(L, BURST, SEED_SWEEP + 500_000 + int(L * 1000))
        pm = mean_ci([r["viol"] / r["n"] for r in p])
        bm = mean_ci([r["viol"] / r["n"] for r in b])
        pmean = sum(r["sum"] for r in p) / sum(r["n"] for r in p) * 1000
        bmean = sum(r["sum"] for r in b) / sum(r["n"] for r in b) * 1000
        th = theory_risk(MU_TRUE, L * MU_TRUE)
        w.writerow([L, th, *pm, *bm, pmean, bmean])
        print(f"{L:.0%}: theory {th:.5f}  poisson {pm[0]:.5f} [{pm[1]:.5f},{pm[2]:.5f}]  "
              f"burst {bm[0]:.5f} [{bm[1]:.5f},{bm[2]:.5f}]  mean {pmean:.2f}/{bmean:.2f} ms")
