import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ntp_drift import analyze, classify


class NtpDriftTests(unittest.TestCase):
    def test_classification_thresholds(self):
        self.assertEqual(classify(0.5), "ok")
        self.assertEqual(classify(3), "warning")
        self.assertEqual(classify(12), "critical")

    def test_analyze_groups_devices(self):
        report = analyze(
            [
                {"device": "camera-01", "offset_seconds": "0.4"},
                {"device": "camera-01", "offset_seconds": "-2.5"},
                {"device": "nvr-01", "offset_seconds": "8"},
            ]
        )
        self.assertEqual(report[0]["status"], "warning")
        self.assertEqual(report[0]["checks"], 2)
        self.assertEqual(report[1]["status"], "critical")

    def test_invalid_offset_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze([{"device": "switch-01", "offset_seconds": "soon"}])


if __name__ == "__main__":
    unittest.main()
