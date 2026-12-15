import tempfile
import unittest
from pathlib import Path

from backend.tests.goniometer_benchmark import compute_metrics, evaluate_csv, write_template


class TestGoniometerBenchmark(unittest.TestCase):
    def test_exact_agreement_passes_when_n_sufficient(self):
        pairs = [(float(i * 4), float(i * 4)) for i in range(1, 31)]
        m = compute_metrics("knee_flexion", pairs)
        self.assertTrue(m.gate_passed)
        self.assertEqual(m.mae_deg, 0.0)
        self.assertEqual(m.pearson_r, 1.0)
        self.assertEqual(m.bias_deg, 0.0)

    def test_small_sample_or_large_error_fails_gate(self):
        small = [(90.0, 91.0), (100.0, 102.0), (110.0, 109.0)]
        m_small = compute_metrics("ankle_dorsiflexion", small)
        self.assertFalse(m_small.gate_passed)
        self.assertTrue(any("n=3 < 30" in r for r in m_small.gate_reasons))

        noisy = [(float(i * 3), float(i * 3 + (12 if i % 2 == 0 else -12))) for i in range(1, 31)]
        m_noisy = compute_metrics("ankle_dorsiflexion", noisy)
        self.assertFalse(m_noisy.gate_passed)
        self.assertGreater(m_noisy.mae_deg, 5.0)

    def test_template_and_csv_eval(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bench.csv"
            write_template(p)
            self.assertTrue(p.exists())
            with p.open("a", encoding="utf-8") as f:
                f.write("elbow_flexion,right,S01,90.0,92.0,sagittal,static hold\n")
            res = evaluate_csv(p)
            self.assertIn("elbow_flexion", res)
            self.assertEqual(res["elbow_flexion"].mae_deg, 2.0)


if __name__ == "__main__":
    unittest.main()
