from .joint_angles import calculate_joint_angle_with_confidence


def get_landmark(landmarks, name):
    """
    Retrieve a landmark by name.

    Supports:
    - dictionary: {"left_shoulder": landmark}
    - object with attributes: landmarks.left_shoulder
    """

    if isinstance(landmarks, dict):
        return landmarks.get(name)

    return getattr(landmarks, name, None)


def calculate_measurement(
    landmarks,
    landmark_names,
    min_visibility=0.60
):
    """
    Calculate one generic 3D joint measurement.

    landmark_names must contain:
        [A, B, C]

    where B is the joint being measured.
    """

    if len(landmark_names) != 3:
        raise ValueError(
            "landmark_names must contain exactly 3 landmarks"
        )

    A_name, B_name, C_name = landmark_names

    A = get_landmark(landmarks, A_name)
    B = get_landmark(landmarks, B_name)
    C = get_landmark(landmarks, C_name)

    if A is None or B is None or C is None:
        return {
            "angle": None,
            "confidence": 0.0,
            "valid": False,
            "reason": "missing_landmark"
        }

    result = calculate_joint_angle_with_confidence(
        A,
        B,
        C,
        min_visibility=min_visibility
    )

    return {
        "angle": result["angle"],
        "confidence": result["confidence"],
        "valid": result["valid"],
        "reason": (
            "valid"
            if result["valid"]
            else "low_confidence"
        )
    }


def calculate_exercise_measurement(
    landmarks,
    definition,
    min_visibility=0.60
):
    """
    Calculate the primary measurement for a single-joint exercise.
    """

    return calculate_measurement(
        landmarks,
        definition.landmarks,
        min_visibility
    )


def calculate_multi_joint_measurements(
    landmarks,
    definition,
    min_visibility=0.60
):
    """
    Calculate all joint measurements for a multi-joint exercise.

    Returns:
        {
            "left_knee": {...},
            "right_knee": {...},
            "left_hip": {...},
            "right_hip": {...}
        }
    """

    measurements = {}

    for measurement in definition.measurements:
        measurements[measurement.name] = calculate_measurement(
            landmarks,
            measurement.landmarks,
            min_visibility
        )

    return measurements