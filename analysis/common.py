"""Shared settings and helpers. Everything here is SIMULATED data."""
import math
import os
import subprocess
import statistics
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "queue_sim")

MU_TRUE = 1000.0      # Marjan's choice: capacity of 1000 packets per second
THRESHOLD_MS = 20.0   # latency target
BURST = 5             # packets per burst in the bursty-traffic experiment
REPS = 24             # independent replications per point
PACKETS = 50_000      # packets kept per replication
T_CRIT = 2.069        # Student-t, 23 degrees of freedom, 95%


def warmup(load, burst=1):
    return min(2_000_000, max(10_000, math.ceil(50 * burst / (1 - load) ** 2)))


def run_one(load, burst, seed):
    out = subprocess.run(
        [SIM, str(MU_TRUE), str(load), str(burst), str(PACKETS),
         str(warmup(load, burst)), str(seed), str(THRESHOLD_MS)],
        capture_output=True, text=True, check=True).stdout.split()
    n, total, viol = int(out[0]), float(out[1]), int(out[2])
    return {"n": n, "sum": total, "viol": viol}


def run_reps(load, burst, seed_base):
    seeds = [seed_base + 7919 * (i + 1) for i in range(REPS)]
    with ThreadPoolExecutor(max_workers=2) as ex:
        return list(ex.map(lambda s: run_one(load, burst, s), seeds))


def mean_ci(values):
    m = statistics.fmean(values)
    half = T_CRIT * statistics.stdev(values) / math.sqrt(len(values))
    return m, m - half, m + half


def theory_risk(mu, load_rate):
    """P(latency > threshold) for an M/M/1 queue; load_rate in packets/s."""
    return math.exp(-(mu - load_rate) * THRESHOLD_MS / 1000)
