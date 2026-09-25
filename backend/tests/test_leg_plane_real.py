from pathlib import Path
import math

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)


# ============================================================
# PATHS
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
# VECTOR UTILITIES
# ============================================================

def to_vector(point):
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
        + a[1] * b[1]
        + a[2] * b[2]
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
        + v[1] ** 2
        + v[2] ** 2
    )


def normalize(v):
    v = to_vector(v)

    length = magnitude(v)

    if length < 1e-12:
        raise ValueError(
            "Cannot normalize zero vector."
        )

    return (
        v[0] / length,
        v[1] / length,
        v[2] / length
    )


# ============================================================
# ANGLE BETWEEN VECTORS
# ============================================================

def angle_between(a, b):

    a = normalize(a)
    b = normalize(b)

    cosine = dot(a, b)

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    return math.degrees(
        math.acos(cosine)
    )


# ============================================================
# PROJECT VECTOR ONTO PLANE
# ============================================================

def project_to_plane(
    vector,
    plane_normal
):
    """
    Remove the component perpendicular to the plane.
    """

    vector = to_vector(vector)
    normal = normalize(plane_normal)

    normal_component = multiply(
        normal,
        dot(vector, normal)
    )

    return subtract(
        vector,
        normal_component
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
    Build an orthonormal anatomical body frame.

    X = left/right
    Y = torso/vertical
    Z = body depth
    """

    x_axis = normalize(
        subtract(
            right_hip,
            left_hip
        )
    )

    left_hip_v = to_vector(left_hip)
    right_hip_v = to_vector(right_hip)

    left_shoulder_v = to_vector(
        left_shoulder
    )

    right_shoulder_v = to_vector(
        right_shoulder
    )

    pelvis_center = multiply(
        add(
            left_hip_v,
            right_hip_v
        ),
        0.5
    )

    shoulder_center = multiply(
        add(
            left_shoulder_v,
            right_shoulder_v
        ),
        0.5
    )

    torso = subtract(
        shoulder_center,
        pelvis_center
    )

    torso_lateral = multiply(
        x_axis,
        dot(
            torso,
            x_axis
        )
    )

    y_axis = normalize(
        subtract(
            torso,
            torso_lateral
        )
    )

    z_axis = normalize(
        cross(
            x_axis,
            y_axis
        )
    )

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
# LEG PLANE
# ============================================================

def build_leg_plane(
    hip,
    knee,
    ankle,
    body_frame
):
    """
    Estimate the plane containing the leg.

    The plane is defined using:

        thigh direction
        and
        body vertical direction

    The normal is:

        thigh × body_vertical

    This avoids assuming that the knee movement plane
    is always exactly the global/body-depth plane.
    """

    thigh = normalize(
        subtract(
            hip,
            knee
        )
    )

    body_vertical = body_frame["y"]

    plane_normal = cross(
        thigh,
        body_vertical
    )

    normal_length = magnitude(
        plane_normal
    )

    if normal_length < 1e-8:

        raise ValueError(
            "Leg plane is degenerate."
        )

    plane_normal = normalize(
        plane_normal
    )

    return plane_normal


# ============================================================
# LEG-PLANE KNEE FLEXION
# ============================================================

def calculate_leg_plane_flexion(
    hip,
    knee,
    ankle,
    body_frame
):

    thigh = subtract(
        hip,
        knee
    )

    shin = subtract(
        ankle,
        knee
    )

    plane_normal = build_leg_plane(
        hip,
        knee,
        ankle,
        body_frame
    )

    thigh_projected = project_to_plane(
        thigh,
        plane_normal
    )

    shin_projected = project_to_plane(
        shin,
        plane_normal
    )

    geometric_angle = angle_between(
        thigh_projected,
        shin_projected
    )

    flexion = (
        180.0
        -
        geometric_angle
    )

    return (
        flexion,
        plane_normal
    )


# ============================================================
# RAW 3D FLEXION
# ============================================================

def calculate_raw_3d_flexion(
    hip,
    knee,
    ankle
):

    thigh = subtract(
        hip,
        knee
    )

    shin = subtract(
        ankle,
        knee
    )

    geometric_angle = angle_between(
        thigh,
        shin
    )

    return (
        180.0
        -
        geometric_angle
    )


# ============================================================
# 2D FLEXION
# ============================================================

def calculate_2d_flexion(
    hip,
    knee,
    ankle
):

    v1 = (
        hip.x - knee.x,
        hip.y - knee.y
    )

    v2 = (
        ankle.x - knee.x,
        ankle.y - knee.y
    )

    norm1 = math.sqrt(
        v1[0] ** 2
        + v1[1] ** 2
    )

    norm2 = math.sqrt(
        v2[0] ** 2
        + v2[1] ** 2
    )

    if norm1 < 1e-12 or norm2 < 1e-12:
        raise ValueError(
            "Invalid 2D landmark vectors."
        )

    cosine = (
        v1[0] * v2[0]
        + v1[1] * v2[1]
    ) / (
        norm1 * norm2
    )

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    geometric_angle = math.degrees(
        math.acos(cosine)
    )

    return (
        180.0
        -
        geometric_angle
    )


# ============================================================
# PRINT PLANE
# ============================================================

def print_plane(
    name,
    normal
):

    print(
        f"{name:<20}"
        f"X={normal[0]: .6f}  "
        f"Y={normal[1]: .6f}  "
        f"Z={normal[2]: .6f}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 90)
    print("MMX REAL LEG-PLANE KNEE VALIDATION")
    print("=" * 90)

    print(
        f"\nImage:\n{IMAGE_PATH}"
    )

    # --------------------------------------------------------
    # CHECK FILES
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
    # DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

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

        image_landmarks = (
            result.pose_landmarks[0]
        )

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
        # BODY FRAME
        # ====================================================

        body_frame = build_body_frame(

            world_landmarks[11],
            world_landmarks[12],
            world_landmarks[23],
            world_landmarks[24]
        )

        print(
            "\n" + "=" * 90
        )

        print(
            "BODY FRAME"
        )

        print(
            "=" * 90
        )

        print(
            f"X axis: {body_frame['x']}"
        )

        print(
            f"Y axis: {body_frame['y']}"
        )

        print(
            f"Z axis: {body_frame['z']}"
        )

        # ====================================================
        # LEFT KNEE
        # ====================================================

        left_2d = calculate_2d_flexion(

            image_landmarks[23],
            image_landmarks[25],
            image_landmarks[27]
        )

        left_3d = calculate_raw_3d_flexion(

            world_landmarks[23],
            world_landmarks[25],
            world_landmarks[27]
        )

        left_leg_plane, left_plane_normal = (
            calculate_leg_plane_flexion(

                world_landmarks[23],
                world_landmarks[25],
                world_landmarks[27],

                body_frame
            )
        )

        # ====================================================
        # RIGHT KNEE
        # ====================================================

        right_2d = calculate_2d_flexion(

            image_landmarks[24],
            image_landmarks[26],
            image_landmarks[28]
        )

        right_3d = calculate_raw_3d_flexion(

            world_landmarks[24],
            world_landmarks[26],
            world_landmarks[28]
        )

        right_leg_plane, right_plane_normal = (
            calculate_leg_plane_flexion(

                world_landmarks[24],
                world_landmarks[26],
                world_landmarks[28],

                body_frame
            )
        )

        # ====================================================
        # RESULTS
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "KNEE ANGLE COMPARISON"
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
            f"2D flexion          : "
            f"{left_2d:.2f}°"
        )

        print(
            f"Raw 3D flexion      : "
            f"{left_3d:.2f}°"
        )

        print(
            f"Body-frame flexion  : "
            f"{left_leg_plane:.2f}°"
        )

        print(
            "\nRight movement-plane normal:"
        )

        print_plane(
            "Left leg plane",
            left_plane_normal
        )

        print(
            "\nRIGHT KNEE"
        )

        print(
            "-" * 70
        )

        print(
            f"2D flexion          : "
            f"{right_2d:.2f}°"
        )

        print(
            f"Raw 3D flexion      : "
            f"{right_3d:.2f}°"
        )

        print(
            f"Body-frame flexion  : "
            f"{right_leg_plane:.2f}°"
        )

        print(
            "\nRight movement-plane normal:"
        )

        print_plane(
            "Right leg plane",
            right_plane_normal
        )

        # ====================================================
        # DIFFERENCES
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "DIFFERENCES"
        )

        print(
            "=" * 90
        )

        print(
            f"\nLEFT"
        )

        print(
            f"Leg-plane vs 2D : "
            f"{abs(left_leg_plane - left_2d):.2f}°"
        )

        print(
            f"Raw 3D vs 2D    : "
            f"{abs(left_3d - left_2d):.2f}°"
        )

        print(
            f"\nRIGHT"
        )

        print(
            f"Leg-plane vs 2D : "
            f"{abs(right_leg_plane - right_2d):.2f}°"
        )

        print(
            f"Raw 3D vs 2D    : "
            f"{abs(right_3d - right_2d):.2f}°"
        )

        # ====================================================
        # IMPORTANT NOTE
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
            "\nThe 2D result is used only as a"
        )

        print(
            "visual consistency reference."
        )

        print(
            "\nIt is NOT clinical ground truth."
        )

        print(
            "\nThe leg-plane method will only be"
        )

        print(
            "integrated into MMX after further"
        )

        print(
            "validation on controlled poses."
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


if __name__ == "__main__":
    main()