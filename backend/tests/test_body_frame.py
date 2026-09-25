import math


# ============================================================
# VECTOR OPERATIONS
# ============================================================

def subtract(a, b):
    return tuple(
        x - y
        for x, y in zip(a, b)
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


def magnitude(v):
    return math.sqrt(
        sum(
            x * x
            for x in v
        )
    )


def normalize(v):

    length = magnitude(v)

    if length < 1e-12:
        raise ValueError(
            "Cannot normalize zero vector."
        )

    return tuple(
        x / length
        for x in v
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
# BODY FRAME CONSTRUCTION
# ============================================================

def build_body_frame(
    left_shoulder,
    right_shoulder,
    left_hip,
    right_hip
):
    """
    Construct an approximate anatomical body frame.

    x_axis:
        Left-right direction across pelvis.

    y_axis:
        Upward direction estimated from pelvis
        toward shoulders.

    z_axis:
        Anterior/posterior direction obtained
        using the cross product.

    The three axes form an orthonormal frame.
    """

    # --------------------------------------------------------
    # LEFT-RIGHT PELVIS AXIS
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
            left_hip[0]
            +
            right_hip[0]
        ) / 2.0,

        (
            left_hip[1]
            +
            right_hip[1]
        ) / 2.0,

        (
            left_hip[2]
            +
            right_hip[2]
        ) / 2.0
    )

    # --------------------------------------------------------
    # SHOULDER CENTER
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # VERTICAL / TORSO AXIS
    # --------------------------------------------------------

    torso_vector = subtract(
        shoulder_center,
        pelvis_center
    )

    y_axis = normalize(
        torso_vector
    )

    # --------------------------------------------------------
    # ORTHOGONALIZE Y AGAINST X
    # --------------------------------------------------------

    y_component_on_x = (
        dot(y_axis, x_axis)
    )

    y_axis = subtract(
        y_axis,
        (
            x_axis[0] * y_component_on_x,
            x_axis[1] * y_component_on_x,
            x_axis[2] * y_component_on_x
        )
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

    # Recalculate y to guarantee orthogonality.
    y_axis = normalize(
        cross(
            z_axis,
            x_axis
        )
    )

    return {
        "x_axis": x_axis,
        "y_axis": y_axis,
        "z_axis": z_axis,
        "pelvis_center": pelvis_center,
        "shoulder_center": shoulder_center
    }


# ============================================================
# ORTHONORMALITY CHECK
# ============================================================

def check_orthonormal(frame):

    x = frame["x_axis"]
    y = frame["y_axis"]
    z = frame["z_axis"]

    print(
        f"x · y = {dot(x, y):.8f}"
    )

    print(
        f"x · z = {dot(x, z):.8f}"
    )

    print(
        f"y · z = {dot(y, z):.8f}"
    )

    print(
        f"|x| = {magnitude(x):.8f}"
    )

    print(
        f"|y| = {magnitude(y):.8f}"
    )

    print(
        f"|z| = {magnitude(z):.8f}"
    )

    tolerance = 1e-6

    assert abs(dot(x, y)) < tolerance
    assert abs(dot(x, z)) < tolerance
    assert abs(dot(y, z)) < tolerance

    assert abs(magnitude(x) - 1.0) < tolerance
    assert abs(magnitude(y) - 1.0) < tolerance
    assert abs(magnitude(z) - 1.0) < tolerance


# ============================================================
# SYNTHETIC BODY TEST
# ============================================================

def test_standard_upright_body():

    left_shoulder = (
        -0.20,
        0.60,
        0.0
    )

    right_shoulder = (
        0.20,
        0.60,
        0.0
    )

    left_hip = (
        -0.15,
        0.0,
        0.0
    )

    right_hip = (
        0.15,
        0.0,
        0.0
    )

    frame = build_body_frame(
        left_shoulder,
        right_shoulder,
        left_hip,
        right_hip
    )

    print(
        "\nSTANDARD UPRIGHT BODY"
    )

    print("-" * 70)

    print(
        f"x-axis: {frame['x_axis']}"
    )

    print(
        f"y-axis: {frame['y_axis']}"
    )

    print(
        f"z-axis: {frame['z_axis']}"
    )

    check_orthonormal(
        frame
    )


# ============================================================
# ROTATED BODY TEST
# ============================================================

def rotate_z(point, angle_degrees):

    theta = math.radians(
        angle_degrees
    )

    x = point[0]
    y = point[1]
    z = point[2]

    rotated_x = (
        x * math.cos(theta)
        -
        y * math.sin(theta)
    )

    rotated_y = (
        x * math.sin(theta)
        +
        y * math.cos(theta)
    )

    return (
        rotated_x,
        rotated_y,
        z
    )


def test_rotated_body():

    points = {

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

    angle = 30.0

    rotated = {}

    for name, point in points.items():

        rotated[name] = rotate_z(
            point,
            angle
        )

    frame = build_body_frame(
        rotated["left_shoulder"],
        rotated["right_shoulder"],
        rotated["left_hip"],
        rotated["right_hip"]
    )

    print(
        "\nROTATED BODY — 30°"
    )

    print("-" * 70)

    print(
        f"x-axis: {frame['x_axis']}"
    )

    print(
        f"y-axis: {frame['y_axis']}"
    )

    print(
        f"z-axis: {frame['z_axis']}"
    )

    check_orthonormal(
        frame
    )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX ANATOMICAL BODY FRAME VALIDATION")
    print("=" * 80)

    test_standard_upright_body()

    test_rotated_body()

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL BODY FRAME TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()