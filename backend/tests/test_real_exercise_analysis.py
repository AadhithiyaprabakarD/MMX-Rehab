from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle_with_confidence
)

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer
)


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    ROOT
    / "models"
    / "pose_landmarker"
    / "pose_landmarker_full.task"
)

IMAGE_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "straight.png.png"
)


def main():

    print("=" * 80)
    print("MMX REAL EXERCISE ANALYSIS TEST")
    print("=" * 80)

    print(
        f"\nImage:\n{IMAGE_PATH}"
    )

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ====================================================
        # POSE DETECTION
        # ====================================================

        result = detector.detect(
            IMAGE_PATH
        )

        landmarks = extract_world_landmarks(
            result
        )

        if landmarks is None:

            print(
                "\nERROR: Pose not detected."
            )

            return

        print(
            "\nPose detected successfully."
        )

        print(
            f"World landmarks: "
            f"{len(landmarks)}"
        )

        # ====================================================
        # REAL LEFT KNEE ANGLE
        # ====================================================

        knee_measurement = (
            calculate_knee_angle_with_confidence(
                landmarks[23],  # left hip
                landmarks[25],  # left knee
                landmarks[27]   # left ankle
            )
        )

        if not knee_measurement["valid"]:

            print(
                "\nERROR: Left knee measurement invalid."
            )

            return

        real_angle = (
            knee_measurement["angle"]
        )

        confidence = (
            knee_measurement["confidence"]
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "REAL KNEE MEASUREMENT"
        )

        print(
            "=" * 80
        )

        print(
            f"\nLeft knee angle : "
            f"{real_angle:.2f}°"
        )

        print(
            f"Confidence      : "
            f"{confidence:.3f}"
        )

        # ====================================================
        # CREATE EXERCISE ANALYZER
        # ====================================================

        analyzer = ExerciseAnalyzer(

            joint_name="left_knee",

            # Neutral standing reference.
            start_angle=175.0,

            # Example target.
            target_angle=95.0,

            # No smoothing for this single-frame test.
            ema_alpha=1.0,

            tolerance=5.0,

            confirmation_frames=2
        )

        # ====================================================
        # CALIBRATION
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "CALIBRATION"
        )

        print(
            "=" * 80
        )

        analyzer.calibrate(
            real_angle
        )

        print(
            f"\nNeutral angle : "
            f"{real_angle:.2f}°"
        )

        # ====================================================
        # PROCESS REAL MEASUREMENT
        # ====================================================

        output = analyzer.update(
            real_angle
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "REAL EXERCISE ANALYSIS"
        )

        print(
            "=" * 80
        )

        print(
            f"\nRaw angle       : "
            f"{output['raw_angle']:.2f}°"
        )

        print(
            f"Filtered angle : "
            f"{output['filtered_angle']:.2f}°"
        )

        print(
            f"Neutral angle  : "
            f"{output['neutral_angle']:.2f}°"
        )

        print(
            f"Deviation      : "
            f"{output['deviation']:.2f}°"
        )

        print(
            f"ROM            : "
            f"{output['rom']:.2f}°"
        )

        print(
            f"Repetitions    : "
            f"{output['repetitions']}"
        )

        print(
            f"State          : "
            f"{output['state']}"
        )

        print(
            f"Valid          : "
            f"{output['valid']}"
        )

        # ====================================================
        # VALIDATION
        # ====================================================

        assert output["valid"] is True

        assert (
            output["raw_angle"]
            == real_angle
        )

        assert (
            output["filtered_angle"]
            == real_angle
        )

        assert (
            output["neutral_angle"]
            == real_angle
        )

        # A calibration frame should produce
        # zero deviation and zero ROM.
        assert (
            abs(output["deviation"])
            < 1e-6
        )

        assert (
            output["rom"]
            == 0.0
        )

        assert (
            output["repetitions"]
            == 0
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "REAL EXERCISE ANALYSIS PASSED"
        )

        print(
            "=" * 80
        )

        print(
            "\nThe real MediaPipe measurement successfully "
            "passed through the ExerciseAnalyzer."
        )

        print(
            "This is a single-frame integration test; "
            "it does not measure repetitions."
        )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()


    