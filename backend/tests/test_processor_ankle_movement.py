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
    print("MMX PROCESSOR ANKLE MOVEMENT INTEGRATION TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    processor = MMXProcessor(
        measurement_mode="3d",
        min_visibility=0.60,
        alpha=0.1
    )

    try:

        # ----------------------------------------------------
        # DETECT IMAGE
        # ----------------------------------------------------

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

        print()
        print("Pose detection: PASSED")

        # ----------------------------------------------------
        # GET INITIAL ANKLE ANGLES
        # ----------------------------------------------------

        engine_result = (
            processor.engine.process_landmarks(
                world_landmarks,
                image_landmarks
            )
        )

        assert engine_result["valid"] is True

        left_initial = (
            engine_result["joints"]
            ["left_ankle"]
            ["flexion_angle"]
        )

        right_initial = (
            engine_result["joints"]
            ["right_ankle"]
            ["flexion_angle"]
        )

        print()
        print("Initial ankle angles:")
        print(
            f"Left  : {left_initial:.2f}°"
        )
        print(
            f"Right : {right_initial:.2f}°"
        )

        # ----------------------------------------------------
        # CALIBRATE
        # ----------------------------------------------------

        for _ in range(30):

            processor.calibrate_ankles(
                left_initial,
                right_initial
            )

        status = (
            processor
            .get_ankle_calibration_status()
        )

        assert status["calibrated"] is True

        print()
        print("30-frame calibration: PASSED")

        # ----------------------------------------------------
        # PROCESS REAL FRAME
        # ----------------------------------------------------

        processed = processor.process(
            world_landmarks,
            image_landmarks
        )

        assert processed["valid"] is True

        left = (
            processed["joints"]
            ["left_ankle"]
        )

        right = (
            processed["joints"]
            ["right_ankle"]
        )

        # ----------------------------------------------------
        # DISPLAY
        # ----------------------------------------------------

        print()
        print("FINAL PROCESSOR OUTPUT")
        print("-" * 60)

        print("LEFT_ANKLE")
        print(
            f"Raw angle      : "
            f"{left.get('raw_angle'):.2f}°"
        )
        print(
            f"Neutral angle  : "
            f"{left.get('neutral_angle'):.2f}°"
        )
        print(
            f"Relative angle : "
            f"{left.get('relative_angle'):.2f}°"
        )
        print(
            f"Movement       : "
            f"{left.get('movement')}"
        )

        print()

        print("RIGHT_ANKLE")
        print(
            f"Raw angle      : "
            f"{right.get('raw_angle'):.2f}°"
        )
        print(
            f"Neutral angle  : "
            f"{right.get('neutral_angle'):.2f}°"
        )
        print(
            f"Relative angle : "
            f"{right.get('relative_angle'):.2f}°"
        )
        print(
            f"Movement       : "
            f"{right.get('movement')}"
        )

        # ----------------------------------------------------
        # VALIDATE OUTPUT STRUCTURE
        # ----------------------------------------------------

        assert "movement" in left
        assert "movement" in right

        assert "relative_angle" in left
        assert "relative_angle" in right

        assert left["movement"] in (
            "dorsiflexion",
            "neutral",
            "plantarflexion"
        )

        assert right["movement"] in (
            "dorsiflexion",
            "neutral",
            "plantarflexion"
        )

        print()
        print(
            "Movement fields in processor output: PASSED"
        )

        print()
        print("=" * 80)
        print(
            "MMX PROCESSOR ANKLE MOVEMENT "
            "INTEGRATION TEST PASSED"
        )
        print("=" * 80)

    finally:

        detector.close()
        processor.reset()


if __name__ == "__main__":
    main()