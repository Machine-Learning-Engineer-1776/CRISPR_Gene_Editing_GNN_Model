# Computed top-5 metrics

These figures were computed from the prediction table named below.
They are not typed-in projections.

Source: `Results/top5_cut_sites_predictions.csv`

| Measure | Value |
|---------|-------|
| Sequences scored | 5,187 |
| Rows (top 5 per sequence) | 25,935 |
| Mean top-5 confidence | 0.0366 |
| Mean top-1 confidence | 0.0382 |
| Confidence range | 0.0345 to 0.0390 |
| Sites above 0.8 confidence | 0 |
| Random baseline (1/30) | 0.0333 |

What "confidence" means: the model gives a softmax score to each of 30 positions in a sequence. The table keeps the 5 highest. If the model had no idea, every position would get 1/30, about 0.033. A mean top-5 value this close to that baseline means the top-5 output does not yet pick out cut sites in a useful way.

The `risk_score` column in the prediction CSV is only `1 - confidence`. It is not an off-target or safety measurement, and it is not used as one here.

There are no position-level cut-site labels in the dataset, so these rankings are not checked against ground truth.

This file does not report dollar savings, regulatory-readiness claims, or a projected confidence from a longer training run. Those claims were never measured.
