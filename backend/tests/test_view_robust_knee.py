import math


# ============================================================
# VECTOR UTILITIES
# ============================================================

def add(a, b):
    return (
        a[0] + b[0],
        a[1] + b[1],
        a[2] + b[2]
    )


def subtract(a, b):
    return (
        a[0] - b[0],
        a[1] - b[1],
        a[2] - b[2]
    )


def multiply(v, s):
    return (
        v[0] * s,
        v[1] * s,
        v[2] * s
    )


def dot(a, b):
    return (
        a[0] * b[0]
        +
        a[1] * b[1]
        +
        a[2] * b[2]
    )


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    )


def magnitude(v):
    return math.sqrt(
        v[0] ** 2
        +
        v[1] ** 2
        +
        v[2] ** 2
    )


def normalize(v):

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
# VECTOR ROTATION
# ============================================================

def rotate_z(point, angle_degrees):

    theta = math.radians(
        angle_degrees
    )

    c = math.cos(theta)
    s = math.sin(theta)

    x = point[0]
    y = point[1]
    z = point[2]

    return (
        c * x - s * y,
        s * x + c * y,
        z
    )


# ============================================================
# CREATE SYNTHETIC BODY
# ============================================================

def create_body():

    return {
        "left_shoulder": (
            -0.20,
            0.60,
            0.0
        ),

        "right_shoulder": (
            0.20,
            0.60,
            0.0
        ),

        "left_hip": (
            -0.15,
            0.0,
            0.0
        ),

        "right_hip": (
            0.15,
            0.0,
            0.0
        )
    }


# ============================================================
# CREATE KNEE
# ============================================================

def create_knee(
    side,
    flexion_degrees
):
    """
    Create a known knee configuration.

    0°   = straight
    30°  = mild flexion
    60°  = moderate flexion
    90°  = right-angle flexion
    """

    if side == "left":

        hip = (
            -0.15,
            0.0,
            0.0
        )

    else:

        hip = (
            0.15,
            0.0,
            0.0
        )

    knee = (
        hip[0],
        -0.40,
        0.0
    )

    theta = math.radians(
        flexion_degrees
    )

    # Straight shin points downward.
    shin_length = 0.40

    dx = (
        math.sin(theta)
        *
        shin_length
    )

    dy = (
        -math.cos(theta)
        *
        shin_length
    )

    ankle = (
        knee[0] + dx,
        knee[1] + dy,
        0.0
    )

    return (
        hip,
        knee,
        ankle
    )


# ============================================================
# BUILD ANATOMICAL BODY FRAME
# ============================================================

def build_body_frame(body):

    left_shoulder = body[
        "left_shoulder"
    ]

    right_shoulder = body[
        "right_shoulder"
    ]

    left_hip = body[
        "left_hip"
    ]

    right_hip = body[
        "right_hip"
    ]

    # --------------------------------------------------------
    # X AXIS
    # --------------------------------------------------------

    x_axis = normalize(
        subtract(
            right_hip,
            left_hip
        )
    )

    # --------------------------------------------------------
    # CENTERS
    # --------------------------------------------------------

    pelvis_center = multiply(
        add(
            left_hip,
            right_hip
        ),
        0.5
    )

    shoulder_center = multiply(
        add(
            left_shoulder,
            right_shoulder
        ),
        0.5
    )

    # --------------------------------------------------------
    # Y AXIS
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Z AXIS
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
    normal
):

    normal = normalize(
        normal
    )

    component = multiply(
        normal,
        dot(
            vector,
            normal
        )
    )

    return subtract(
        vector,
        component
    )


# ============================================================
# KNEE FLEXION
# ============================================================

def calculate_flexion(
    hip,
    knee,
    ankle,
    plane_normal
):

    femur = subtract(
        hip,
        knee
    )

    tibia = subtract(
        ankle,
        knee
    )

    femur = project_to_plane(
        femur,
        plane_normal
    )

    tibia = project_to_plane(
        tibia,
        plane_normal
    )

    femur = normalize(
        femur
    )

    tibia = normalize(
        tibia
    )

    cosine = dot(
        femur,
        tibia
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
# ROTATE COMPLETE BODY + KNEE
# ============================================================

def rotate_pose(
    body,
    knee_data,
    rotation
):

    rotated_body = {}

    for name, point in body.items():

        rotated_body[name] = rotate_z(
            point,
            rotation
        )

    hip, knee, ankle = knee_data

    rotated_knee = (
        rotate_z(hip, rotation),
        rotate_z(knee, rotation),
        rotate_z(ankle, rotation)
    )

    return (
        rotated_body,
        rotated_knee
    )


# ============================================================
# TEST ONE CONFIGURATION
# ============================================================

def test_configuration(
    body_rotation,
    expected_flexion
):

    body = create_body()

    original_knee = create_knee(
        "left",
        expected_flexion
    )

    rotated_body, rotated_knee = (
        rotate_pose(
            body,
            original_knee,
            body_rotation
        )
    )

    frame = build_body_frame(
        rotated_body
    )

    hip, knee, ankle = rotated_knee

    measured = calculate_flexion(
        hip,
        knee,
        ankle,
        frame["z"]
    )

    error = abs(
        measured
        -
        expected_flexion
    )

    print(
        f"{body_rotation:6.1f}° | "
        f"{expected_flexion:9.1f}° | "
        f"{measured:9.2f}° | "
        f"{error:8.2f}°"
    )

    return error


# ============================================================
# MAIN TEST
# ============================================================

def main():

    print("=" * 80)
    print("MMX VIEW-ROBUST KNEE VALIDATION")
    print("=" * 80)

    print(
        "\nKnown synthetic knee angles are tested"
    )

    print(
        "while the entire body is rotated."
    )

    print(
        "\nBody rotation | Expected | Measured | Error"
    )

    print("-" * 80)

    rotations = [
        0,
        15,
        30,
        45,
        60,
        90
    ]

    flexions = [
        0,
        30,
        60,
        90
    ]

    all_errors = []

    for rotation in rotations:

        for flexion in flexions:

            error = test_configuration(
                rotation,
                flexion
            )

            all_errors.append(
                error
            )

    # ========================================================
    # SUMMARY
    # ========================================================

    mean_error = (
        sum(all_errors)
        /
        len(all_errors)
    )

    max_error = max(
        all_errors
    )

    print(
        "\n" + "=" * 80
    )

    print(
        "VIEW-ROBUST VALIDATION SUMMARY"
    )

    print(
        "=" * 80
    )

    print(
        f"\nNumber of tests : "
        f"{len(all_errors)}"
    )

    print(
        f"Mean error      : "
        f"{mean_error:.6f}°"
    )

    print(
        f"Maximum error   : "
        f"{max_error:.6f}°"
    )

    # ========================================================
    # PASS / FAIL
    # ========================================================

    tolerance = 0.001

    if max_error <= tolerance:

        print(
            "\nALL VIEW-ROBUST TESTS PASSED"
        )

    else:

        print(
            "\nVIEW-ROBUST TEST FAILED"
        )

        raise AssertionError(
            "The view-robust knee calculation "
            "exceeded the mathematical tolerance."
        )

    print(
        "\n" + "=" * 80
    )


if __name__ == "__main__":
    main()