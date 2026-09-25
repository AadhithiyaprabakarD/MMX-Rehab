from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.generic_joints import (
    calculate_all_configured_joints
)

from backend.mmx_kinematics.anatomical_metrics import (
    calculate_anatomical_metric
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
    print("MMX REAL ADDITIONAL JOINT VALIDATION")
    print("=" * 80)

    print(
        f"\nImage:\n{IMAGE_PATH}"
    )

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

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

        # ----------------------------------------------------
        # GENERIC JOINT GEOMETRY
        # ----------------------------------------------------

        measurements = (
            calculate_all_configured_joints(
                landmarks
            )
        )

        # ----------------------------------------------------
        # ADDITIONAL JOINTS
        # ----------------------------------------------------

        additional_joints = [
            "left_hip",
            "right_hip",
            "left_shoulder",
            "right_shoulder",
            "left_ankle",
            "right_ankle"
        ]

        print(
            "\n" + "=" * 80
        )

        print(
            "ADDITIONAL JOINT MEASUREMENTS"
        )

        print(
            "=" * 80
        )

        for joint_name in additional_joints:

            measurement = measurements[
                joint_name
            ]

            geometric = measurement[
                "angle"
            ]

            anatomical = (
                calculate_anatomical_metric(
                    measurement[
                        "joint_type"
                    ],
                    geometric
                )
            )

            print(
                f"\n{joint_name.upper()}"
            )

            print(
                "-" * 70
            )

            print(
                f"Geometric angle : "
                f"{geometric:.2f}°"
            )

            print(
                f"Metric          : "
                f"{anatomical['metric']:.2f}°"
            )

            print(
                f"Metric type     : "
                f"{anatomical['metric_type']}"
            )

            print(
                f"Confidence      : "
                f"{measurement['confidence']:.3f}"
            )

            print(
                f"Valid           : "
                f"{measurement['valid']}"
            )

        # ----------------------------------------------------
        # COMPLETION
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "REAL ADDITIONAL JOINT VALIDATION COMPLETED"
        )

        print(
            "=" * 80
        )

        print(
            "\nNOTE:"
        )

        print(
            "These measurements are derived from "
            "MediaPipe world landmarks."
        )

        print(
            "They are not clinical ground truth."
        )

        print(
            "Further controlled real-pose validation "
            "is required before clinical accuracy "
            "claims."
        )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()