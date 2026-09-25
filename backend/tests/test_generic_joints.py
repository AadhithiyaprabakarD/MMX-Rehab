from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.generic_joints import (
    calculate_all_configured_joints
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
    print("MMX GENERIC JOINT CALCULATION TEST")
    print("=" * 80)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ----------------------------------------------------
        # DETECT POSE
        # ----------------------------------------------------

        result = detector.detect(
            IMAGE_PATH
        )

        landmarks = (
            extract_world_landmarks(
                result
            )
        )

        if landmarks is None:

            print(
                "\nERROR: Pose landmarks not detected."
            )

            return

        print(
            "\nPose detected successfully."
        )

        print(
            f"World landmarks: "
            f"{len(landmarks)}"
        )

        # ----------------------------------------------------
        # GENERIC CALCULATION
        # ----------------------------------------------------

        results = (
            calculate_all_configured_joints(
                landmarks
            )
        )

        # ----------------------------------------------------
        # RESULTS
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "CONFIGURED JOINT MEASUREMENTS"
        )

        print(
            "=" * 80
        )

        for name, measurement in (
            results.items()
        ):

            print(
                f"\n{name.upper()}"
            )

            print(
                "-" * 60
            )

            angle = measurement[
                "angle"
            ]

            if angle is None:

                print(
                    "Angle      : None"
                )

            else:

                print(
                    f"Angle      : "
                    f"{angle:.2f}°"
                )

            print(
                f"Type       : "
                f"{measurement['joint_type']}"
            )

            print(
                f"Side       : "
                f"{measurement['side']}"
            )

            print(
                f"Confidence : "
                f"{measurement['confidence']:.3f}"
            )

            print(
                f"Valid      : "
                f"{measurement['valid']}"
            )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "GENERIC JOINT VALIDATION"
        )

        print(
            "=" * 80
        )

        valid_count = sum(
            1
            for result in results.values()
            if result["valid"]
        )

        print(
            f"\nValid joints: "
            f"{valid_count}/"
            f"{len(results)}"
        )

        if valid_count == len(results):

            print(
                "\nALL CONFIGURED JOINTS "
                "CALCULATED SUCCESSFULLY"
            )

        else:

            print(
                "\nSome configured joints "
                "could not be calculated."
            )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()