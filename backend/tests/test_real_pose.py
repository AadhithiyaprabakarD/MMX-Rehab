from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle,
    calculate_elbow_angle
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
    / "test_pose_converted.jpg"
)


def main():

    print("=" * 70)
    print("MMX REAL POSE TEST")
    print("=" * 70)

    print(
        f"\nModel:\n{MODEL_PATH}"
    )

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

        print(
            "\nPose detected:",
            len(result.pose_world_landmarks)
        )

        landmarks = extract_world_landmarks(
            result
        )

        if landmarks is None:

            print(
                "\nNo reliable pose detected."
            )

            return

        print(
            f"\nNumber of world landmarks: "
            f"{len(landmarks)}"
        )

        # --------------------------------
        # LEFT KNEE
        # --------------------------------

        left_knee = calculate_knee_angle(
            landmarks[23],
            landmarks[25],
            landmarks[27]
        )

        # --------------------------------
        # RIGHT KNEE
        # --------------------------------

        right_knee = calculate_knee_angle(
            landmarks[24],
            landmarks[26],
            landmarks[28]
        )

        # --------------------------------
        # LEFT ELBOW
        # --------------------------------

        left_elbow = calculate_elbow_angle(
            landmarks[11],
            landmarks[13],
            landmarks[15]
        )

        # --------------------------------
        # RIGHT ELBOW
        # --------------------------------

        right_elbow = calculate_elbow_angle(
            landmarks[12],
            landmarks[14],
            landmarks[16]
        )

        print("\n" + "=" * 70)
        print("MMX JOINT ANGLES")
        print("=" * 70)

        print(
            f"\nLeft Knee  : {left_knee:.2f}°"
        )

        print(
            f"Right Knee : {right_knee:.2f}°"
        )

        print(
            f"Left Elbow : {left_elbow:.2f}°"
        )

        print(
            f"Right Elbow: {right_elbow:.2f}°"
        )

        print("\n" + "=" * 70)

    finally:

        detector.close()


if __name__ == "__main__":
    main()