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
# VECTOR FUNCTIONS
# ============================================================

def to_vector(point):
    """
    Convert either a Landmark3D object or a 3D tuple
    into a standard (x, y, z) tuple.
    """

    if hasattr(point, "x"):

        return (
            float(point.x),
            float(point.y),
            float(point.z)
        )

    return (
        float(point[0]),
        float(point[1]),
        float(point[2])
    )


def subtract(a, b):

    a = to_vector(a)
    b = to_vector(b)

    return (
        a[0] - b[0],
        a[1] - b[1],
        a[2] - b[2]
    )


def add(a, b):

    a = to_vector(a)
    b = to_vector(b)

    return (
        a[0] + b[0],
        a[1] + b[1],
        a[2] + b[2]
    )


def multiply(v, scalar):

    v = to_vector(v)

    return (
        v[0] * scalar,
        v[1] * scalar,
        v[2] * scalar
    )


def dot(a, b):

    a = to_vector(a)
    b = to_vector(b)

    return (
        a[0] * b[0]
        +
        a[1] * b[1]
        +
        a[2] * b[2]
    )


def cross(a, b):

    a = to_vector(a)
    b = to_vector(b)

    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    )


def magnitude(v):

    v = to_vector(v)

    return math.sqrt(
        v[0] ** 2
        +
        v[1] ** 2
        +
        v[2] ** 2
    )


def normalize(v):

    v = to_vector(v)

    length = magnitude(v)

    if length < 1e-12:

        raise ValueError(
            "Cannot normalize a zero vector."
        )

    return (
        v[0] / length,
        v[1] / length,
        v[2] / length
    )

# ============================================================
# ANGLE BETWEEN VECTORS
# ============================================================

def angle_between(v1, v2):

    v1 = normalize(v1)
    v2 = normalize(v2)

    cosine = dot(v1, v2)

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    return math.degrees(
        math.acos(cosine)
    )


# ============================================================
# BODY FRAME
# ============================================================

def build_body_frame(
    left_shoulder,
    right_shoulder,
    left_hip,
    right_hip
):
    """
    Construct an orthonormal anatomical body frame.

    x-axis:
        Left-right direction.

    y-axis:
        Upward torso direction.

    z-axis:
        Orthogonal body-depth direction.
    """

    # --------------------------------------------------------
    # LEFT-RIGHT AXIS
    # --------------------------------------------------------

    pelvis_lr = subtract(
        right_hip,
        left_hip
    )

    x_axis = normalize(
        pelvis_lr
    )

    # --------------------------------------------------------
    # PELVIS CENTER
    # --------------------------------------------------------

    pelvis_center = (
        (
            left_hip.x
            +
            right_hip.x
        ) / 2.0,

        (
            left_hip.y
            +
            right_hip.y
        ) / 2.0,

        (
            left_hip.z
            +
            right_hip.z
        ) / 2.0
    )

    # --------------------------------------------------------
    # SHOULDER CENTER
    # --------------------------------------------------------

    shoulder_center = (
        (
            left_shoulder.x
            +
            right_shoulder.x
        ) / 2.0,

        (
            left_shoulder.y
            +
            right_shoulder.y
        ) / 2.0,

        (
            left_shoulder.z
            +
            right_shoulder.z
        ) / 2.0
    )

    # --------------------------------------------------------
    # TORSO AXIS
    # --------------------------------------------------------

    torso = subtract(
        shoulder_center,
        pelvis_center
    )

    # --------------------------------------------------------
    # ORTHOGONALIZE TORSO AGAINST X
    # --------------------------------------------------------

    torso_projection = multiply(
        x_axis,
        dot(torso, x_axis)
    )

    y_axis = subtract(
        torso,
        torso_projection
    )

    y_axis = normalize(
        y_axis
    )

    # --------------------------------------------------------
    # THIRD AXIS
    # --------------------------------------------------------

    z_axis = normalize(
        cross(
            x_axis,
            y_axis
        )
    )

    # Re-orthogonalize Y.
    y_axis = normalize(
        cross(
            z_axis,
            x_axis
        )
    )

    return {
        "x": x_axis,
        "y": y_axis,
        "z": z_axis
    }


# ============================================================
# PROJECT VECTOR INTO PLANE
# ============================================================

def project_to_plane(
    vector,
    plane_normal
):
    """
    Remove the component of vector along
    the plane normal.
    """

    normal = normalize(
        plane_normal
    )

    component = multiply(
        normal,
        dot(vector, normal)
    )

    return subtract(
        vector,
        component
    )


# ============================================================
# ANATOMICAL KNEE FLEXION
# ============================================================

def calculate_anatomical_knee_flexion(
    hip,
    knee,
    ankle,
    plane_normal
):
    """
    Calculate knee flexion after projecting
    femur and tibia onto the anatomical plane.
    """

    femur = subtract(
        hip,
        knee
    )

    tibia = subtract(
        ankle,
        knee
    )

    femur_projected = project_to_plane(
        femur,
        plane_normal
    )

    tibia_projected = project_to_plane(
        tibia,
        plane_normal
    )

    geometric_angle = angle_between(
        femur_projected,
        tibia_projected
    )

    flexion = (
        180.0 - geometric_angle
    )

    return flexion


# ============================================================
# 2D IMAGE ANGLE
# ============================================================

def calculate_2d_angle(A, B, C):

    v1 = (
        A.x - B.x,
        A.y - B.y
    )

    v2 = (
        C.x - B.x,
        C.y - B.y
    )

    norm1 = math.sqrt(
        v1[0] ** 2
        +
        v1[1] ** 2
    )

    norm2 = math.sqrt(
        v2[0] ** 2
        +
        v2[1] ** 2
    )

    if norm1 < 1e-12 or norm2 < 1e-12:
        return None

    cosine = (
        v1[0] * v2[0]
        +
        v1[1] * v2[1]
    ) / (
        norm1 * norm2
    )

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    return math.degrees(
        math.acos(cosine)
    )


# ============================================================
# 3D RAW ANGLE
# ============================================================

def calculate_3d_flexion(
    hip,
    knee,
    ankle
):

    femur = subtract(
        hip,
        knee
    )

    tibia = subtract(
        ankle,
        knee
    )

    geometric = angle_between(
        femur,
        tibia
    )

    return 180.0 - geometric


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 90)
    print("MMX REAL ANATOMICAL KNEE VALIDATION")
    print("=" * 90)

    print(
        f"\nImage:\n{IMAGE_PATH}"
    )

    # --------------------------------------------------------
    # FILE CHECKS
    # --------------------------------------------------------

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
        # IMAGE LANDMARKS
        # ----------------------------------------------------

        image_landmarks = (
            result.pose_landmarks[0]
        )

        # ----------------------------------------------------
        # WORLD LANDMARKS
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

        # ====================================================
        # BODY FRAME
        # ====================================================

        frame = build_body_frame(

            landmarks[11],   # left shoulder
            landmarks[12],   # right shoulder
            landmarks[23],   # left hip
            landmarks[24]    # right hip
        )

        print(
            "\n" + "=" * 90
        )

        print(
            "ANATOMICAL BODY FRAME"
        )

        print(
            "=" * 90
        )

        print(
            f"\nX axis: {frame['x']}"
        )

        print(
            f"Y axis: {frame['y']}"
        )

        print(
            f"Z axis: {frame['z']}"
        )

        # ====================================================
        # LEFT KNEE
        # ====================================================

        left_2d_geometric = calculate_2d_angle(

            image_landmarks[23],
            image_landmarks[25],
            image_landmarks[27]
        )

        left_2d_flexion = (
            180.0
            -
            left_2d_geometric
        )

        left_3d_flexion = (
            calculate_3d_flexion(

                landmarks[23],
                landmarks[25],
                landmarks[27]
            )
        )

        left_anatomical = (
            calculate_anatomical_knee_flexion(

                landmarks[23],
                landmarks[25],
                landmarks[27],

                frame["z"]
            )
        )

        # ====================================================
        # RIGHT KNEE
        # ====================================================

        right_2d_geometric = calculate_2d_angle(

            image_landmarks[24],
            image_landmarks[26],
            image_landmarks[28]
        )

        right_2d_flexion = (
            180.0
            -
            right_2d_geometric
        )

        right_3d_flexion = (
            calculate_3d_flexion(

                landmarks[24],
                landmarks[26],
                landmarks[28]
            )
        )

        right_anatomical = (
            calculate_anatomical_knee_flexion(

                landmarks[24],
                landmarks[26],
                landmarks[28],

                frame["z"]
            )
        )

        # ====================================================
        # RESULTS
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "KNEE COMPARISON"
        )

        print(
            "=" * 90
        )

        print(
            "\nLEFT KNEE"
        )

        print(
            "-" * 70
        )

        print(
            f"2D flexion              : "
            f"{left_2d_flexion:.2f}°"
        )

        print(
            f"Raw 3D flexion          : "
            f"{left_3d_flexion:.2f}°"
        )

        print(
            f"Anatomical-frame flexion: "
            f"{left_anatomical:.2f}°"
        )

        print(
            "\nRIGHT KNEE"
        )

        print(
            "-" * 70
        )

        print(
            f"2D flexion              : "
            f"{right_2d_flexion:.2f}°"
        )

        print(
            f"Raw 3D flexion          : "
            f"{right_3d_flexion:.2f}°"
        )

        print(
            f"Anatomical-frame flexion: "
            f"{right_anatomical:.2f}°"
        )

        # ====================================================
        # DIFFERENCES
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "COMPARISON"
        )

        print(
            "=" * 90
        )

        print(
            f"\nLeft:"
        )

        print(
            f"  |Anatomical - 2D| = "
            f"{abs(left_anatomical - left_2d_flexion):.2f}°"
        )

        print(
            f"  |Raw 3D - 2D|     = "
            f"{abs(left_3d_flexion - left_2d_flexion):.2f}°"
        )

        print(
            f"\nRight:"
        )

        print(
            f"  |Anatomical - 2D| = "
            f"{abs(right_anatomical - right_2d_flexion):.2f}°"
        )

        print(
            f"  |Raw 3D - 2D|     = "
            f"{abs(right_3d_flexion - right_2d_flexion):.2f}°"
        )

        # ====================================================
        # IMPORTANT INTERPRETATION
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "INTERPRETATION"
        )

        print(
            "=" * 90
        )

        print(
            "\nThe anatomical-frame result is being"
        )

        print(
            "evaluated against the image-space result"
        )

        print(
            "only as a consistency check."
        )

        print(
            "\nThe 2D result is NOT treated as"
        )

        print(
            "clinical ground truth."
        )

        print(
            "\nA ground-truth validation dataset will"
        )

        print(
            "be required before claiming measurement"
        )

        print(
            "accuracy for real patients."
        )

        print(
            "\n" + "=" * 90
        )

        print(
            "VALIDATION COMPLETED"
        )

        print(
            "=" * 90
        )

    finally:

        detector.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()