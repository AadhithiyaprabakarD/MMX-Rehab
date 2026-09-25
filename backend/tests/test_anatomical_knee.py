import math


# ============================================================
# VECTOR UTILITIES
# ============================================================

def normalize(v):
    """
    Normalize a 3D vector.
    """

    magnitude = math.sqrt(
        sum(x * x for x in v)
    )

    if magnitude < 1e-12:
        raise ValueError(
            "Cannot normalize zero vector."
        )

    return tuple(
        x / magnitude
        for x in v
    )


def dot(a, b):
    return sum(
        x * y
        for x, y in zip(a, b)
    )


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0]
    )


def subtract(a, b):
    return tuple(
        x - y
        for x, y in zip(a, b)
    )


def add(a, b):
    return tuple(
        x + y
        for x, y in zip(a, b)
    )


def multiply(v, scalar):
    return tuple(
        x * scalar
        for x in v
    )


# ============================================================
# GENERAL 3D ANGLE
# ============================================================

def angle_between_vectors(v1, v2):
    """
    Return the smaller angle between two vectors.
    """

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
# ANATOMICAL PLANE PROJECTION
# ============================================================

def project_to_plane(vector, plane_normal):
    """
    Remove the component of a vector that is
    perpendicular to the anatomical plane.

    projection =
        vector - normal * dot(vector, normal)
    """

    plane_normal = normalize(
        plane_normal
    )

    perpendicular_component = multiply(
        plane_normal,
        dot(vector, plane_normal)
    )

    return subtract(
        vector,
        perpendicular_component
    )


# ============================================================
# ANATOMICAL KNEE FLEXION
# ============================================================

def anatomical_knee_flexion(
    hip,
    knee,
    ankle,
    plane_normal
):
    """
    Calculate knee flexion after projecting the
    femur and tibia onto an anatomical movement plane.

    The returned value is:

        0°   = fully extended
        90°  = approximately right-angle flexion
        120° = deeper flexion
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

    geometric_angle = angle_between_vectors(
        femur_projected,
        tibia_projected
    )

    flexion = (
        180.0 - geometric_angle
    )

    return flexion


# ============================================================
# SYNTHETIC KNEE GENERATOR
# ============================================================

def create_knee_pose(
    flexion_degrees,
    thigh_length=1.0,
    shin_length=1.0
):
    """
    Create a synthetic knee configuration.

    The knee is fixed at the origin.

    The femur points upward.

    The tibia is rotated by the requested
    flexion angle within the sagittal X-Y plane.
    """

    theta = math.radians(
        flexion_degrees
    )

    hip = (
        0.0,
        thigh_length,
        0.0
    )

    knee = (
        0.0,
        0.0,
        0.0
    )

    ankle = (
        math.sin(theta) * shin_length,
        -math.cos(theta) * shin_length,
        0.0
    )

    return (
        hip,
        knee,
        ankle
    )


# ============================================================
# BODY ANATOMICAL FRAME
# ============================================================

def create_sagittal_plane_normal():
    """
    For this controlled synthetic test:

        X = left/right
        Y = vertical
        Z = depth

    The sagittal plane is X-Y.

    Therefore its normal is along Z.
    """

    return (
        0.0,
        0.0,
        1.0
    )


# ============================================================
# TEST ONE POSE
# ============================================================

def test_pose(
    expected_flexion,
    plane_normal
):

    hip, knee, ankle = (
        create_knee_pose(
            expected_flexion
        )
    )

    femur = subtract(
        hip,
        knee
    )

    tibia = subtract(
        ankle,
        knee
    )

    raw_geometric = (
        angle_between_vectors(
            femur,
            tibia
        )
    )

    raw_flexion = (
        180.0 - raw_geometric
    )

    anatomical_flexion = (
        anatomical_knee_flexion(
            hip,
            knee,
            ankle,
            plane_normal
        )
    )

    raw_error = abs(
        raw_flexion
        -
        expected_flexion
    )

    anatomical_error = abs(
        anatomical_flexion
        -
        expected_flexion
    )

    print(
        f"{expected_flexion:7.1f}° | "
        f"{raw_flexion:10.2f}° | "
        f"{anatomical_flexion:14.2f}° | "
        f"{raw_error:9.2f}° | "
        f"{anatomical_error:12.2f}°"
    )

    return anatomical_error


# ============================================================
# MAIN TEST
# ============================================================

def main():

    print("=" * 90)
    print("MMX ANATOMICAL KNEE VALIDATION")
    print("=" * 90)

    print(
        "\nTesting controlled synthetic knee poses."
    )

    print(
        "\nExpected values are known exactly."
    )

    print(
        "\n" +
        "Expected | Raw Flexion | Anatomical Flexion | "
        "Raw Error | Anatomical Error"
    )

    print("-" * 90)

    plane_normal = (
        create_sagittal_plane_normal()
    )

    test_angles = [
        0,
        30,
        45,
        60,
        90,
        120
    ]

    errors = []

    for expected in test_angles:

        error = test_pose(
            expected,
            plane_normal
        )

        errors.append(
            error
        )

    # ========================================================
    # SUMMARY
    # ========================================================

    max_error = max(
        errors
    )

    mean_error = (
        sum(errors)
        /
        len(errors)
    )

    print(
        "\n" + "=" * 90
    )

    print(
        "ANATOMICAL METHOD SUMMARY"
    )

    print(
        "=" * 90
    )

    print(
        f"\nMean absolute error : "
        f"{mean_error:.6f}°"
    )

    print(
        f"Maximum error       : "
        f"{max_error:.6f}°"
    )

    # ========================================================
    # PASS / FAIL
    # ========================================================

    tolerance = 0.001

    if max_error <= tolerance:

        print(
            "\nALL ANATOMICAL KNEE TESTS PASSED"
        )

    else:

        print(
            "\nANATOMICAL KNEE TEST FAILED"
        )

        raise AssertionError(
            "Anatomical knee calculation "
            "exceeded the allowed tolerance."
        )

    print(
        "\n" + "=" * 90
    )


if __name__ == "__main__":
    main()