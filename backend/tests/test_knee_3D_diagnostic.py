from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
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


def print_landmark(name, index, landmarks):

    lm = landmarks[index]

    print(
        f"{name:<15} "
        f"x={lm.x: .4f} "
        f"y={lm.y: .4f} "
        f"z={lm.z: .4f} "
        f"visibility={lm.visibility: .3f}"
    )


def main():

    print("=" * 80)
    print("MMX KNEE 3D LANDMARK DIAGNOSTIC")
    print("=" * 80)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        result = detector.detect(
            IMAGE_PATH
        )

        if not result.pose_landmarks:

            print("\nNo pose detected.")
            return

        landmarks = extract_world_landmarks(
            result
        )

        if landmarks is None:

            print("\nWorld landmarks unavailable.")
            return

        print("\nLEFT LEG")
        print("-" * 80)

        print_landmark(
            "Left Hip",
            23,
            landmarks
        )

        print_landmark(
            "Left Knee",
            25,
            landmarks
        )

        print_landmark(
            "Left Ankle",
            27,
            landmarks
        )

        print("\nRIGHT LEG")
        print("-" * 80)

        print_landmark(
            "Right Hip",
            24,
            landmarks
        )

        print_landmark(
            "Right Knee",
            26,
            landmarks
        )

        print_landmark(
            "Right Ankle",
            28,
            landmarks
        )

        print("\n" + "=" * 80)
        print("DIAGNOSTIC COMPLETED")
        print("=" * 80)

    finally:

        detector.close()


if __name__ == "__main__":
    main()