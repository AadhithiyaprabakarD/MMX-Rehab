"""
MMX Anatomical Metrics

Converts raw geometric joint angles into
joint-specific rehabilitation metrics.

Important:
    Geometric angle and anatomical movement are
    deliberately kept separate.

Only knee and elbow currently use the validated
flexion convention.

Hip, shoulder, and ankle are reported as
geometric measurements until their movement-plane
definitions are independently validated.
"""


def calculate_knee_flexion(
    geometric_angle
):
    """
    Knee convention:

        180° geometric = 0° flexion
          90° geometric = 90° flexion

    Therefore:

        flexion = 180 - geometric
    """

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


def calculate_elbow_flexion(
    geometric_angle
):
    """
    Elbow convention:

        180° geometric = 0° flexion
          90° geometric = 90° flexion
    """

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


def calculate_hip_metric(
    geometric_angle
):
    """
    Hip geometric measurement.

    The current implementation deliberately does
    NOT label this as clinical hip flexion.

    A validated movement-plane model is required
    before assigning a clinical interpretation.
    """

    if geometric_angle is None:
        return None

    return float(
        geometric_angle
    )


def calculate_shoulder_metric(
    geometric_angle
):
    """
    Shoulder geometric measurement.

    This is currently reported as geometry only.

    Shoulder flexion/abduction requires a defined
    anatomical reference frame and movement plane.
    """

    if geometric_angle is None:
        return None

    return float(
        geometric_angle
    )


def calculate_ankle_metric(
    geometric_angle
):
    """
    Ankle geometric measurement.

    This is currently reported as geometry only.

    Dorsiflexion/plantarflexion requires a validated
    anatomical movement-plane definition.
    """

    if geometric_angle is None:
        return None

    return float(
        geometric_angle
    )


def calculate_anatomical_metric(
    joint_type,
    geometric_angle
):
    """
    Dispatch to the appropriate joint-specific
    anatomical metric.

    Returns:

        {
            "metric": float or None,
            "metric_type": str
        }
    """

    if geometric_angle is None:

        return {
            "metric": None,
            "metric_type": None
        }

    if joint_type == "knee":

        return {
            "metric":
                calculate_knee_flexion(
                    geometric_angle
                ),
            "metric_type":
                "knee_flexion"
        }

    if joint_type == "elbow":

        return {
            "metric":
                calculate_elbow_flexion(
                    geometric_angle
                ),
            "metric_type":
                "elbow_flexion"
        }

    if joint_type == "hip":

        return {
            "metric":
                calculate_hip_metric(
                    geometric_angle
                ),
            "metric_type":
                "hip_geometric_angle"
        }

    if joint_type == "shoulder":

        return {
            "metric":
                calculate_shoulder_metric(
                    geometric_angle
                ),
            "metric_type":
                "shoulder_geometric_angle"
        }

    if joint_type == "ankle":

        return {
            "metric":
                calculate_ankle_metric(
                    geometric_angle
                ),
            "metric_type":
                "ankle_geometric_angle"
        }

    raise ValueError(
        f"Unsupported joint type: "
        f"{joint_type}"
    )