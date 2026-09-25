import cv2
import numpy as np


# ============================================================
# MMX COLORS - BGR FORMAT
# ============================================================

JOINT_COLORS = {
    "left_knee": (0, 215, 255),
    "right_knee": (0, 140, 255),

    "left_hip": (0, 220, 80),
    "right_hip": (0, 255, 255),

    "left_elbow": (255, 80, 180),
    "right_elbow": (180, 80, 255),

    "left_shoulder": (255, 180, 0),
    "right_shoulder": (0, 180, 255),

    "left_ankle": (0, 220, 80),
    "right_ankle": (0, 165, 255),
}


# ============================================================
# MEDIAPIPE POSE CONNECTIONS
# ============================================================

POSE_CONNECTIONS = [

    # Shoulders
    (11, 12),

    # Left arm
    (11, 13),
    (13, 15),

    # Right arm
    (12, 14),
    (14, 16),

    # Torso
    (11, 23),
    (12, 24),
    (23, 24),

    # Left leg
    (23, 25),
    (25, 27),

    # Right leg
    (24, 26),
    (26, 28),

    # Feet
    (27, 31),
    (28, 32),
]


# ============================================================
# DRAW SKELETON
# ============================================================

def draw_pose(
    image,
    landmarks,
    line_color=(255, 255, 255),
    line_thickness=2,
    point_radius=5
):
    """
    Draw the MMX pose skeleton.
    """

    output = image.copy()

    height, width = output.shape[:2]

    # --------------------------------------------------------
    # CONNECTIONS
    # --------------------------------------------------------

    for start_idx, end_idx in POSE_CONNECTIONS:

        if start_idx >= len(landmarks):
            continue

        if end_idx >= len(landmarks):
            continue

        start = landmarks[start_idx]
        end = landmarks[end_idx]

        x1 = int(start.x * width)
        y1 = int(start.y * height)

        x2 = int(end.x * width)
        y2 = int(end.y * height)

        cv2.line(
            output,
            (x1, y1),
            (x2, y2),
            line_color,
            line_thickness,
            cv2.LINE_AA
        )

    # --------------------------------------------------------
    # IMPORTANT LANDMARKS
    # --------------------------------------------------------

    important_landmarks = {
        11, 12,
        13, 14,
        15, 16,
        23, 24,
        25, 26,
        27, 28
    }

    for idx in important_landmarks:

        if idx >= len(landmarks):
            continue

        landmark = landmarks[idx]

        x = int(landmark.x * width)
        y = int(landmark.y * height)

        cv2.circle(
            output,
            (x, y),
            point_radius,
            (255, 255, 255),
            -1,
            cv2.LINE_AA
        )

    return output


# ============================================================
# JOINT LANDMARK INDICES
# ============================================================

JOINT_INDICES = {

    "left_knee": 25,
    "right_knee": 26,

    "left_hip": 23,
    "right_hip": 24,

    "left_elbow": 13,
    "right_elbow": 14,

    "left_shoulder": 11,
    "right_shoulder": 12,

    "left_ankle": 27,
    "right_ankle": 28,
}


# ============================================================
# GET JOINT PIXEL
# ============================================================

def get_joint_pixel(
    landmarks,
    joint_name,
    image_shape
):
    """
    Convert a MediaPipe landmark into pixel coordinates.
    """

    if joint_name not in JOINT_INDICES:
        return None

    index = JOINT_INDICES[joint_name]

    if index >= len(landmarks):
        return None

    landmark = landmarks[index]

    height, width = image_shape[:2]

    x = int(landmark.x * width)
    y = int(landmark.y * height)

    return x, y


# ============================================================
# BOX OVERLAP
# ============================================================

def _boxes_overlap(
    box_a,
    box_b,
    padding=6
):
    """
    Check whether two measurement boxes overlap.

    Accepts either:

        (x1, y1, x2, y2)

    or a stored position:

        (x, y)

    When a position is supplied, the box dimensions
    are inferred from the current measurement-box size.
    """

    # --------------------------------------------------------
    # BOX A
    # --------------------------------------------------------

    if len(box_a) == 2:

        ax1, ay1 = box_a

        ax2 = ax1 + 125
        ay2 = ay1 + 58

    else:

        ax1, ay1, ax2, ay2 = box_a

    # --------------------------------------------------------
    # BOX B
    # --------------------------------------------------------

    if len(box_b) == 2:

        bx1, by1 = box_b

        bx2 = bx1 + 125
        by2 = by1 + 58

    else:

        bx1, by1, bx2, by2 = box_b

    # --------------------------------------------------------
    # OVERLAP TEST
    # --------------------------------------------------------

    return not (
        ax2 + padding < bx1
        or
        ax1 - padding > bx2
        or
        ay2 + padding < by1
        or
        ay1 - padding > by2
    )


# ============================================================
# CANDIDATE BOX POSITIONS
# ============================================================

def _candidate_offsets(
    joint_name,
    box_width,
    box_height
):
    """
    Generate preferred positions for each joint.

    The first candidates are anatomically sensible.
    Later candidates are fallback positions used when
    another measurement box occupies the preferred area.
    """

    left = joint_name.startswith("left_")
    right = joint_name.startswith("right_")

    # --------------------------------------------------------
    # SHOULDERS
    # --------------------------------------------------------

    if "shoulder" in joint_name:

        if left:
            return [
                (-box_width - 25, -box_height - 20),
                (-box_width - 25, 10),
                (15, -box_height - 20),
                (-box_width - 25, -box_height - 80),
            ]

        return [
            (25, -box_height - 20),
            (25, 10),
            (-box_width - 25, -box_height - 20),
            (25, -box_height - 80),
        ]

    # --------------------------------------------------------
    # ELBOWS
    # --------------------------------------------------------

    if "elbow" in joint_name:

        if left:
            return [
                (-box_width - 25, -box_height // 2),
                (-box_width - 25, 15),
                (15, -box_height // 2),
                (-box_width - 25, -box_height - 20),
            ]

        return [
            (25, -box_height // 2),
            (25, 15),
            (-box_width - 25, -box_height // 2),
            (25, -box_height - 20),
        ]

    # --------------------------------------------------------
    # HIPS
    # --------------------------------------------------------

    if "hip" in joint_name:

        if left:
            return [
                (-box_width - 30, -box_height // 2),
                (-box_width - 30, 20),
                (15, -box_height // 2),
                (-box_width - 30, -box_height - 20),
            ]

        return [
            (30, -box_height // 2),
            (30, 20),
            (-box_width - 30, -box_height // 2),
            (30, -box_height - 20),
        ]

    # --------------------------------------------------------
    # KNEES
    # --------------------------------------------------------

    if "knee" in joint_name:

        if left:
            return [
                (-box_width - 30, -box_height // 2),
                (-box_width - 30, 20),
                (15, -box_height // 2),
                (-box_width - 30, -box_height - 20),
            ]

        return [
            (30, -box_height // 2),
            (30, 20),
            (-box_width - 30, -box_height // 2),
            (30, -box_height - 20),
        ]

    # --------------------------------------------------------
    # ANKLES
    # --------------------------------------------------------

    if "ankle" in joint_name:

        if left:
            return [
                (-box_width - 25, -box_height // 2),
                (-box_width - 25, -box_height - 10),
                (15, -box_height // 2),
                (-box_width - 25, 10),
            ]

        return [
            (25, -box_height // 2),
            (25, -box_height - 10),
            (-box_width - 25, -box_height // 2),
            (25, 10),
        ]

    return [
        (20, 20),
        (-box_width - 20, 20),
        (20, -box_height - 20),
        (-box_width - 20, -box_height - 20),
    ]


# ============================================================
# CALCULATE ALL BOX POSITIONS
# ============================================================

def calculate_measurement_box_positions(
    image,
    landmarks,
    measurements,
    box_width=125,
    box_height=58
):
    """
    Calculate non-overlapping measurement-box positions.

    The algorithm:

        1. Gets the real joint location.
        2. Generates several candidate positions.
        3. Rejects candidates outside the image.
        4. Rejects candidates overlapping existing boxes.
        5. Selects the best remaining candidate.
        6. Uses the least-overlapping candidate as fallback.

    Returns
    -------

    dict

        {
            joint_name:
                (box_x, box_y)
        }
    """

    height, width = image.shape[:2]

    positions = {}

    # --------------------------------------------------------
    # DRAWING PRIORITY
    #
    # Upper body first, then lower body.
    # --------------------------------------------------------

    priority = [
        "left_shoulder",
        "right_shoulder",

        "left_elbow",
        "right_elbow",

        "left_hip",
        "right_hip",

        "left_knee",
        "right_knee",

        "left_ankle",
        "right_ankle",
    ]

    ordered_joints = [
        joint
        for joint in priority
        if joint in measurements
    ]

    # Add anything not in the standard order.
    ordered_joints.extend(
        joint
        for joint in measurements
        if joint not in ordered_joints
    )

    # --------------------------------------------------------
    # PLACE BOXES
    # --------------------------------------------------------

    for joint_name in ordered_joints:

        measurement = measurements.get(
            joint_name
        )

        if not measurement:
            continue

        if not measurement.get(
            "valid",
            False
        ):
            continue

        joint_position = get_joint_pixel(
            landmarks,
            joint_name,
            image.shape
        )

        if joint_position is None:
            continue

        joint_x, joint_y = joint_position

        candidates = _candidate_offsets(
            joint_name,
            box_width,
            box_height
        )

        best_candidate = None
        best_score = float("inf")

        for offset_x, offset_y in candidates:

            box_x = joint_x + offset_x
            box_y = joint_y + offset_y

            # ------------------------------------------------
            # KEEP INSIDE IMAGE
            # ------------------------------------------------

            box_x = max(
                5,
                min(
                    box_x,
                    width - box_width - 5
                )
            )

            box_y = max(
                5,
                min(
                    box_y,
                    height - box_height - 5
                )
            )

            candidate_box = (
                box_x,
                box_y,
                box_x + box_width,
                box_y + box_height
            )

            # ------------------------------------------------
            # OVERLAP SCORE
            # ------------------------------------------------

            overlap_count = 0

            for existing_box in positions.values():

                if _boxes_overlap(
                    candidate_box,
                    existing_box
                ):
                    overlap_count += 1

            # ------------------------------------------------
            # DISTANCE SCORE
            #
            # Prefer boxes closer to the joint.
            # ------------------------------------------------

            center_x = (
                box_x
                + box_width / 2
            )

            center_y = (
                box_y
                + box_height / 2
            )

            distance = (
                abs(center_x - joint_x)
                +
                abs(center_y - joint_y)
            )

            score = (
                overlap_count * 10000
                +
                distance
            )

            if score < best_score:

                best_score = score

                best_candidate = (
                    box_x,
                    box_y,
                    box_x + box_width,
                    box_y + box_height
                )

        if best_candidate is not None:

            positions[joint_name] = (
                best_candidate[0],
                best_candidate[1]
            )

    return positions


# ============================================================
# DRAW ANGLE BOX
# ============================================================

def draw_joint_measurement(
    image,
    landmarks,
    joint_name,
    measurement,
    box_width=125,
    box_height=58,
    font_scale=0.48,
    box_position=None
):
    """
    Draw one compact joint measurement.

    The box can either use:

        box_position=(x, y)

    or calculate a sensible fallback position.
    """

    if not measurement:
        return image

    if not measurement.get(
        "valid",
        False
    ):
        return image

    angle = measurement.get(
        "angle"
    )

    if angle is None:
        return image

    joint_position = get_joint_pixel(
        landmarks,
        joint_name,
        image.shape
    )

    if joint_position is None:
        return image

    x, y = joint_position

    color = JOINT_COLORS.get(
        joint_name,
        (255, 255, 255)
    )

    height, width = image.shape[:2]

    # --------------------------------------------------------
    # POSITION
    # --------------------------------------------------------

    if box_position is not None:

        box_x, box_y = box_position

    else:

        candidates = _candidate_offsets(
            joint_name,
            box_width,
            box_height
        )

        offset_x, offset_y = candidates[0]

        box_x = x + offset_x
        box_y = y + offset_y

        box_x = max(
            5,
            min(
                box_x,
                width - box_width - 5
            )
        )

        box_y = max(
            5,
            min(
                box_y,
                height - box_height - 5
            )
        )

    # --------------------------------------------------------
    # CONNECTOR
    # --------------------------------------------------------

    box_center_x = (
        box_x
        + box_width / 2
    )

    box_center_y = (
        box_y
        + box_height / 2
    )

    # Connect to nearest point on box edge.

    if x < box_x:

        anchor_x = box_x
        anchor_y = int(box_center_y)

    elif x > box_x + box_width:

        anchor_x = box_x + box_width
        anchor_y = int(box_center_y)

    elif y < box_y:

        anchor_x = int(box_center_x)
        anchor_y = box_y

    else:

        anchor_x = int(box_center_x)
        anchor_y = box_y + box_height

    cv2.line(
        image,
        (x, y),
        (anchor_x, anchor_y),
        color,
        2,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # TRANSPARENT BOX
    # --------------------------------------------------------

    overlay = image.copy()

    cv2.rectangle(
        overlay,
        (box_x, box_y),
        (
            box_x + box_width,
            box_y + box_height
        ),
        (0, 0, 0),
        -1
    )

    cv2.addWeighted(
        overlay,
        0.65,
        image,
        0.35,
        0,
        image
    )

    # --------------------------------------------------------
    # BORDER
    # --------------------------------------------------------

    cv2.rectangle(
        image,
        (box_x, box_y),
        (
            box_x + box_width,
            box_y + box_height
        ),
        color,
        2,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # JOINT NAME
    # --------------------------------------------------------

    label = joint_name.upper()

    cv2.putText(
        image,
        label,
        (
            box_x + 6,
            box_y + 18
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.38,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # ANGLE
    # --------------------------------------------------------

    angle_text = f"{angle:.2f}\u00b0"

    cv2.putText(
        image,
        angle_text,
        (
            box_x + 6,
            box_y + 43
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        font_scale,
        color,
        2,
        cv2.LINE_AA
    )

    return image


# ============================================================
# DRAW CAMERA VIEW
# ============================================================

def draw_camera_measurements(
    image,
    landmarks,
    measurements
):
    """
    Create the clean live-camera visualization.

    Camera contains ONLY:

        - skeleton
        - joint points
        - angle boxes

    No dashboard.
    """

    output = draw_pose(
        image,
        landmarks
    )

    # --------------------------------------------------------
    # CALCULATE ALL POSITIONS FIRST
    #
    # This prevents one joint from blindly drawing over
    # another joint's measurement box.
    # --------------------------------------------------------

    box_positions = (
        calculate_measurement_box_positions(
            output,
            landmarks,
            measurements
        )
    )

    # --------------------------------------------------------
    # DRAW MEASUREMENTS
    # --------------------------------------------------------

    for joint_name, measurement in (
        measurements.items()
    ):

        output = draw_joint_measurement(
            output,
            landmarks,
            joint_name,
            measurement,
            box_position=box_positions.get(
                joint_name
            )
        )

    return output


# ============================================================
# DASHBOARD
# ============================================================

def draw_measurement_dashboard(
    measurements,
    width=700
):
    """
    Create the separate MMX measurement dashboard.

    This is independent from the camera overlay.
    """

    title_height = 100
    header_height = 55
    row_height = 65
    status_height = 80
    bottom_padding = 25

    joint_count = len(
        measurements
    )

    height = (
        title_height
        + header_height
        + (
            joint_count
            * row_height
        )
        + status_height
        + bottom_padding
    )

    # --------------------------------------------------------
    # CREATE DASHBOARD
    # --------------------------------------------------------

    dashboard = np.zeros(
        (height, width, 3),
        dtype=np.uint8
    )

    dashboard[:] = (
        18,
        22,
        28
    )

    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    cv2.putText(
        dashboard,
        "MMX JOINT MEASUREMENTS",
        (30, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    cv2.putText(
        dashboard,
        "LIVE BIOMECHANICAL ANALYSIS",
        (30, 72),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (160, 170, 180),
        1,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # TABLE HEADER
    # --------------------------------------------------------

    header_y = (
        title_height
        + 20
    )

    cv2.putText(
        dashboard,
        "JOINT",
        (30, header_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (180, 190, 200),
        1,
        cv2.LINE_AA
    )

    cv2.putText(
        dashboard,
        "ANGLE",
        (360, header_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (180, 190, 200),
        1,
        cv2.LINE_AA
    )

    cv2.putText(
        dashboard,
        "CONF.",
        (530, header_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (180, 190, 200),
        1,
        cv2.LINE_AA
    )

    separator_y = (
        title_height
        + 35
    )

    cv2.line(
        dashboard,
        (25, separator_y),
        (width - 25, separator_y),
        (70, 75, 85),
        1
    )

    # --------------------------------------------------------
    # ROWS
    # --------------------------------------------------------

    y = (
        title_height
        + header_height
        - 5
    )

    for joint_name, measurement in (
        measurements.items()
    ):

        angle = measurement.get(
            "angle"
        )

        confidence = measurement.get(
            "confidence",
            0
        )

        color = JOINT_COLORS.get(
            joint_name,
            (255, 255, 255)
        )

        # Indicator

        cv2.circle(
            dashboard,
            (40, y - 7),
            7,
            color,
            -1,
            cv2.LINE_AA
        )

        # Joint

        cv2.putText(
            dashboard,
            joint_name.upper(),
            (60, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (235, 235, 235),
            1,
            cv2.LINE_AA
        )

        # Angle

        if angle is not None:

            cv2.putText(
                dashboard,
                f"{angle:.2f}\u00b0",
                (360, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                color,
                2,
                cv2.LINE_AA
            )

        # Confidence

        cv2.putText(
            dashboard,
            f"{confidence * 100:.1f}%",
            (530, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (210, 215, 220),
            1,
            cv2.LINE_AA
        )

        # Separator

        cv2.line(
            dashboard,
            (25, y + 20),
            (width - 25, y + 20),
            (55, 60, 70),
            1
        )

        y += row_height

    # --------------------------------------------------------
    # STATUS
    # --------------------------------------------------------

    status_y = (
        height
        - 55
    )

    cv2.rectangle(
        dashboard,
        (25, status_y - 30),
        (
            width - 25,
            height - 20
        ),
        (25, 35, 42),
        -1
    )

    valid_count = sum(
        1
        for measurement
        in measurements.values()
        if measurement.get(
            "valid",
            False
        )
    )

    total = len(
        measurements
    )

    cv2.putText(
        dashboard,
        (
            f"TRACKING: "
            f"{valid_count}/{total} "
            f"JOINTS VALID"
        ),
        (45, status_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (80, 230, 130),
        2,
        cv2.LINE_AA
    )

    return dashboard