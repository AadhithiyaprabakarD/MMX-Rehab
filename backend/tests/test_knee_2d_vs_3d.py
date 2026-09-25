from pathlib import Path
import math

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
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
# 2D ANGLE CALCULATION
# ============================================================

def calculate_2d_angle(A, B, C):
    """
    Calculate angle ABC using only x and y coordinates.

    A = parent landmark
    B = joint
    C = child landmark
    """

    v1x = A.x - B.x
    v1y = A.y - B.y

    v2x = C.x - B.x
    v2y = C.y - B.y

    dot = (
        v1x * v2x
        +
        v1y * v2y
    )

    norm1 = math.sqrt(
        v1x * v1x
        +
        v1y * v1y
    )

    norm2 = math.sqrt(
        v2x * v2x
        +
        v2y * v2y
    )

    denominator = norm1 * norm2

    if denominator < 1e-8:
        return None

    cosine = dot / denominator

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    return math.degrees(
        math.acos(cosine)
    )


# ============================================================
# 3D ANGLE CALCULATION
# ============================================================

def calculate_3d_angle(A, B, C):
    """
    Calculate angle ABC using x, y and z coordinates.
    """

    v1x = A.x - B.x
    v1y = A.y - B.y
    v1z = A.z - B.z

    v2x = C.x - B.x
    v2y = C.y - B.y
    v2z = C.z - B.z

    dot = (
        v1x * v2x
        +
        v1y * v2y
        +
        v1z * v2z
    )

    norm1 = math.sqrt(
        v1x * v1x
        +
        v1y * v1y
        +
        v1z * v1z
    )

    norm2 = math.sqrt(
        v2x * v2x
        +
        v2y * v2y
        +
        v2z * v2z
    )

    denominator = norm1 * norm2

    if denominator < 1e-8:
        return None

    cosine = dot / denominator

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    return math.degrees(
        math.acos(cosine)
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX KNEE 2D VS 3D VALIDATION")
    print("=" * 80)

    print(
        f"\nImage:\n{IMAGE_PATH}"
    )

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"\nModel not found:\n{MODEL_PATH}"
        )

    if not IMAGE_PATH.exists():

        raise FileNotFoundError(
            f"\nImage not found:\n{IMAGE_PATH}"
        )

    # --------------------------------------------------------
    # CREATE DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ----------------------------------------------------
        # DETECT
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
        # IMAGE LANDMARKS
        # ----------------------------------------------------

        image_landmarks = (
            result.pose_landmarks[0]
        )

        # ----------------------------------------------------
        # WORLD LANDMARKS
        # ----------------------------------------------------

        world_landmarks = (
            extract_world_landmarks(
                result
            )
        )

        if world_landmarks is None:

            print(
                "\nERROR: World landmarks unavailable."
            )

            return

        # ====================================================
        # LEFT KNEE
        # ====================================================

        left_2d = calculate_2d_angle(
            image_landmarks[23],
            image_landmarks[25],
            image_landmarks[27]
        )

        left_3d = calculate_3d_angle(
            world_landmarks[23],
            world_landmarks[25],
            world_landmarks[27]
        )

        # ====================================================
        # RIGHT KNEE
        # ====================================================

        right_2d = calculate_2d_angle(
            image_landmarks[24],
            image_landmarks[26],
            image_landmarks[28]
        )

        right_3d = calculate_3d_angle(
            world_landmarks[24],
            world_landmarks[26],
            world_landmarks[28]
        )

        # ====================================================
        # RESULTS
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "KNEE ANGLE COMPARISON"
        )

        print(
            "=" * 80
        )

        print(
            "\nLEFT KNEE"
        )

        print(
            "-" * 50
        )

        print(
            f"2D geometric angle : "
            f"{left_2d:.2f}°"
        )

        print(
            f"3D geometric angle : "
            f"{left_3d:.2f}°"
        )

        print(
            f"2D flexion         : "
            f"{180.0 - left_2d:.2f}°"
        )

        print(
            f"3D flexion         : "
            f"{180.0 - left_3d:.2f}°"
        )

        print(
            "\nRIGHT KNEE"
        )

        print(
            "-" * 50
        )

        print(
            f"2D geometric angle : "
            f"{right_2d:.2f}°"
        )

        print(
            f"3D geometric angle : "
            f"{right_3d:.2f}°"
        )

        print(
            f"2D flexion         : "
            f"{180.0 - right_2d:.2f}°"
        )

        print(
            f"3D flexion         : "
            f"{180.0 - right_3d:.2f}°"
        )

        # ====================================================
        # DIFFERENCE
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "2D vs 3D DIFFERENCE"
        )

        print(
            "=" * 80
        )

        print(
            f"\nLeft knee difference : "
            f"{abs(left_2d - left_3d):.2f}°"
        )

        print(
            f"Right knee difference: "
            f"{abs(right_2d - right_3d):.2f}°"
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "INTERPRETATION"
        )

        print(
            "=" * 80
        )

        print(
            "\nThis test compares the same knee"
        )

        print(
            "using image-space 2D landmarks and"
        )

        print(
            "MediaPipe world 3D landmarks."
        )

        print(
            "\nA large difference indicates that"
        )

        print(
            "depth estimation is significantly"
        )

        print(
            "affecting the calculated angle."
        )

        print(
            "\nThis test does NOT establish clinical"
        )

        print(
            "accuracy or ground-truth error."
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "VALIDATION COMPLETED"
        )

        print(
            "=" * 80
        )

    finally:

        detector.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()