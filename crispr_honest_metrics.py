# ## Honest metrics for the CRISPR top-5 cut-site predictions.
# ## These numbers are computed from a prediction table, never typed in by hand.
# ## Confidence is the model's softmax score for one of 30 sequence positions.
# ## A uniform guess would give each position 1/30, about 0.033.

"""Compute and write the real top-5 confidence numbers, compared with random guessing."""

from __future__ import annotations

import csv
import os
from collections import defaultdict


# ## Number of cut positions the model scores for each sequence.
NUM_POSITIONS = 30

# ## Marketing files the old notebook wrote with projected figures.
# ## This module does not write these names, so a rerun cannot recreate them.
INFLATED_OUTPUT_NAMES = (
    "executive_summary.md",
    "business_impact_report.md",
    "success_badge.md",
    "project_card.md",
    "recruiter_quick_start.md",
    "README_crispr_top5.md",
    "mlflow_summary.md",
)


def _as_rows(table):
    # ## Accept a CSV path, a list of row dicts, or a pandas DataFrame.
    if isinstance(table, str):
        with open(table, newline="", encoding="utf-8") as handle:
            return list(csv.DictReader(handle))
    if hasattr(table, "to_dict"):
        return table.to_dict("records")
    return list(table)


def _confidence(row):
    # ## Read the confidence column, whether the row is a dict or a Series.
    if hasattr(row, "get"):
        return float(row.get("confidence"))
    return float(row["confidence"])


def compute_honest_metrics(table, num_positions=NUM_POSITIONS):
    # ## Build the headline metrics from the prediction rows themselves.
    rows = _as_rows(table)
    if not rows:
        raise ValueError("No prediction rows were provided.")

    confidences = [_confidence(row) for row in rows]
    by_sequence = defaultdict(list)
    top1 = []
    for row in rows:
        seq = row.get("sequence_id") if hasattr(row, "get") else row["sequence_id"]
        conf = _confidence(row)
        by_sequence[seq].append(conf)
        rank = row.get("site_rank") if hasattr(row, "get") else row.get("site_rank")
        if rank is not None and str(rank) != "" and int(float(rank)) == 1:
            top1.append(conf)

    # ## If site_rank is missing, treat the highest score in each sequence as top-1.
    if not top1:
        top1 = [max(scores) for scores in by_sequence.values()]

    mean_top5 = sum(confidences) / len(confidences)
    mean_top1 = sum(top1) / len(top1)
    return {
        "n_rows": len(confidences),
        "n_sequences": len(by_sequence),
        "mean_top5_confidence": mean_top5,
        "mean_top1_confidence": mean_top1,
        "min_confidence": min(confidences),
        "max_confidence": max(confidences),
        "n_sites_above_0_8": sum(1 for conf in confidences if conf > 0.8),
        "random_baseline": 1.0 / num_positions,
        "num_positions": num_positions,
        "source_rows": len(rows),
    }


def format_metrics_report(metrics, source_label):
    # ## Turn the computed dict into a short markdown page a reviewer can read.
    mean_top5 = metrics["mean_top5_confidence"]
    baseline = metrics["random_baseline"]
    lines = [
        "# Computed top-5 metrics",
        "",
        "These figures were computed from the prediction table named below.",
        "They are not typed-in projections.",
        "",
        f"Source: `{source_label}`",
        "",
        "| Measure | Value |",
        "|---------|-------|",
        f"| Sequences scored | {metrics['n_sequences']:,} |",
        f"| Rows (top 5 per sequence) | {metrics['n_rows']:,} |",
        f"| Mean top-5 confidence | {mean_top5:.4f} |",
        f"| Mean top-1 confidence | {metrics['mean_top1_confidence']:.4f} |",
        f"| Confidence range | {metrics['min_confidence']:.4f} to {metrics['max_confidence']:.4f} |",
        f"| Sites above 0.8 confidence | {metrics['n_sites_above_0_8']:,} |",
        f"| Random baseline (1/{metrics['num_positions']}) | {baseline:.4f} |",
        "",
        "What \"confidence\" means: the model gives a softmax score to each of "
        f"{metrics['num_positions']} positions in a sequence. The table keeps the 5 highest. "
        f"If the model had no idea, every position would get 1/{metrics['num_positions']}, "
        f"about {baseline:.3f}. "
        "A mean top-5 value this close to that baseline means the top-5 output does not "
        "yet pick out cut sites in a useful way.",
        "",
        "The `risk_score` column in the prediction CSV is only `1 - confidence`. "
        "It is not an off-target or safety measurement, and it is not used as one here.",
        "",
        "There are no position-level cut-site labels in the dataset, so these rankings "
        "are not checked against ground truth.",
        "",
        "This file does not report dollar savings, regulatory-readiness claims, or a projected "
        "confidence from a longer training run. Those claims were never measured.",
        "",
    ]
    return "\n".join(lines)


def results_output_dir(start_dir="."):
    # ## Prefer the repo Results folder when it exists, otherwise the current directory.
    results = os.path.join(start_dir, "Results")
    if os.path.isdir(results):
        return results
    return start_dir


def computed_metrics_path(start_dir="."):
    # ## Honest summary filename. Not one of the old marketing names.
    return os.path.join(results_output_dir(start_dir), "computed_metrics.md")


def write_computed_metrics(metrics, source_label, start_dir="."):
    # ## Write only the honest summary, never the old inflated marketing files.
    path = computed_metrics_path(start_dir)
    text = format_metrics_report(metrics, source_label)
    if not text.endswith("\n"):
        text += "\n"
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    return path


def print_honest_headline(metrics, source_label="prediction table"):
    # ## Print the headline a rerun should always show: real mean vs random guessing.
    mean_top5 = metrics["mean_top5_confidence"]
    baseline = metrics["random_baseline"]
    print("Honest top-5 metrics (computed, not projected)")
    print(f"  Source: {source_label}")
    print(f"  Sequences scored: {metrics['n_sequences']:,}")
    print(f"  Mean top-5 confidence: {mean_top5:.4f}")
    print(f"  Mean top-1 confidence: {metrics['mean_top1_confidence']:.4f}")
    print(f"  Confidence range: {metrics['min_confidence']:.4f} to {metrics['max_confidence']:.4f}")
    print(f"  Sites above 0.8 confidence: {metrics['n_sites_above_0_8']:,}")
    print(f"  Random baseline (1/{metrics['num_positions']}): {baseline:.4f}")
    gap = mean_top5 - baseline
    print(f"  Mean top-5 minus random: {gap:+.4f}")


def find_prediction_csv(start_dir="."):
    # ## Look in Results/ first, then the current directory, for an existing prediction CSV.
    candidates = [
        os.path.join(start_dir, "Results", "top5_cut_sites_predictions.csv"),
        os.path.join(start_dir, "top5_cut_sites_predictions.csv"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None



def load_prediction_source(top5_df=None, start_dir="."):
    # ## Prefer a table still in memory from inference; otherwise use the committed CSV.
    if top5_df is not None and len(top5_df) > 0:
        return top5_df, "in-memory top5_df"
    path = find_prediction_csv(start_dir)
    if path is None:
        raise FileNotFoundError(
            "No prediction table found. Run the inference cell, or keep "
            "Results/top5_cut_sites_predictions.csv in the repo."
        )
    return path, path


def inflated_output_names():
    # ## The seven filenames the notebook must no longer write.
    return INFLATED_OUTPUT_NAMES


if __name__ == "__main__":
    # ## When run directly, score the committed CSV and write the honest summary.
    start = os.path.dirname(os.path.abspath(__file__))
    csv_path = find_prediction_csv(start)
    if csv_path is None:
        raise SystemExit("No top5_cut_sites_predictions.csv was found.")
    rel = os.path.relpath(csv_path, start)
    metrics = compute_honest_metrics(csv_path)
    print_honest_headline(metrics, rel)
    out = write_computed_metrics(metrics, rel, start)
    print(f"  Wrote {os.path.relpath(out, start)}")
