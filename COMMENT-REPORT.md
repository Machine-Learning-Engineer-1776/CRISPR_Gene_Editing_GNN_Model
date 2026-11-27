# Comment report — CRISPR notebook honest metrics

These are the plain-English `##` comments from the new and changed blocks, in file order, then in the order they appear in each file. Pulling them out should read as a short report of what the new code does. The comments do not change behavior.

The `.py` export is rebuilt from the top-5 notebook, so its comments match the notebook code cells and are listed only once, under the notebook.

## crispr_honest_metrics.py

## Honest metrics for the CRISPR top-5 cut-site predictions.
## These numbers are computed from a prediction table, never typed in by hand.
## Confidence is the model's softmax score for one of 30 sequence positions.
## A uniform guess would give each position 1/30, about 0.033.
## Number of cut positions the model scores for each sequence.
## Marketing files the old notebook wrote with projected figures.
## This module does not write these names, so a rerun cannot recreate them.
## Accept a CSV path, a list of row dicts, or a pandas DataFrame.
## Read the confidence column, whether the row is a dict or a Series.
## Build the headline metrics from the prediction rows themselves.
## If site_rank is missing, treat the highest score in each sequence as top-1.
## Turn the computed dict into a short markdown page a reviewer can read.
## Prefer the repo Results folder when it exists, otherwise the current directory.
## Honest summary filename. Not one of the old marketing names.
## Write only the honest summary, never the old inflated marketing files.
## Print the headline a rerun should always show: real mean vs random guessing.
## Look in Results/ first, then the current directory, for an existing prediction CSV.
## Prefer a table still in memory from inference; otherwise use the committed CSV.
## The seven filenames the notebook must no longer write.
## When run directly, score the committed CSV and write the honest summary.

## tests/test_honest_metrics.py

## Tests for the honest top-5 metric helper.
## They check the math on a tiny table, then score the committed prediction CSV.
## A five-row toy table: one sequence, known scores, 10 possible positions.
## One sequence with five known confidences so the means are exact.
## Mean top-5 is 0.12, mean top-1 is 0.20, and random on 10 positions is 0.10.
## The written page must show the computed mean and the random baseline.
## A rerun must not recreate the seven inflated marketing files.
## Score the committed Results CSV: mean top-5 should be about 0.0366 vs 0.033 random.
## The mean is close to chance; it must not look like the old 0.85+ projections.
## An in-memory table wins; otherwise the helper must find the committed CSV.

## IPYNB FILES/CRISPR_GNN_with_Top_5_Alternate_Cut_Sites (1).ipynb

(The same comments appear in `crispr_gnn_with_top_5_alternate_cut_sites.py`.)

### Helper and data loading

## Load the helper that computes real confidence figures vs random guessing.
## Use the repo module when it is on disk; otherwise use the compact copy below.
## Compact fallback so this notebook still works if the helper file was not uploaded.
## Accept a CSV path, a list of row dicts, or a pandas DataFrame.
## Build the headline metrics from the prediction rows themselves.
## Look in Results/ first, then the current directory, for an existing prediction CSV.
## Prefer a table still in memory from inference; otherwise use the committed CSV.
## Prefer the repo Results folder when it exists, otherwise the current directory.
## Turn the computed dict into a short markdown page a reviewer can read.
## Write only the honest summary, never the old inflated marketing files.
## Print the headline a rerun should always show: real mean vs random guessing.
## The seven filenames the notebook must no longer write.
## Prefer a local copy of the Excel file so a laptop run does not need a Colab upload.
## Fall back to a Colab upload only when no local copy is present.
## Use a local .pth if one is already in the repo, so a laptop run can skip the upload prompt.
## Optional Colab upload when no local weights are present.
## Load only matching keys, and say so, because a leftover .pth may be a different model.
## Leave the model as-is rather than pretending a mismatched file was loaded.

### Inference, MLflow, and write-up

## Write the CSV into Results/ when that folder exists, so a repo rerun updates the committed table.
## Score the table we just built and print the mean vs the 1/30 random baseline.
## Log only metrics computed from the prediction table, plus the 1/30 random baseline.
## Use the in-memory table when inference just ran; otherwise score the committed CSV.
## These values come from compute_honest_metrics, not from typed-in projections.
## Do not log placeholder figures when the table is missing.
## Always print the honest headline, even when MLflow is not installed.
## This cell no longer writes mlflow_summary.md or any other old marketing file.
## Compute the real headline from the prediction table and write only that summary.
## Write Results/computed_metrics.md (or the same name in the current folder).
## Confirm the seven old marketing filenames were not recreated by this cell.
## Reprint the computed headline and list only the files this notebook still writes.
