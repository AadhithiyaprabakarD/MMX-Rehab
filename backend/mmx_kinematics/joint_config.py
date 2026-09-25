"""
MMX Joint Configuration

Defines anatomical joint relationships using MediaPipe
landmark indices.

Each joint is represented as:

    proximal landmark
    joint landmark
    distal landmark
"""


JOINT_CONFIG = {

    # ========================================================
    # LOWER BODY
    # ========================================================

    "left_knee": {
        "type": "knee",
        "side": "left",
        "landmarks": (23, 25, 27),
    },

    "right_knee": {
        "type": "knee",
        "side": "right",
        "landmarks": (24, 26, 28),
    },

    "left_hip": {
        "type": "hip",
        "side": "left",
        "landmarks": (11, 23, 25),
    },

    "right_hip": {
        "type": "hip",
        "side": "right",
        "landmarks": (12, 24, 26),
    },

    # ========================================================
    # UPPER BODY
    # ========================================================

    "left_elbow": {
        "type": "elbow",
        "side": "left",
        "landmarks": (11, 13, 15),
    },

    "right_elbow": {
        "type": "elbow",
        "side": "right",
        "landmarks": (12, 14, 16),
    },

    "left_shoulder": {
        "type": "shoulder",
        "side": "left",
        "landmarks": (13, 11, 23),
    },

    "right_shoulder": {
        "type": "shoulder",
        "side": "right",
        "landmarks": (14, 12, 24),
    },

    # ========================================================
    # ANKLES
    # ========================================================

    "left_ankle": {
        "type": "ankle",
        "side": "left",
        "landmarks": (25, 27, 31),
    },

    "right_ankle": {
        "type": "ankle",
        "side": "right",
        "landmarks": (26, 28, 32),
    },
}


def get_joint_config(
    joint_name
):
    """
    Return configuration for one joint.
    """

    if joint_name not in JOINT_CONFIG:

        raise ValueError(
            f"Unknown joint: {joint_name}"
        )

    return JOINT_CONFIG[
        joint_name
    ]


def get_all_joint_names():
    """
    Return all configured joint names.
    """

    return list(
        JOINT_CONFIG.keys()
    )