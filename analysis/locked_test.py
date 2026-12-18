"""Step 2: open the LOCKED TEST SET once. SIMULATED data at 85, 90, 95% load,
with a seed never used before. Predictions use only mu_hat from fit.json."""
import json
import os
from common import MU_TRUE, run_reps, mean_ci, theory_risk

assert not os.path.exists("locked_test.json"), "The locked test set was already opened."
fit = json.load(open("fit.json"))
TEST_LOADS = [0.85, 0.90, 0.95]
SEED_TEST = 9_090_909

rows = []
for L in TEST_LOADS:
    lam = L * MU_TRUE
    reps = run_reps(L, 1, SEED_TEST + int(L * 1000))
    obs, lo, hi = mean_ci([r["viol"] / r["n"] for r in reps])
    pred = theory_risk(fit["mu_hat"], lam)
    pred_lo, pred_hi = theory_risk(fit["ci_high"], lam), theory_risk(fit["ci_low"], lam)
    rows.append({"load": L, "predicted": pred, "pred_low": pred_lo, "pred_high": pred_hi,
                 "observed": obs, "obs_low": lo, "obs_high": hi})
    print(f"{L:.0%}: predicted {pred:.4f} ({pred_lo:.4f}-{pred_hi:.4f})  "
          f"observed {obs:.4f} ({lo:.4f}-{hi:.4f})")
json.dump(rows, open("locked_test.json", "w"), indent=1)
