# When is a mobile network too busy?

**Latency risk under load, for smooth and bursty traffic.**
Final project for Stanford's *Probability for AI* (Fall 2026) by Marjan Rahimof.

![Thumbnail](media/thumbnail.png)

## Question

How does network utilization change the probability that a packet's latency is above 20 ms, and does the shape of the traffic matter?

Before running anything, I wrote down my guess: *"I am 90% sure that P(latency > 20 ms) stays below 5% when utilization is under 70%, that it at least doubles between 80% and 90%, and that bursty traffic gives a higher risk than Poisson traffic at the same average load."*

## Model

- Packets arrive as a **Poisson process** with rate λ.
- One server with capacity **μ** handles them first come, first served, with exponential service times (an **M/M/1 queue**).
- Latency is then **exponential with rate μ − λ**, so

  P(latency > t) = e^(−(μ − λ) t), with t = 20 ms.

- **Bursty variant:** packets arrive in groups of 5 at the same average load. The formula no longer applies there, so only the simulation answers that case.
- **Parameter:** μ was estimated by **maximum likelihood** from latencies at 50 to 80% utilization. It was then checked once on a **locked test set** at 85, 90 and 95%.

All data are **simulated**. No real operator data were used.

## Results

![Risk vs utilization](figures/fig1_risk_vs_load.png)

| At 70% utilization | P(latency > 20 ms) |
| --- | --- |
| Smooth (Poisson) traffic | 0.26% |
| Bursty traffic, groups of 5 | 12.5% |

- Fitted capacity: μ̂ = 1000.9 packets/s (95% interval 998.7 to 1003.1; the true value was 1000).
- On the locked test set, the predictions fell inside the observed 95% intervals at all three loads.

![Locked test set](figures/fig2_locked_test.png)

**Conclusion:** my hypothesis held for smooth traffic but not for bursty traffic. So 70% utilization is only safe when traffic is smooth, and my 90% confidence was too high.

The full two-page writeup is in [`writeup/Marjan_Rahimof_PAI_final_project.pdf`](writeup/Marjan_Rahimof_PAI_final_project.pdf).

## Run it yourself

The results files are already in `analysis/`. To reproduce them, you need gcc, Python 3 and matplotlib.

```bash
cd analysis
gcc -O3 -o queue_sim queue_sim.c -lm
python3 fit_training.py   # learn mu on 50-80% load
python3 locked_test.py    # opens the locked test set (refuses to run if locked_test.json exists)
python3 sweep.py          # 10-95% load, smooth and bursty traffic
python3 figures.py        # writes ../figures/*.png
```

`writeup/make_writeup.py` rebuilds the PDF with reportlab. It uses Liberation Sans font paths from Linux, so on another system you may need to change them.

## Repository layout

| Folder | Contents |
| --- | --- |
| `analysis/` | C simulator, Python scripts and simulated results |
| `figures/` | Charts used in the writeup |
| `writeup/` | Two-page PDF and the script that builds it |
| `media/` | Thumbnail and the slides used for the 60-second video |
| `AI-NOTES.md` | How AI was used, and which decisions were mine |

## AI use

I used Claude to write the simulation code, figures, thumbnail and slides, and to draft the writeup. I chose the question, my hypothesis and confidence, the capacity, the test plan and the interpretation of the results. Details are in [AI-NOTES.md](AI-NOTES.md).

## Reference

M. Harchol-Balter, *Performance Modeling and Design of Computer Systems*, Cambridge University Press, 2013.
