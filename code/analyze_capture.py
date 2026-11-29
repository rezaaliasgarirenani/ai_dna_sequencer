"""Plot the archived trace and compare trailing-mean windows."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

root = Path(__file__).resolve().parents[1]
data = root / "data"
report = root / "report"

with np.load(root / "third_party" / "channel450_capture.npz") as capture:
    adc = capture["adc"]
    rate = float(capture["sample_rate"])
    origin = int(capture["start_sample"])
    split = int(capture["split_sample"]) - origin
    scale = float(capture["pa_range"] / capture["digitisation"])
    offset = float(capture["offset"])
    segments = list(zip(capture["segment_start"], capture["segment_length"], capture["segment_code"]))

labels = np.zeros(len(adc), dtype=np.uint8)
for start, length, code in segments:
    labels[max(0, start - origin):start + length - origin] = code
if not labels.all():
    raise ValueError("Missing annotations in the capture")

pore = labels[split:] == ord("P")
strand = labels[split:] == ord("S")
pore_median = np.median(adc[:split][labels[:split] == ord("P")])
strand_median = np.median(adc[:split][labels[:split] == ord("S")])
threshold = (pore_median + strand_median) / 2
print(f"Threshold: {(threshold + offset) * scale:.3f} pA")

# Differences of cumulative sums give a trailing window with no future samples.
sums = np.r_[0, np.cumsum(adc, dtype=np.int64)]
with (data / "window_results.csv").open("w", newline="") as output:
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow([
        "window_samples", "window_ms", "open_pore_samples", "strand_samples",
        "other_label_samples", "pore_flagged", "strand_missed",
        "training_pore_median_adc", "training_strand_median_adc", "threshold_adc",
    ])
    for window in (1, 16, 64, 128, 512):
        candidate = sums[split + 1:] - sums[split + 1 - window:-window] < window * threshold
        pore_flagged = (pore & candidate).sum()
        strand_missed = (strand & ~candidate).sum()
        writer.writerow([
            window, 1000 * window / rate, pore.sum(), strand.sum(), (~(pore | strand)).sum(),
            pore_flagged, strand_missed, pore_median, strand_median, threshold,
        ])
        print(f"{window:3d} samples: {pore_flagged:4d} pore flagged, {strand_missed:3d} strand missed")

styles = {
    "P": ("Open pore", "#b9e3df"), "A": ("Adapter", "#f7db9b"),
    "S": ("Strand", "#bad8ef"), "T": ("Transition", "#f4c5c8"),
    "U": ("Unavailable", "#e5e7eb"),
}
panels = [
    (3_363_000, 3_379_200, 1, "s", "A   MinION channel 450 during a capture"),
    (3_366_410, 3_366_830, 1000, "ms", "B   Detail around the detected transition"),
]
boundary = 3_366_534
fig, axes = plt.subplots(2, 1, figsize=(7.1, 4.5), layout="constrained")
for ax, (first, last, factor, unit, title) in zip(axes, panels):
    for start, length, code in segments:
        left, right = max(first, start), min(last, start + length)
        if left < right:
            _, colour = styles.get(chr(code), ("Other", "#f0f0f0"))
            ax.axvspan(*(np.array([left, right]) - boundary) / rate * factor, color=colour, lw=0)
    time = (np.arange(first, last) - boundary) / rate * factor
    current = (adc[first - origin:last - origin].astype(float) + offset) * scale
    ax.plot(time, current, color="#12374f", lw=0.48 if unit == "s" else 0.8,
            marker="." if unit == "ms" else None, ms=1.9)
    ax.set(xlim=(time[0], time[-1]), ylabel="Current (pA)",
           xlabel=f"Time relative to end of open-pore label ({unit})")
    ax.set_title(title, loc="left", weight="bold", fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.35)
axes[0].legend(
    handles=[Patch(color=colour, label=label) for label, colour in styles.values()],
    loc="upper right", ncols=3, fontsize=8,
)
fig.savefig(report / "minion_waveform.png", dpi=180)
