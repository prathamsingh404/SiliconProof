"""Deterministic study summaries. Run at repository root."""

import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from siliconproof.benchmark import aggregate
from siliconproof.core import dump


def load(name):
    return json.loads(Path("research", name + ".json").read_text())


def analyze():
    rows = load("development")["rows"] + load("evaluation")["rows"]
    trials = load("ablations")
    decisions = load("optimization")
    summary = aggregate(rows)
    attempts = [len(t["attempts"]) for t in trials]
    summary.update(
        artifact_bytes=sum(row.get("artifact_bytes", 0) for row in rows),
        replay_controller=dict(
            trials=len(trials),
            accepted=sum(t["verified"] for t in trials),
            mean_attempts=statistics.mean(attempts),
            median_attempts=statistics.median(attempts),
            calls=sum(t["calls"] for t in trials),
            duplicates=sum(
                a["decision"].startswith("duplicate")
                for t in trials
                for a in t["attempts"]
            ),
        ),
        screening=dict(
            full_routes=sum(t.get("physical") == "PASS" for t in decisions["rows"]),
            baseline_only_retains_front=decisions["front"] == [decisions["baseline"]],
        ),
    )
    dump(Path("research/summary.json"), summary)
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    for axis, labels, values, title, ylabel in [
        (
            a,
            ["Raw states", "Summary", "With locations"],
            [t["characters"] for t in trials[4:7]],
            "Counter repair prompt",
            "Characters",
        ),
        (
            b,
            ["Baseline", "Threshold", "Modulo"],
            [t["area_um2"] for t in decisions["rows"] if t["eligible"]],
            "SKY130HD counter variants",
            "Design area (µm²)",
        ),
    ]:
        bars = axis.bar(
            labels, values, color=["#174663", "#167b70", "#58778b"], width=0.62
        )
        axis.bar_label(bars, padding=4)
        axis.set_ylim(0, max(values) * 1.2)
        axis.set_title(title, loc="left", fontweight="bold")
        axis.spines[["right", "top"]].set_visible(False)
        axis.set_ylabel(ylabel)
    fig.savefig("research/measurements.png", dpi=150)


if __name__ == "__main__":
    analyze()
