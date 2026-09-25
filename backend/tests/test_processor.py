from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks
)

from backend.mmx_kinematics.processor import (
    MMXProcessor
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
    print("MMX PRODUCTION PROCESSOR TEST")
    print("=" * 80)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ----------------------------------------------------
        # POSE DETECTION
        # ----------------------------------------------------

        result = detector.detect(
            IMAGE_PATH
        )

        world_landmarks = (
            extract_world_landmarks(
                result
            )
        )

        image_landmarks = (
            extract_image_landmarks(
                result
            )
        )

        if world_landmarks is None:

            print(
                "\nERROR: World landmarks unavailable."
            )

            return

        if image_landmarks is None:

            print(
                "\nERROR: Image landmarks unavailable."
            )

            return

        print(
            "\nPose detected successfully."
        )

        # ----------------------------------------------------
        # CREATE PROCESSOR
        # ----------------------------------------------------

        processor = MMXProcessor(
            measurement_mode="auto",
            min_visibility=0.60,
            alpha=0.1
        )

        # ----------------------------------------------------
        # PROCESS FRAME
        # ----------------------------------------------------

        output = processor.process(
            world_landmarks,
            image_landmarks
        )

        # ----------------------------------------------------
        # STATUS
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "PROCESSOR STATUS"
        )

        print(
            "=" * 80
        )

        print(
            f"\nValid            : "
            f"{output['valid']}"
        )

        print(
            f"Measurement mode : "
            f"{output['measurement_mode']}"
        )

        print(
            f"Reason           : "
            f"{output['reason']}"
        )

        # ----------------------------------------------------
        # JOINT RESULTS
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "FINAL MMX MEASUREMENTS"
        )

        print(
            "=" * 80
        )

        for name, joint in (
            output["joints"].items()
        ):

            print(
                f"\n{name.upper()}"
            )

            print(
                "-" * 60
            )

            print(
                f"Angle      : "
                f"{joint['angle']:.2f}°"
            )

            print(
                f"Raw angle  : "
                f"{joint['raw_angle']:.2f}°"
            )

            print(
                f"Method     : "
                f"{joint['method']}"
            )

            print(
                f"Confidence : "
                f"{joint['confidence']:.3f}"
            )

            print(
                f"Valid      : "
                f"{joint['valid']}"
            )

            print(
                f"Filtered   : "
                f"{joint['filtered']}"
            )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "PROCESSOR VALIDATION"
        )

        print(
            "=" * 80
        )

        success = True

        for name, joint in (
            output["joints"].items()
        ):

            if not joint["valid"]:
                success = False

            if joint["method"] != "2d":
                success = False

        if success:

            print(
                "\nALL PRODUCTION PROCESSOR "
                "MEASUREMENTS PASSED"
            )

        else:

            print(
                "\nPROCESSOR VALIDATION FAILED"
            )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()