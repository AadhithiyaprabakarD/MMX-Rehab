from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_joint_angle_with_confidence
)


# ============================================================
# PROJECT PATHS
# ============================================================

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


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("MMX REAL KNEE VALIDATION")
    print("=" * 70)

    print(f"\nModel:")
    print(MODEL_PATH)

    print(f"\nImage:")
    print(IMAGE_PATH)

    # --------------------------------------------------------
    # CHECK MODEL
    # --------------------------------------------------------

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"\nPose model not found:\n{MODEL_PATH}"
        )

    # --------------------------------------------------------
    # CHECK IMAGE
    # --------------------------------------------------------

    if not IMAGE_PATH.exists():

        raise FileNotFoundError(
            f"\nValidation image not found:\n{IMAGE_PATH}"
        )

    # --------------------------------------------------------
    # CREATE MEDIAPIPE DETECTOR
    # --------------------------------------------------------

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

        if not result.pose_landmarks:

            print(
                "\nERROR: No pose detected."
            )

            return

        print(
            "\nPose detected successfully."
        )

        # ----------------------------------------------------
        # EXTRACT WORLD LANDMARKS
        # ----------------------------------------------------

        landmarks = (
            extract_world_landmarks(
                result
            )
        )

        if landmarks is None:

            print(
                "\nERROR: World landmarks unavailable."
            )

            return

        print(
            f"World landmarks detected: "
            f"{len(landmarks)}"
        )

        # ====================================================
        # LEFT KNEE
        # ====================================================

        left_knee = (
            calculate_joint_angle_with_confidence(
                landmarks[23],   # left hip
                landmarks[25],   # left knee
                landmarks[27]    # left ankle
            )
        )

        # ====================================================
        # RIGHT KNEE
        # ====================================================

        right_knee = (
            calculate_joint_angle_with_confidence(
                landmarks[24],   # right hip
                landmarks[26],   # right knee
                landmarks[28]    # right ankle
            )
        )

        # ====================================================
        # RESULTS
        # ====================================================

        print("\n" + "=" * 70)
        print("KNEE MEASUREMENTS")
        print("=" * 70)

        # ----------------------------------------------------
        # LEFT KNEE
        # ----------------------------------------------------

        print("\nLEFT KNEE")
        print("-" * 40)

        if left_knee["valid"]:

            geometric_angle = (
                left_knee["angle"]
            )

            flexion_angle = (
                180.0 - geometric_angle
            )

            print(
                f"Geometric angle : "
                f"{geometric_angle:.2f}°"
            )

            print(
                f"Flexion angle   : "
                f"{flexion_angle:.2f}°"
            )

            print(
                f"Confidence      : "
                f"{left_knee['confidence']:.3f}"
            )

            print(
                "Valid           : True"
            )

        else:

            print(
                "INVALID - insufficient confidence"
            )

        # ----------------------------------------------------
        # RIGHT KNEE
        # ----------------------------------------------------

        print("\nRIGHT KNEE")
        print("-" * 40)

        if right_knee["valid"]:

            geometric_angle = (
                right_knee["angle"]
            )

            flexion_angle = (
                180.0 - geometric_angle
            )

            print(
                f"Geometric angle : "
                f"{geometric_angle:.2f}°"
            )

            print(
                f"Flexion angle   : "
                f"{flexion_angle:.2f}°"
            )

            print(
                f"Confidence      : "
                f"{right_knee['confidence']:.3f}"
            )

            print(
                "Valid           : True"
            )

        else:

            print(
                "INVALID - insufficient confidence"
            )

        # ====================================================
        # INTERPRETATION
        # ====================================================

        print("\n" + "=" * 70)
        print("STRAIGHT-KNEE VALIDATION")
        print("=" * 70)

        print("\nExpected:")
        print("Approximately 0° flexion")

        print("\nImportant:")
        print(
            "This photograph is a visual sanity check."
        )

        print(
            "It does NOT contain motion-capture ground truth."
        )

        print(
            "Therefore, its difference from 0° "
            "cannot be treated as the true measurement error."
        )

        print("\n" + "=" * 70)
        print("VALIDATION COMPLETED")
        print("=" * 70)

    finally:

        detector.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()


