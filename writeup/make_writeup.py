"""Builds the 2-page writeup PDF. Numbers come from analysis/ outputs."""
import csv, json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table,
                                TableStyle, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.join(HERE, "..", "analysis")
F = "/usr/share/fonts/truetype/liberation/"
pdfmetrics.registerFont(TTFont("Body", F + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-Bold", F + "LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-Italic", F + "LiberationSans-Italic.ttf"))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic")

fit = json.load(open(os.path.join(AN, "fit.json")))
test = json.load(open(os.path.join(AN, "locked_test.json")))
sw = {float(r["load"]): {k: float(v) for k, v in r.items()}
      for r in csv.DictReader(open(os.path.join(AN, "sweep.csv")))}
pc = lambda x, d=1: f"{x * 100:.{d}f}%"

INK = colors.HexColor("#191919")
body = ParagraphStyle("b", fontName="Body", fontSize=11, leading=13.6, textColor=INK, spaceAfter=3)
h = ParagraphStyle("h", fontName="Body-Bold", fontSize=12, leading=14, spaceBefore=5, spaceAfter=2,
                   textColor=colors.HexColor("#8c1515"))
title = ParagraphStyle("t", fontName="Body-Bold", fontSize=15.5, leading=18.5, textColor=INK)
byline = ParagraphStyle("by", fontName="Body", fontSize=11, leading=13, textColor=colors.HexColor("#555555"),
                        spaceAfter=4)
cap = ParagraphStyle("c", fontName="Body-Italic", fontSize=11, leading=13, textColor=colors.HexColor("#444444"),
                     spaceAfter=4)
P = lambda t, s=body: Paragraph(t, s)

p70, p80, p90 = sw[0.70], sw[0.80], sw[0.90]
b60 = sw[0.60]
story = [
    P("When is a mobile network too busy? Latency risk under load, for smooth and bursty traffic", title),
    P("Marjan Rahimof · Probability for AI, Fall 2026", byline),

    P("The question", h),
    P("Interactive apps on a mobile network need low latency (the time a data packet takes to get through), "
      "for example under 20 ms. As more users share a link, packets wait longer. <b>How does network "
      "utilization (the share of capacity in use) change the probability that a packet's latency is above "
      "20 ms</b>, and does the shape of the traffic matter? Network planners care, because the answer tells "
      "them when to add capacity. Before running anything I wrote: <i>“I am 90% sure that P(latency &gt; 20 ms) "
      "stays below 5% when utilization is under 70%, that it at least doubles between 80% and 90%, and that "
      "bursty traffic gives a higher risk than Poisson traffic at the same average load.”</i> (I had seen "
      "example numbers above 80% load, but none below 70% and none for bursts.)"),

    P("The data", h),
    P("<b>All data are simulated</b>; no real operator data were used. A simulator in C, written with Claude, "
      "sends packets through one queue. Each point is 24 independent runs of 50,000 packets, after a warm-up "
      "period that is discarded. Training data: 50, 60, 70 and 80% utilization. Locked test set: 85, 90 and 95% "
      "utilization, with a random seed never used before, opened once at the end."),

    P("The model", h),
    P("<b>Story.</b> Packets arrive as a Poisson process with rate λ packets per second (arrivals are random "
      "and independent). One server handles them first come, first served, and each service time is "
      "exponential with rate μ, the <b>capacity</b> and the parameter of the model. Utilization is ρ = λ/μ. "
      "A packet's latency T is its waiting time plus its service time. For this queue, known as M/M/1, "
      "T is exponential with rate μ − λ, the spare capacity, so"),
    P("<b>P(T &gt; t) = e<super>−(μ − λ) t</super></b>, with t = 0.020 s.", ParagraphStyle("eq", parent=body, alignment=1)),
    P("The risk rises sharply as λ approaches μ, because the spare capacity shrinks toward zero. "
      "<b>Finding μ.</b> I treated λ as known from traffic counts and estimated μ by maximum likelihood: I "
      "climbed the score (the log likelihood of the observed latencies in the training runs) to its top, "
      "separately in each of the 24 runs. <b>Bursty variant.</b> Packets arrive in groups of 5 at once, with "
      "groups arriving as a Poisson process at rate λ/5. The average load is the same, but the formula no "
      "longer applies, so only the simulation answers it."),

    P("The test", h),
    P(f"The fitted capacity was <b>μ̂ = {fit['mu_hat']:.1f} packets/s</b> (95% interval {fit['ci_low']:.1f} to "
      f"{fit['ci_high']:.1f}; the simulator used 1000). I then opened the locked test set once. The predicted "
      f"risk was inside the observed 95% interval at all three loads (Figure 2). Because the test data come "
      f"from the same simulator, this checks my method and code, not a real network."),
]
story += [
    KeepTogether([Image(os.path.join(HERE, "..", "figures", "fig1_risk_vs_load.png"), width=14.6 * cm, height=8.21 * cm),
                  P("Figure 1. Probability that latency is above 20 ms against utilization (log scale). Poisson "
                    "traffic (blue) follows the M/M/1 formula and stays far below 5% under 70% utilization. "
                    "Bursty traffic (orange) at the same average load crosses 5% already near 60%.", cap)]),
    P("Results", h),
    P(f"<b>Poisson traffic:</b> at 70% utilization the risk is {pc(p70['poisson'], 2)} (95% interval "
      f"{pc(p70['poisson_low'], 2)} to {pc(p70['poisson_high'], 2)}), far below 5%. From 80% to 90% it grows from "
      f"{pc(p80['poisson'])} to {pc(p90['poisson'])}, about {p90['poisson'] / p80['poisson']:.0f} times. "
      f"<b>Bursty traffic:</b> the risk passes 5% near 60% utilization ({pc(b60['burst'])}) and is "
      f"{pc(p70['burst'])} at 70%, about {p70['burst'] / p70['poisson']:.0f} times the Poisson value. From 80% to "
      f"90% it grows only {p90['burst'] / p80['burst']:.1f} times ({pc(p80['burst'])} to {pc(p90['burst'])}), "
      f"because it is already high."),
    KeepTogether([Image(os.path.join(HERE, "..", "figures", "fig2_locked_test.png"), width=12 * cm, height=4.69 * cm),
                  P("Figure 2. Locked test set, opened once: risk predicted from the fitted capacity (gray) and "
                    "observed (blue), with 95% intervals.", cap)]),

    P("How sure am I?", h),
    P("Within the model I am quite sure: the intervals are narrow and the formula matches the simulation. "
      "<b>My hypothesis was right for Poisson traffic but not for bursty traffic</b>, where two of its three "
      "parts failed. So <b>70% utilization is only safe when traffic is smooth.</b> I was 90% sure, so I was "
      "overconfident, because I had assumed smooth traffic. <b>What didn't work, and limits:</b> the data are "
      "simulated, not measured. Latencies within one run are dependent, so I built the intervals from 24 "
      "independent runs instead of from single packets. Below 40% utilization the Poisson risk is too rare to "
      "estimate. The burst model is simple, and real networks have effects such as radio scheduling and "
      "retransmissions that the model leaves out. Real latency measurements from an operator showing a "
      "different curve would change my mind."),

    P("Sources", h),
    P("Simulated data from this project’s simulator. M/M/1 latency formula: M. Harchol-Balter, <i>Performance "
      "Modeling and Design of Computer Systems</i>, 2013. AI use: Claude helped write the code, figures and "
      "text; I chose the question, hypothesis, parameter, test plan and interpretation."),
]

doc = SimpleDocTemplate(os.path.join(HERE, "Marjan_Rahimof_PAI_final_project.pdf"), pagesize=A4,
                        leftMargin=1.9 * cm, rightMargin=1.9 * cm, topMargin=1.6 * cm, bottomMargin=1.5 * cm,
                        title="When is a mobile network too busy?", author="Marjan Rahimof")
doc.build(story)
