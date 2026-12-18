"""Step 1: learn the capacity mu from SIMULATED latency logs at 50-80% load.

The model says latency at arrival rate lambda is Exponential(mu - lambda).
The score (log likelihood) of mu for one replication is
    sum_k [ n_k * ln(mu - lambda_k) - (mu - lambda_k) * S_k ]
where n_k is the number of packets and S_k their total latency at load k.
We climb it to the top: the slope sum_k n_k/(mu - lambda_k) - sum_k S_k is 0.
The locked test loads (85, 90, 95%) are NOT touched here.
"""
import json
from common import MU_TRUE, REPS, run_reps, mean_ci

TRAIN_LOADS = [0.50, 0.60, 0.70, 0.80]
SEED_TRAIN = 2026_1217


def fit_mu(rows):
    lams = [r["lam"] for r in rows]
    def slope(mu):
        return sum(r["n"] / (mu - r["lam"]) for r in rows) - sum(r["sum"] for r in rows)
    lo, hi = max(lams) + 1e-9, max(lams) + 100_000
    for _ in range(200):           # the score is concave, so the slope crosses 0 once
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if slope(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


per_load = {L: run_reps(L, 1, SEED_TRAIN + int(L * 1000)) for L in TRAIN_LOADS}
mu_hats = []
for i in range(REPS):
    rows = [{"lam": L * MU_TRUE, "n": per_load[L][i]["n"], "sum": per_load[L][i]["sum"]}
            for L in TRAIN_LOADS]
    mu_hats.append(fit_mu(rows))

m, lo, hi = mean_ci(mu_hats)
# Note: lambda (the offered load) is treated as known, measured from traffic counts.
result = {"train_loads": TRAIN_LOADS, "mu_hat": m, "ci_low": lo, "ci_high": hi,
          "per_replication": mu_hats}
json.dump(result, open("fit.json", "w"), indent=1)
print(f"mu_hat = {m:.1f} packets/s (95% CI {lo:.1f} to {hi:.1f})")
