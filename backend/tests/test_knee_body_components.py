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
            "Cannot normalize zero vector."
        )

    return (
        v[0] / length,
        v[1] / length,
        v[2] / length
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

    # Left-right pelvis axis
    pelvis_lr = subtract(
        right_hip,
        left_hip
    )

    x_axis = normalize(
        pelvis_lr
    )

    # Pelvis center
    left_hip = to_vector(left_hip)
    right_hip = to_vector(right_hip)

    pelvis_center = (
        (left_hip[0] + right_hip[0]) / 2.0,
        (left_hip[1] + right_hip[1]) / 2.0,
        (left_hip[2] + right_hip[2]) / 2.0
    )

    # Shoulder center
    left_shoulder = to_vector(
        left_shoulder
    )

    right_shoulder = to_vector(
        right_shoulder
    )

    shoulder_center = (
        (
            left_shoulder[0]
            +
            right_shoulder[0]
        ) / 2.0,

        (
            left_shoulder[1]
            +
            right_shoulder[1]
        ) / 2.0,

        (
            left_shoulder[2]
            +
            right_shoulder[2]
        ) / 2.0
    )

    # Torso direction
    torso = subtract(
        shoulder_center,
        pelvis_center
    )

    # Remove lateral component
    torso_lateral = dot(
        torso,
        x_axis
    )

    y_axis = (
        torso[0] - x_axis[0] * torso_lateral,
        torso[1] - x_axis[1] * torso_lateral,
        torso[2] - x_axis[2] * torso_lateral
    )

    y_axis = normalize(
        y_axis
    )

    # Depth axis
    z_axis = normalize(
        (
            x_axis[1] * y_axis[2]
            -
            x_axis[2] * y_axis[1],

            x_axis[2] * y_axis[0]
            -
            x_axis[0] * y_axis[2],

            x_axis[0] * y_axis[1]
            -
            x_axis[1] * y_axis[0]
        )
    )

    return {
        "x": x_axis,
        "y": y_axis,
        "z": z_axis
    }


# ============================================================
# VECTOR COMPONENTS IN BODY FRAME
# ============================================================

def body_components(
    vector,
    frame
):

    vector = normalize(
        vector
    )

    return {
        "X": dot(
            vector,
            frame["x"]
        ),

        "Y": dot(
            vector,
            frame["y"]
        ),

        "Z": dot(
            vector,
            frame["z"]
        )
    }


# ============================================================
# ANGLE OF VECTOR RELATIVE TO BODY AXES
# ============================================================

def axis_angle(
    vector,
    axis
):

    vector = normalize(
        vector
    )

    axis = normalize(
        axis
    )

    cosine = dot(
        vector,
        axis
    )

    cosine = max(
        -1.0,
        min(1.0, cosine)
    )

    return math.degrees(
        math.acos(cosine)
    )


# ============================================================
# PRINT VECTOR
# ============================================================

def print_vector(
    name,
    vector
):

    vector = to_vector(
        vector
    )

    print(
        f"{name:<18}"
        f"X={vector[0]: .5f}  "
        f"Y={vector[1]: .5f}  "
        f"Z={vector[2]: .5f}"
    )


# ============================================================
# PRINT COMPONENTS
# ============================================================

def print_components(
    name,
    components
):

    print(
        f"{name:<18}"
        f"X={components['X']: .5f}  "
        f"Y={components['Y']: .5f}  "
        f"Z={components['Z']: .5f}"
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 90)
    print("MMX KNEE BODY COMPONENT ANALYSIS")
    print("=" * 90)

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

            landmarks[11],  # Left shoulder
            landmarks[12],  # Right shoulder
            landmarks[23],  # Left hip
            landmarks[24]   # Right hip
        )

        print(
            "\n" + "=" * 90
        )

        print(
            "BODY COORDINATE FRAME"
        )

        print(
            "=" * 90
        )

        print_vector(
            "X axis",
            frame["x"]
        )

        print_vector(
            "Y axis",
            frame["y"]
        )

        print_vector(
            "Z axis",
            frame["z"]
        )

        # ====================================================
        # LEFT LEG
        # ====================================================

        left_thigh = subtract(
            landmarks[25],   # Knee
            landmarks[23]    # Hip
        )

        left_shin = subtract(
            landmarks[27],   # Ankle
            landmarks[25]    # Knee
        )

        left_thigh = normalize(
            left_thigh
        )

        left_shin = normalize(
            left_shin
        )

        left_thigh_components = (
            body_components(
                left_thigh,
                frame
            )
        )

        left_shin_components = (
            body_components(
                left_shin,
                frame
            )
        )

        # ====================================================
        # RIGHT LEG
        # ====================================================

        right_thigh = subtract(
            landmarks[26],   # Knee
            landmarks[24]    # Hip
        )

        right_shin = subtract(
            landmarks[28],   # Ankle
            landmarks[26]    # Knee
        )

        right_thigh = normalize(
            right_thigh
        )

        right_shin = normalize(
            right_shin
        )

        right_thigh_components = (
            body_components(
                right_thigh,
                frame
            )
        )

        right_shin_components = (
            body_components(
                right_shin,
                frame
            )
        )

        # ====================================================
        # LEFT KNEE OUTPUT
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "LEFT KNEE"
        )

        print(
            "=" * 90
        )

        print_vector(
            "Thigh vector",
            left_thigh
        )

        print_vector(
            "Shin vector",
            left_shin
        )

        print(
            "\nComponents in body frame:"
        )

        print_components(
            "Thigh",
            left_thigh_components
        )

        print_components(
            "Shin",
            left_shin_components
        )

        print(
            "\nAngles relative to body axes:"
        )

        print(
            f"Thigh vs X axis : "
            f"{axis_angle(left_thigh, frame['x']):.2f}°"
        )

        print(
            f"Thigh vs Y axis : "
            f"{axis_angle(left_thigh, frame['y']):.2f}°"
        )

        print(
            f"Thigh vs Z axis : "
            f"{axis_angle(left_thigh, frame['z']):.2f}°"
        )

        print(
            f"Shin vs X axis  : "
            f"{axis_angle(left_shin, frame['x']):.2f}°"
        )

        print(
            f"Shin vs Y axis  : "
            f"{axis_angle(left_shin, frame['y']):.2f}°"
        )

        print(
            f"Shin vs Z axis  : "
            f"{axis_angle(left_shin, frame['z']):.2f}°"
        )

        # ====================================================
        # RIGHT KNEE OUTPUT
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "RIGHT KNEE"
        )

        print(
            "=" * 90
        )

        print_vector(
            "Thigh vector",
            right_thigh
        )

        print_vector(
            "Shin vector",
            right_shin
        )

        print(
            "\nComponents in body frame:"
        )

        print_components(
            "Thigh",
            right_thigh_components
        )

        print_components(
            "Shin",
            right_shin_components
        )

        print(
            "\nAngles relative to body axes:"
        )

        print(
            f"Thigh vs X axis : "
            f"{axis_angle(right_thigh, frame['x']):.2f}°"
        )

        print(
            f"Thigh vs Y axis : "
            f"{axis_angle(right_thigh, frame['y']):.2f}°"
        )

        print(
            f"Thigh vs Z axis : "
            f"{axis_angle(right_thigh, frame['z']):.2f}°"
        )

        print(
            f"Shin vs X axis  : "
            f"{axis_angle(right_shin, frame['x']):.2f}°"
        )

        print(
            f"Shin vs Y axis  : "
            f"{axis_angle(right_shin, frame['y']):.2f}°"
        )

        print(
            f"Shin vs Z axis  : "
            f"{axis_angle(right_shin, frame['z']):.2f}°"
        )

        # ====================================================
        # SUMMARY
        # ====================================================

        print(
            "\n" + "=" * 90
        )

        print(
            "BODY COMPONENT ANALYSIS COMPLETED"
        )

        print(
            "=" * 90
        )

        print(
            "\nThese values will be used to determine"
        )

        print(
            "the correct anatomical movement plane."
        )

        print(
            "\nNo production MMX code was modified."
        )

        print(
            "=" * 90
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()