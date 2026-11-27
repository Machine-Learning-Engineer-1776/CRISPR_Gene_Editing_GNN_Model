# ## Tests for the honest top-5 metric helper.
# ## They check the math on a tiny table, then score the committed prediction CSV.

import os
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import crispr_honest_metrics as metrics


class HonestMetricsTests(unittest.TestCase):
    # ## A five-row toy table: one sequence, known scores, 10 possible positions.

    def toy_rows(self):
        # ## One sequence with five known confidences so the means are exact.
        return [
            {"sequence_id": "0", "site_rank": "1", "confidence": "0.20"},
            {"sequence_id": "0", "site_rank": "2", "confidence": "0.10"},
            {"sequence_id": "0", "site_rank": "3", "confidence": "0.10"},
            {"sequence_id": "0", "site_rank": "4", "confidence": "0.10"},
            {"sequence_id": "0", "site_rank": "5", "confidence": "0.10"},
        ]

    def test_toy_means_and_baseline(self):
        # ## Mean top-5 is 0.12, mean top-1 is 0.20, and random on 10 positions is 0.10.
        result = metrics.compute_honest_metrics(self.toy_rows(), num_positions=10)
        self.assertEqual(result["n_sequences"], 1)
        self.assertEqual(result["n_rows"], 5)
        self.assertAlmostEqual(result["mean_top5_confidence"], 0.12)
        self.assertAlmostEqual(result["mean_top1_confidence"], 0.20)
        self.assertAlmostEqual(result["random_baseline"], 0.10)
        self.assertEqual(result["n_sites_above_0_8"], 0)

    def test_report_uses_computed_values_not_projections(self):
        # ## The written page must show the computed mean and the random baseline.
        result = metrics.compute_honest_metrics(self.toy_rows(), num_positions=10)
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, "Results"))
            path = metrics.write_computed_metrics(result, "toy.csv", tmp)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        self.assertTrue(path.endswith("computed_metrics.md"))
        self.assertIn("0.1200", text)
        self.assertIn("0.1000", text)
        self.assertNotIn("0.923", text)
        self.assertNotIn("0.87", text)
        self.assertNotIn("$80", text)
        self.assertNotIn("FDA", text)

    def test_does_not_write_old_marketing_names(self):
        # ## A rerun must not recreate the seven inflated marketing files.
        banned = set(metrics.inflated_output_names())
        self.assertIn("executive_summary.md", banned)
        self.assertEqual(len(banned), 7)
        result = metrics.compute_honest_metrics(self.toy_rows(), num_positions=10)
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, "Results"))
            metrics.write_computed_metrics(result, "toy.csv", tmp)
            names = set(os.listdir(os.path.join(tmp, "Results")))
        self.assertEqual(names, {"computed_metrics.md"})
        self.assertTrue(names.isdisjoint(banned))

    def test_committed_csv_is_near_chance(self):
        # ## Score the committed Results CSV: mean top-5 should be about 0.0366 vs 0.033 random.
        csv_path = metrics.find_prediction_csv(ROOT)
        self.assertIsNotNone(csv_path, "committed top-5 CSV should be in Results/")
        result = metrics.compute_honest_metrics(csv_path)
        self.assertEqual(result["n_sequences"], 5187)
        self.assertEqual(result["n_rows"], 25935)
        self.assertAlmostEqual(result["mean_top5_confidence"], 0.0366, places=4)
        self.assertAlmostEqual(result["random_baseline"], 1 / 30, places=6)
        self.assertEqual(result["n_sites_above_0_8"], 0)
        # ## The mean is close to chance; it must not look like the old 0.85+ projections.
        self.assertLess(result["mean_top5_confidence"], 0.05)

    def test_load_prediction_source_prefers_memory_then_csv(self):
        # ## An in-memory table wins; otherwise the helper must find the committed CSV.
        rows = self.toy_rows()
        table, label = metrics.load_prediction_source(rows)
        self.assertEqual(label, "in-memory top5_df")
        self.assertEqual(table, rows)
        table, label = metrics.load_prediction_source(None, ROOT)
        self.assertTrue(str(table).endswith("top5_cut_sites_predictions.csv"))
        self.assertEqual(table, label)


if __name__ == "__main__":
    unittest.main()
