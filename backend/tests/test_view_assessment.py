from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.view_assessment import (
    ViewAssessment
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
    print("MMX VIEW ASSESSMENT TEST")
    print("=" * 80)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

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
                "\nERROR: World landmarks not detected."
            )

            return

        print(
            "\nPose detected successfully."
        )

        assessor = ViewAssessment()

        assessment = assessor.assess(
            landmarks
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "VIEW ASSESSMENT"
        )

        print(
            "=" * 80
        )

        print(
            f"\nValid       : "
            f"{assessment['valid']}"
        )

        print(
            f"View        : "
            f"{assessment['view']}"
        )

        print(
            f"Frontality  : "
            f"{assessment['frontality']:.4f}"
        )

        print(
            f"Confidence  : "
            f"{assessment['confidence']:.4f}"
        )

        print(
            f"Shoulders   : "
            f"{assessment['shoulder_ratio']:.4f}"
        )

        print(
            f"Hips        : "
            f"{assessment['hip_ratio']:.4f}"
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "VIEW ASSESSMENT COMPLETED"
        )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()