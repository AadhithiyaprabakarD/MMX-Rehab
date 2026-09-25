"""
MMX Generic Joint Calculator

Calculates geometric joint angles from any configured
three-landmark relationship.

This module is deliberately independent of:

    - exercise recognition
    - filtering
    - view assessment
    - measurement selection

It only performs joint geometry.
"""

from .joint_angles import (
    calculate_joint_angle_with_confidence
)

from .joint_config import (
    get_joint_config
)


def calculate_configured_joint(
    joint_name,
    landmarks,
    min_visibility=0.60
):
    """
    Calculate the geometric angle for a configured joint.

    Parameters
    ----------
    joint_name : str
        Name from JOINT_CONFIG.

    landmarks : list
        MediaPipe world landmarks converted to MMX landmarks.

    min_visibility : float
        Minimum confidence required.

    Returns
    -------
    dict
        Standardized joint measurement.
    """

    # --------------------------------------------------------
    # VALIDATE LANDMARK SET
    # --------------------------------------------------------

    if landmarks is None:

        return {
            "joint": joint_name,
            "angle": None,
            "confidence": 0.0,
            "valid": False,
            "reason": "No landmarks"
        }

    if len(landmarks) < 33:

        return {
            "joint": joint_name,
            "angle": None,
            "confidence": 0.0,
            "valid": False,
            "reason": "Incomplete landmark set"
        }

    # --------------------------------------------------------
    # GET CONFIGURATION
    # --------------------------------------------------------

    config = get_joint_config(
        joint_name
    )

    A_index, B_index, C_index = (
        config["landmarks"]
    )

    # --------------------------------------------------------
    # GET LANDMARKS
    # --------------------------------------------------------

    A = landmarks[A_index]
    B = landmarks[B_index]
    C = landmarks[C_index]

    # --------------------------------------------------------
    # CALCULATE GEOMETRIC ANGLE
    # --------------------------------------------------------

    result = (
        calculate_joint_angle_with_confidence(
            A,
            B,
            C,
            min_visibility
        )
    )

    # --------------------------------------------------------
    # STANDARDIZED RESULT
    # --------------------------------------------------------

    return {
        "joint": joint_name,

        "joint_type":
            config["type"],

        "side":
            config["side"],

        "angle":
            result["angle"],

        "confidence":
            result["confidence"],

        "valid":
            result["valid"]
    }


def calculate_all_configured_joints(
    landmarks,
    min_visibility=0.60
):
    """
    Calculate geometric angles for every configured joint.
    """

    from .joint_config import (
        get_all_joint_names
    )

    results = {}

    for joint_name in (
        get_all_joint_names()
    ):

        results[joint_name] = (
            calculate_configured_joint(
                joint_name,
                landmarks,
                min_visibility
            )
        )

    return results

