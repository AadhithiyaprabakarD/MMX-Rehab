from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_2d_joint_angle,
    calculate_2d_knee_angle,
    calculate_2d_elbow_angle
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
    print("MMX 2D JOINT ANGLE VALIDATION")
    print("=" * 80)

    print(f"\nImage:")
    print(IMAGE_PATH)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        result = detector.detect(
            IMAGE_PATH
        )

        landmarks = extract_image_landmarks(
            result
        )

        if landmarks is None:

            print(
                "\nERROR: No image landmarks detected."
            )

            return

        print(
            "\nPose detected successfully."
        )

        print(
            f"Landmarks detected: "
            f"{len(landmarks)}"
        )

        # ====================================================
        # LEFT KNEE
        # ====================================================

        left_knee_geometric = (
            calculate_2d_joint_angle(
                landmarks[23],   # left hip
                landmarks[25],   # left knee
                landmarks[27]    # left ankle
            )
        )

        left_knee_flexion = (
            calculate_2d_knee_angle(
                landmarks[23],
                landmarks[25],
                landmarks[27]
            )
        )

        # ====================================================
        # RIGHT KNEE
        # ====================================================

        right_knee_geometric = (
            calculate_2d_joint_angle(
                landmarks[24],   # right hip
                landmarks[26],   # right knee
                landmarks[28]    # right ankle
            )
        )

        right_knee_flexion = (
            calculate_2d_knee_angle(
                landmarks[24],
                landmarks[26],
                landmarks[28]
            )
        )

        # ====================================================
        # LEFT ELBOW
        # ====================================================

        left_elbow_geometric = (
            calculate_2d_joint_angle(
                landmarks[11],   # left shoulder
                landmarks[13],   # left elbow
                landmarks[15]    # left wrist
            )
        )

        left_elbow_flexion = (
            calculate_2d_elbow_angle(
                landmarks[11],
                landmarks[13],
                landmarks[15]
            )
        )

        # ====================================================
        # RIGHT ELBOW
        # ====================================================

        right_elbow_geometric = (
            calculate_2d_joint_angle(
                landmarks[12],   # right shoulder
                landmarks[14],   # right elbow
                landmarks[16]    # right wrist
            )
        )

        right_elbow_flexion = (
            calculate_2d_elbow_angle(
                landmarks[12],
                landmarks[14],
                landmarks[16]
            )
        )

        # ====================================================
        # OUTPUT
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "2D KNEE ANGLES"
        )

        print(
            "=" * 80
        )

        print(
            f"\nLeft Knee"
        )

        print(
            f"Geometric angle : "
            f"{left_knee_geometric:.2f}°"
        )

        print(
            f"Flexion angle   : "
            f"{left_knee_flexion:.2f}°"
        )

        print(
            f"\nRight Knee"
        )

        print(
            f"Geometric angle : "
            f"{right_knee_geometric:.2f}°"
        )

        print(
            f"Flexion angle   : "
            f"{right_knee_flexion:.2f}°"
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "2D ELBOW ANGLES"
        )

        print(
            "=" * 80
        )

        print(
            f"\nLeft Elbow"
        )

        print(
            f"Geometric angle : "
            f"{left_elbow_geometric:.2f}°"
        )

        print(
            f"Flexion angle   : "
            f"{left_elbow_flexion:.2f}°"
        )

        print(
            f"\nRight Elbow"
        )

        print(
            f"Geometric angle : "
            f"{right_elbow_geometric:.2f}°"
        )

        print(
            f"Flexion angle   : "
            f"{right_elbow_flexion:.2f}°"
        )

        # ====================================================
        # VALIDATION
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "VALIDATION"
        )

        print(
            "=" * 80
        )

        if (
            left_knee_flexion is not None
            and right_knee_flexion is not None
            and left_elbow_flexion is not None
            and right_elbow_flexion is not None
        ):

            print(
                "\nALL 2D JOINT ANGLES CALCULATED SUCCESSFULLY"
            )

        else:

            print(
                "\nERROR: One or more angles could not be calculated."
            )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()