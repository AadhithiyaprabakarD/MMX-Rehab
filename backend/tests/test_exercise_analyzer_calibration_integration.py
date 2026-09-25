"""
Integration tests for the ExerciseStartCalibration <->
ExerciseAnalyzer <-> RobustRepetitionDetector wiring.

NOTE: filtering.py, rom_analyzer.py, and measurement_quality.py
used here are SANDBOX TEST STUBS (not the verified production
files, which were not provided). These tests validate the new
integration logic (calibration phase routing, data flow,
transition into analysis), not the frozen EMA/ROM/quality math
itself, which is out of scope and untouched.
"""

import unittest

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
)
from backend.mmx_kinematics.exercise_config import (
    ExerciseConfig,
)


def make_analyzer(**overrides):
    params = dict(
        joint_name="left_knee",
        start_angle=15.0,
        target_angle=110.0,
        tolerance=5.0,
        confirmation_frames=2,
        ema_alpha=0.1,
        calibration_required_samples=5,
        calibration_stability_tolerance=2.0,
    )
    params.update(overrides)
    return ExerciseAnalyzer(**params)


class TestCalibrationNotYetComplete(unittest.TestCase):

    def test_phase_starts_as_analysis_by_default(self):
        analyzer = make_analyzer()
        self.assertEqual(
            analyzer.phase, ExerciseAnalyzer.PHASE_ANALYSIS
        )

    def test_begin_calibration_switches_phase(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()
        self.assertEqual(
            analyzer.phase,
            ExerciseAnalyzer.PHASE_CALIBRATING,
        )
        self.assertFalse(
            analyzer.start_calibration.is_finalized()
        )

    def test_partial_samples_do_not_finalize(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        for angle in [16.0, 15.5, 16.2]:
            result = analyzer.update(angle)

        self.assertEqual(result["phase"], "CALIBRATING")
        self.assertFalse(result["transitioned_to_analysis"])
        self.assertFalse(
            analyzer.start_calibration.is_finalized()
        )
        # Detector must not have been touched at all.
        self.assertEqual(
            analyzer.repetition_detector.last_angle, None
        )


class TestValidSamplesAccumulate(unittest.TestCase):

    def test_progress_reflects_accumulating_samples(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        result = analyzer.update(16.0)
        self.assertEqual(result["calibration"]["collected"], 1)

        result = analyzer.update(15.8)
        self.assertEqual(result["calibration"]["collected"], 2)

    def test_get_calibration_status_available_anytime(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()
        analyzer.update(16.0)

        status = analyzer.get_calibration_status()
        self.assertEqual(status["phase"], "CALIBRATING")
        self.assertEqual(status["calibration"]["collected"], 1)


class TestCalibrationFinalization(unittest.TestCase):

    def test_stable_samples_finalize_and_transition(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        results = []
        for angle in [16.0, 15.5, 16.2, 15.8, 16.1]:
            results.append(analyzer.update(angle))

        final = results[-1]
        self.assertTrue(final["transitioned_to_analysis"])
        self.assertEqual(
            analyzer.phase, ExerciseAnalyzer.PHASE_ANALYSIS
        )
        self.assertTrue(
            analyzer.start_calibration.is_finalized()
        )
        self.assertIsNotNone(
            analyzer.start_calibration.get_start_angle()
        )


class TestCalibratedStartReachesDetector(unittest.TestCase):

    def test_detector_start_angle_updated_after_calibration(self):
        analyzer = make_analyzer()

        # Config default start_angle is 15.0. Calibrate on a
        # visibly different stable cluster to prove the value
        # actually propagates, not just coincidentally matches.
        analyzer.begin_start_calibration()
        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)

        calibrated = analyzer.start_calibration.get_start_angle()

        self.assertNotEqual(calibrated, 15.0)
        self.assertAlmostEqual(
            analyzer.repetition_detector.start_angle,
            calibrated,
            places=6,
        )
        self.assertAlmostEqual(
            analyzer.start_angle, calibrated, places=6
        )

        # ExerciseConfig itself must remain untouched.
        self.assertEqual(analyzer.config.start_angle, 15.0)

    def test_transition_happens_exactly_once(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        transitions = 0
        for angle in [
            22.0, 21.5, 22.2, 21.8, 22.1,  # finalizes here
            22.05,  # should now be normal analysis, no re-trigger
        ]:
            result = analyzer.update(angle)
            if result.get("transitioned_to_analysis"):
                transitions += 1

        self.assertEqual(transitions, 1)


class TestNormalProcessingAfterCalibration(unittest.TestCase):

    def test_update_runs_normal_pipeline_after_calibration(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)

        self.assertEqual(
            analyzer.phase, ExerciseAnalyzer.PHASE_ANALYSIS
        )

        # This frame should now go through the normal
        # measurement-quality -> EMA -> ROM -> repetition
        # pipeline and return the standard result shape.
        result = analyzer.update(22.0)

        self.assertIn("filtered_angle", result)
        self.assertIn("repetitions", result)
        self.assertIn("state", result)
        self.assertTrue(result["valid"])


class TestResetAllowsRecalibration(unittest.TestCase):

    def test_reset_clears_calibration_and_reverts_detector(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)

        self.assertTrue(
            analyzer.start_calibration.is_finalized()
        )
        self.assertNotEqual(
            analyzer.repetition_detector.start_angle, 15.0
        )

        analyzer.reset()

        self.assertEqual(
            analyzer.phase, ExerciseAnalyzer.PHASE_ANALYSIS
        )
        self.assertFalse(
            analyzer.start_calibration.is_finalized()
        )
        self.assertEqual(
            analyzer.repetition_detector.start_angle, 15.0
        )
        self.assertEqual(analyzer.start_angle, 15.0)

    def test_can_calibrate_again_after_reset(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)

        analyzer.reset()

        analyzer.begin_start_calibration()
        for angle in [30.0, 30.2, 29.9, 30.1, 30.0]:
            analyzer.update(angle)

        self.assertTrue(
            analyzer.start_calibration.is_finalized()
        )
        self.assertAlmostEqual(
            analyzer.repetition_detector.start_angle,
            30.0,
            places=1,
        )


class TestInvalidSamplesDoNotFinalize(unittest.TestCase):

    def test_none_samples_are_ignored(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        for angle in [16.0, None, 15.8, None, 16.2]:
            analyzer.update(angle)

        # Only 3 real numeric samples were fed in; window
        # requires 5, so it cannot be finalized yet.
        self.assertFalse(
            analyzer.start_calibration.is_finalized()
        )
        self.assertEqual(
            analyzer.start_calibration.get_progress()[
                "collected"
            ],
            3,
        )

    def test_out_of_range_samples_are_rejected_by_quality(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()

        # 999.0 is outside the stub quality checker's
        # [0, 180] range and must be rejected before ever
        # reaching ExerciseStartCalibration.
        result = analyzer.update(999.0)

        self.assertFalse(result["quality_valid"])
        self.assertFalse(result["sample_accepted"])
        self.assertEqual(
            analyzer.start_calibration.get_progress()[
                "collected"
            ],
            0,
        )


class TestSessionStatus(unittest.TestCase):

    def test_calibrating_status_during_calibration(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()
        self.assertEqual(
            analyzer.get_session_status(), "CALIBRATING"
        )

    def test_ready_status_after_finalization_before_first_frame(
        self,
    ):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()
        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)

        # Calibration just finalized; no normal-pipeline frame
        # has been processed yet.
        self.assertEqual(
            analyzer.get_session_status(), "READY"
        )

    def test_processing_status_after_first_normal_frame(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()
        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)

        analyzer.update(22.0)  # first normal-pipeline frame

        self.assertEqual(
            analyzer.get_session_status(), "PROCESSING"
        )

    def test_default_analyzer_without_calibration_is_ready_then_processing(
        self,
    ):
        analyzer = make_analyzer()
        self.assertEqual(
            analyzer.get_session_status(), "READY"
        )
        analyzer.update(20.0)
        self.assertEqual(
            analyzer.get_session_status(), "PROCESSING"
        )

    def test_reset_returns_to_ready(self):
        analyzer = make_analyzer()
        analyzer.begin_start_calibration()
        for angle in [22.0, 21.5, 22.2, 21.8, 22.1]:
            analyzer.update(angle)
        analyzer.update(22.0)
        self.assertEqual(
            analyzer.get_session_status(), "PROCESSING"
        )

        analyzer.reset()

        self.assertEqual(
            analyzer.get_session_status(), "READY"
        )


if __name__ == "__main__":
    unittest.main()
