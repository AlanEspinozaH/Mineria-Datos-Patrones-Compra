import json
import shutil

import pandas as pd
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from retail.contracts import validate_bundle
from retail.project import ROOT
from retail.source import acquire

FIX = ROOT / "tests/fixtures/synthetic"


class Contracts(unittest.TestCase):
    def test_synthetic_bundle(self):
        self.assertEqual(validate_bundle(FIX), 4)

    def check_mutation(self, name, old, new):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "fixture"
            shutil.copytree(FIX, dest)
            file = dest / (name + ".csv")
            original = file.read_text()
            self.assertIn(old, original)
            file.write_text(original.replace(old, new))
            with self.assertRaises(ValueError):
                validate_bundle(dest)

    def test_missing_customer(self):
        self.check_mutation("customer_segments", "00102", "00104")

    def test_ambiguous_invoice(self):
        self.check_mutation("transactions_clean", "004,C", "003,C")

    def test_bad_rfm(self):
        self.check_mutation("customer_features", "00101,1,2", "00101,2,2")

    def test_bad_confidence(self):
        self.check_mutation("global_rules", "0.6666666666666666", "0.9")

    def test_bad_local_denominator(self):
        self.check_mutation("segment_rules", ",1,1,1,2", ",1,1,1,4")

    def test_cancellation(self):
        self.check_mutation("transactions_clean", "002,A", "C002,A")

    def test_reference_comparison_by_scope(self):
        from retail.contracts import validate_inputs

        joined = validate_inputs(FIX)
        reference = pd.read_csv(FIX / "rules_comparison.csv", dtype={"Cluster": "string"})
        for row in reference.itertuples():
            same = joined.Cluster.eq(row.Cluster)
            data = {"segment": joined[same], "rest": joined[~same], "global": joined}[row.scope]
            baskets = data.groupby("InvoiceNo").StockCode.agg(set)
            left = baskets.map(set(json.loads(row.antecedents)).issubset)
            right = baskets.map(set(json.loads(row.consequents)).issubset)
            self.assertEqual((len(baskets), left.sum(), right.sum(), (left & right).sum()),
                             (row.n_baskets, row.antecedent_count, row.consequent_count,
                              row.support_count))
        for _, group in reference.groupby("Cluster"):
            by_scope = group.set_index("scope")
            self.assertEqual(set(by_scope.index), {"global", "rest", "segment"})
            self.assertAlmostEqual(by_scope.loc["segment", "delta_conf_vs_rest"],
                                   by_scope.loc["segment", "confidence"] -
                                   by_scope.loc["rest", "confidence"])

    def test_corrupt_original_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "Online Retail.xlsx"
            path.write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                acquire(raw=Path(tmp))
            self.assertEqual(path.read_bytes(), b"corrupt")
