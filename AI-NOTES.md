# AI notes

## Tools used
- Claude (claude.ai chat): explaining ideas, reviewing the earlier prototype, setting up this project.
- Earlier prototype "5G Congestion Lab" (React app): tool still to be named by Marjan.

## What Marjan decided
- Chose the question: how does network load affect the probability that a packet's latency exceeds 20 ms?
- Wrote the hypothesis before seeing results: "I am 90% sure that P(latency > 20 ms) stays below 5% under 70% utilization, that it at least doubles between 80% and 90%, and that bursty traffic gives a higher risk than Poisson traffic at the same average load."
- Chose capacity mu = 1000 packets/s, the fit-then-locked-test plan (train on 50-80% load, test on 85/90/95%), and a 2-page PDF writeup.

## What the AI did
- Explained the M/M/1 queue model, the latency tail formula and how the Monte Carlo simulation works.
- Read the earlier 5G Congestion Lab prototype and pointed out that it doesn't follow the course's website rules (no app/App.tsx, uses a Web Worker), so it can't be submitted as the website.
- Showed Marjan an example table of risks at 80–95% load (mu = 1000/s) before her hypothesis was final. Her hypothesis about loads below 70% was made without seeing those numbers.
- Wrote the simulator (analysis/queue_sim.c) and Python scripts. All data are simulated.
- Fitted mu by maximum likelihood on the training loads (fit_training.py): mu_hat = 1000.9 packets/s, 95% CI 998.7-1003.1.
- Opened the locked test set once (locked_test.py, seed never used before). Predictions were inside the observed 95% intervals at all three loads.
- Ran the load sweep for Poisson and bursty traffic (sweep.py) and drew two figures (figures.py).
- Marjan chose the interpretation (option A): "My hypothesis held for smooth traffic but not for bursty traffic, so 70% utilization is only safe when traffic is smooth."
- The AI drafted the 2-page writeup PDF (writeup/make_writeup.py) from the course template, using Marjan's decisions. Marjan still has to read and edit it.
- Note: the AI, not Marjan, ran the script that opened the locked test set (once).
- Marjan asked for the writeup to keep technical terms with short explanations (no analogies); she confirmed the final PDF.
- The AI made the thumbnail (thumbnail/make_thumbnail.py, from the simulated results) and drafted the 60-second video script (video/VIDEO-SCRIPT-final.md). Marjan records the video in her own voice.
- The AI made a 4-slide PowerPoint (video/PAI_final_project_video_slides.pptx) for Marjan to talk over in the video, with the script in the speaker notes.
