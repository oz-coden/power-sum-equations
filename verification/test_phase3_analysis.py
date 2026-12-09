"""Run the viewer's deterministic contracts in the JavaScript runtime used by CI."""
import json
import subprocess
import unittest
from pathlib import Path


class AnalysisContractsTests(unittest.TestCase):
    def test_exact_aggregation_geometry_and_provenance_contracts(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(['node', 'verification/test_analysis.cjs'], cwd=root,
                                text=True, capture_output=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'PASS')
        self.assertGreaterEqual(report['groups'], 10)
