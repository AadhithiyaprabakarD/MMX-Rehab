from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks,
    extract_world_landmarks
)

from backend.mmx_kinematics.processor import (
    MMXProcessor
)


ROOT = Path(
    __file__
).resolve().parents[2]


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
    print("MMX PROCESSOR ANKLE CALIBRATION TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # --------------------------------------------------------
    # PROCESSOR
    # --------------------------------------------------------

    processor = MMXProcessor(
        measurement_mode="3d",
        min_visibility=0.60,
        alpha=0.1
    )

    try:

        # ----------------------------------------------------
        # DETECT TEST IMAGE
        # ----------------------------------------------------

        print("\nInput image:")
        print(IMAGE_PATH)

        result = detector.detect(
            IMAGE_PATH
        )

        image_landmarks = (
            extract_image_landmarks(
                result
            )
        )

        world_landmarks = (
            extract_world_landmarks(
                result
            )
        )

        assert image_landmarks is not None
        assert world_landmarks is not None

        print("\nPose detected successfully.")

        # ----------------------------------------------------
        # FIRST PROCESS THE FRAME
        # ----------------------------------------------------

        processed = processor.process(
            world_landmarks,
            image_landmarks
        )

        assert processed["valid"] is True

        left_ankle = (
            processed["joints"]
            ["left_ankle"]
        )

        right_ankle = (
            processed["joints"]
            ["right_ankle"]
        )

        left_raw = left_ankle[
            "angle"
        ]

        right_raw = right_ankle[
            "angle"
        ]

        print("\nInitial ankle measurements:")
        print(
            f"Left ankle  : "
            f"{left_raw:.2f}°"
        )
        print(
            f"Right ankle : "
            f"{right_raw:.2f}°"
        )

        # ----------------------------------------------------
        # CALIBRATION
        #
        # Simulate 30 neutral frames using the
        # same detected neutral pose.
        # ----------------------------------------------------

        print("\nStarting 30-frame neutral calibration...")

        for frame_number in range(30):

            status = (
                processor.calibrate_ankles(
                    left_raw,
                    right_raw
                )
            )

            if (
                frame_number == 0
                or frame_number == 14
                or frame_number == 29
            ):

                print(
                    f"Frame "
                    f"{frame_number + 1:02d}/30 "
                    f"→ "
                    f"{status['progress'] * 100:.1f}%"
                )

        # ----------------------------------------------------
        # VERIFY CALIBRATION
        # ----------------------------------------------------

        status = (
            processor
            .get_ankle_calibration_status()
        )

        assert status["calibrated"] is True
        assert status["collected_frames"] == 30

        assert status["left_neutral"] is not None
        assert status["right_neutral"] is not None

        print("\nCalibration completed.")

        print(
            f"Left neutral  : "
            f"{status['left_neutral']:.2f}°"
        )

        print(
            f"Right neutral : "
            f"{status['right_neutral']:.2f}°"
        )

        # ----------------------------------------------------
        # PROCESS SAME FRAME AFTER CALIBRATION
        # ----------------------------------------------------

        processed = processor.process(
            world_landmarks,
            image_landmarks
        )

        assert processed["valid"] is True

        left_ankle = (
            processed["joints"]
            ["left_ankle"]
        )

        right_ankle = (
            processed["joints"]
            ["right_ankle"]
        )

        # ----------------------------------------------------
        # VERIFY LEFT
        # ----------------------------------------------------

        assert (
            left_ankle["raw_angle"]
            is not None
        )

        assert (
            left_ankle["neutral_angle"]
            is not None
        )

        assert (
            left_ankle["relative_angle"]
            is not None
        )

        expected_left = (
            left_ankle["raw_angle"]
            -
            left_ankle["neutral_angle"]
        )

        assert abs(
            left_ankle["relative_angle"]
            -
            expected_left
        ) < 1e-6

        # ----------------------------------------------------
        # VERIFY RIGHT
        # ----------------------------------------------------

        assert (
            right_ankle["raw_angle"]
            is not None
        )

        assert (
            right_ankle["neutral_angle"]
            is not None
        )

        assert (
            right_ankle["relative_angle"]
            is not None
        )

        expected_right = (
            right_ankle["raw_angle"]
            -
            right_ankle["neutral_angle"]
        )

        assert abs(
            right_ankle["relative_angle"]
            -
            expected_right
        ) < 1e-6

        # ----------------------------------------------------
        # DISPLAY RESULTS
        # ----------------------------------------------------

        print("\nPost-calibration measurements:")
        print("-" * 60)

        print("LEFT_ANKLE")
        print(
            f"Raw angle      : "
            f"{left_ankle['raw_angle']:.2f}°"
        )
        print(
            f"Neutral angle  : "
            f"{left_ankle['neutral_angle']:.2f}°"
        )
        print(
            f"Relative angle : "
            f"{left_ankle['relative_angle']:.2f}°"
        )

        print("\nRIGHT_ANKLE")
        print(
            f"Raw angle      : "
            f"{right_ankle['raw_angle']:.2f}°"
        )
        print(
            f"Neutral angle  : "
            f"{right_ankle['neutral_angle']:.2f}°"
        )
        print(
            f"Relative angle : "
            f"{right_ankle['relative_angle']:.2f}°"
        )

        # ----------------------------------------------------
        # VERIFY SAME NEUTRAL FRAME
        #
        # Because calibration used the exact same frame
        # 30 times, the relative angle should be ~0°.
        # ----------------------------------------------------

        assert abs(
            left_ankle["relative_angle"]
        ) < 1e-6

        assert abs(
            right_ankle["relative_angle"]
        ) < 1e-6

        print(
            "\nNeutral-position relative angle: PASSED"
        )

        # ----------------------------------------------------
        # RESET
        # ----------------------------------------------------

        processor.reset_ankle_calibration()

        status = (
            processor
            .get_ankle_calibration_status()
        )

        assert status["calibrated"] is False
        assert status["collected_frames"] == 0

        print(
            "Calibration reset: PASSED"
        )

        # ----------------------------------------------------
        # FINAL
        # ----------------------------------------------------

        print("\n" + "=" * 80)
        print(
            "MMX PROCESSOR ANKLE "
            "CALIBRATION TEST PASSED"
        )
        print("=" * 80)

    finally:

        detector.close()


if __name__ == "__main__":
    main()