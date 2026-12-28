import csv
import tempfile
import unittest
from pathlib import Path
from app.audit import generate,run,classify,sha
class AuditTests(unittest.TestCase):
    def test_reconciliation_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);source=p/"input.csv";generate(source,200)
            result=run(source,p/"report")
            self.assertEqual(result["records"],200)
            self.assertEqual(result["passed"]+result["flagged"],200)
            self.assertEqual(result["input_sha256"],sha(source))
            with (p/"report/exceptions.csv").open() as f:
                self.assertEqual(sum(result["rule_counts"].values()),len(list(csv.DictReader(f))))
            self.assertTrue((p/"report/report.html").exists())
    def test_quality_rules(self):
        row={"record_id":"R1","date":"bad","account":"unknown","amount_cents":"1000000","currency":"XXX","kyc_status":"pending","approval":"pending"}
        self.assertEqual(len(classify(row)),5)
    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);source=p/"invalid.csv";source.write_text("a,b"+chr(10))
            with self.assertRaises(ValueError):run(source,p/"output")
