"""Step 3: make the weekly digest (output/digest.md) and the radar chart (output/radar.png)"""

import os
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import settings

os.makedirs("output", exist_ok=True)
df = pd.read_csv("data/analysed.csv", dtype={"my_check": "string", "my_note": "string"})
df["my_check"] = df["my_check"].fillna("").astype(str)
df["relevance"] = pd.to_numeric(df["relevance"], errors="coerce").fillna(0)
df = df[df["summary"].notna() & (df["summary"] != "")]
if "confidence" in df:                      # version 2: leave out results the AI was unsure about
    df["confidence"] = df["confidence"].fillna("").astype(str).str.lower()
else:
    df["confidence"] = "high"

# ---------- Quality check result (after you fill the my_check column) ----------
checked = df[df["my_check"].str.strip() != ""]
quality_line = ""
if len(checked):
    wrong = (checked["my_check"].str.strip().str.lower() == "wrong").sum()
    quality_line = (f"Quality check: {len(checked)} AI results reviewed, "
                    f"{wrong} wrong ({100 * wrong / len(checked):.0f}%).")
    print(quality_line)

# ---------- Weekly digest ----------
top = df[df["confidence"] != "low"].sort_values("relevance", ascending=False).head(5)
lines = [
    f"# Tech scouting digest: {settings.TOPIC}",
    f"Date: {date.today():%d.%m.%Y} | Articles scanned: {len(df)} | Summaries and tags made with an LLM (Gemini)",
    "",
    "## Top 5 signals",
    "",
]
for n, (_, r) in enumerate(top.iterrows(), start=1):
    lines += [
        f"### {n}. {r['technology']} ({r['maturity']}, relevance {int(r['relevance'])}/5)",
        f"{r['summary']}",
        "",
        f"Why it matters: {r['why_relevant']}",
        "",
        f"Source: [{r['source']}]({r['link']}), {r['date']}",
        "",
    ]
lines += ["## Articles per category", ""]
for cat, count in df["category"].value_counts().items():
    lines.append(f"- {cat}: {count}")
if quality_line:
    lines += ["", "## Quality", "", quality_line]
open("output/digest.md", "w", encoding="utf-8").write("\n".join(lines))
print("Saved output/digest.md")

# ---------- Radar chart ----------
# Each dot gets a number; the full names are listed on the right, so no text overlaps.
import textwrap

cats = settings.CATEGORIES
rings = settings.MATURITY_LEVELS            # Research (outer) ... On the market (inner)
ring_of = {m: len(rings) - i for i, m in enumerate(rings)}   # 1 = inner ring (the centre stays empty so rings have room)
slice_width = 2 * np.pi / len(cats)

points = df[(df["relevance"] >= 3) & df["category"].isin(cats) & df["maturity"].isin(rings)
            & (df["confidence"] != "low")].copy()
points["tech_key"] = points["technology"].astype(str).str.strip().str.lower()
points = (points.sort_values("relevance", ascending=False)
                .drop_duplicates("tech_key")          # same technology only once
                .head(15)
                .reset_index(drop=True))
points["number"] = points.index + 1

fig = plt.figure(figsize=(15, 9))
ax = fig.add_axes([0.05, 0.09, 0.50, 0.76], projection="polar")
blues = {3: "#7FA7CF", 4: "#3F74A8", 5: "#17406B"}

# Spread the dots evenly inside each slice-and-ring cell
for (cat, mat), group in points.groupby(["category", "maturity"]):
    k = cats.index(cat)
    ring = ring_of[mat]
    n = len(group)
    for j, (_, r) in enumerate(group.iterrows()):
        angle = k * slice_width + (j + 1) / (n + 1) * slice_width
        radius = ring + ((0.3 if j % 2 else 0.7) if n > 2 else 0.5)
        ax.scatter(angle, radius, s=420, color=blues.get(int(r["relevance"]), "#7FA7CF"),
                   edgecolors="white", linewidths=1.5, zorder=3)
        ax.text(angle, radius, str(r["number"]), ha="center", va="center",
                color="white", fontsize=9, fontweight="bold", zorder=4)

ax.set_ylim(0, len(rings) + 1)
ax.set_yticks(range(1, len(rings) + 2))
ax.set_yticklabels([])
ax.set_xticks([k * slice_width for k in range(len(cats))])
ax.set_xticklabels([])
ax.grid(True, alpha=0.4)
for i, m in enumerate(reversed(rings)):                      # ring names along the right edge
    ax.text(0, i + 1.5, m, fontsize=8, color="grey", ha="center", va="center",
            bbox=dict(facecolor="white", edgecolor="none", pad=1))
for k, cat in enumerate(cats):
    ax.text((k + 0.5) * slice_width, len(rings) + 1.5, "\n".join(textwrap.wrap(cat, 16)),
            ha="center", va="center", fontsize=10.5)

# The list on the right
fig.text(0.62, 0.90, "Signals on the radar", fontsize=13, fontweight="bold")
y = 0.85
for _, r in points.iterrows():
    name = str(r["technology"]).strip()
    line = f"{r['number']}. {name[:1].upper() + name[1:]} ({int(r['relevance'])}/5)"
    for part in textwrap.wrap(line, 48, subsequent_indent="    "):
        fig.text(0.62, y, part, fontsize=10.5)
        y -= 0.033
fig.text(0.62, max(y - 0.02, 0.03),
         "Inner ring = closest to real use. Darker dot = more relevant (3 to 5).\n"
         "Only signals with relevance 3 or higher are shown.", fontsize=9, color="grey")
fig.suptitle(f"Technology radar: {settings.TOPIC}", fontsize=15, x=0.32, y=0.97)
plt.savefig("output/radar.png", dpi=150)
print("Saved output/radar.png")
