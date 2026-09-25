import numpy as np

from .confidence import (
    joint_confidence,
    joint_is_reliable
)


MIN_VISIBILITY = 0.60


# ============================================================
# BASIC VECTOR ANGLE
# ============================================================

def angle_between_vectors(v1, v2):
    """
    Calculate the angle between two 3D vectors.

    Returns:
        angle in degrees
        or None for invalid vectors
    """

    v1 = np.asarray(v1, dtype=np.float64)
    v2 = np.asarray(v2, dtype=np.float64)

    norm_v1 = np.linalg.norm(v1)
    norm_v2 = np.linalg.norm(v2)

    if norm_v1 < 1e-8:
        return None

    if norm_v2 < 1e-8:
        return None

    cosine = np.dot(v1, v2) / (
        norm_v1 * norm_v2
    )

    cosine = np.clip(
        cosine,
        -1.0,
        1.0
    )

    return float(
        np.degrees(
            np.arccos(cosine)
        )
    )


# ============================================================
# GENERIC 3D GEOMETRIC ANGLE
# ============================================================

def calculate_joint_angle(
    A,
    B,
    C,
    min_visibility=MIN_VISIBILITY
):
    """
    Calculate geometric angle at B.

    A ---- B ---- C

    The returned angle is the actual geometric
    angle between BA and BC.
    """

    confidence = joint_confidence(
        A,
        B,
        C
    )

    if confidence < min_visibility:
        return None

    v1 = np.array([
        A.x - B.x,
        A.y - B.y,
        A.z - B.z
    ], dtype=np.float64)

    v2 = np.array([
        C.x - B.x,
        C.y - B.y,
        C.z - B.z
    ], dtype=np.float64)

    return angle_between_vectors(
        v1,
        v2
    )


# ============================================================
# GENERIC ANGLE + CONFIDENCE
# ============================================================

def calculate_joint_angle_with_confidence(
    A,
    B,
    C,
    min_visibility=MIN_VISIBILITY
):
    """
    Return geometric angle and confidence metadata.
    """

    confidence = joint_confidence(
        A,
        B,
        C
    )

    valid = (
        confidence >= min_visibility
    )

    if not valid:
        return {
            "angle": None,
            "confidence": float(confidence),
            "valid": False
        }

    angle = calculate_joint_angle(
        A,
        B,
        C,
        min_visibility
    )

    return {
        "angle": angle,
        "confidence": float(confidence),
        "valid": angle is not None
    }


# ============================================================
# KNEE FLEXION
# ============================================================

def calculate_knee_angle(
    hip,
    knee,
    ankle,
    min_visibility=MIN_VISIBILITY
):
    """
    Knee flexion convention:

        0°   = fully extended
        90°  = approximately right-angle flexion

    Formula:

        flexion = 180° - geometric angle
    """

    geometric_angle = calculate_joint_angle(
        hip,
        knee,
        ankle,
        min_visibility
    )

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


def calculate_knee_angle_with_confidence(
    hip,
    knee,
    ankle,
    min_visibility=MIN_VISIBILITY
):
    """
    Knee flexion with confidence.
    """

    result = calculate_joint_angle_with_confidence(
        hip,
        knee,
        ankle,
        min_visibility
    )

    if not result["valid"]:
        return result

    result["angle"] = float(
        180.0 - result["angle"]
    )

    return result


# ============================================================
# ELBOW FLEXION
# ============================================================

def calculate_elbow_angle(
    shoulder,
    elbow,
    wrist,
    min_visibility=MIN_VISIBILITY
):
    """
    Elbow flexion convention:

        0°   = extended
        90°  = right-angle flexion

    Formula:

        flexion = 180° - geometric angle
    """

    geometric_angle = calculate_joint_angle(
        shoulder,
        elbow,
        wrist,
        min_visibility
    )

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


def calculate_elbow_angle_with_confidence(
    shoulder,
    elbow,
    wrist,
    min_visibility=MIN_VISIBILITY
):
    """
    Elbow flexion with confidence.
    """

    result = calculate_joint_angle_with_confidence(
        shoulder,
        elbow,
        wrist,
        min_visibility
    )

    if not result["valid"]:
        return result

    result["angle"] = float(
        180.0 - result["angle"]
    )

    return result


# ============================================================
# HIP FLEXION
# ============================================================

def calculate_hip_flexion(
    shoulder,
    hip,
    knee,
    min_visibility=MIN_VISIBILITY
):
    """
    Hip flexion (trunk-thigh angle).

    Anatomical segments:

        torso:
            hip -> shoulder

        thigh:
            hip -> knee

    Convention:

        0°   = neutral/extended
        90°  = approximately right-angle flexion

    Formula:

        hip flexion = 180° - geometric angle

    CLINICAL LIMITATION:
    This is a trunk-thigh angle, not an isolated hip-joint
    angle referenced to the pelvis. True clinical hip
    flexion/extension is defined relative to the pelvis
    orientation (e.g. ASIS/PSIS plane), not the shoulder.
    Any forward/backward lean of the trunk will change this
    value even if the hip joint itself has not moved.
    Treat this as a reasonable trunk-thigh proxy for relative
    hip movement, not as a pelvis-referenced clinical ROM
    measurement. A 3-point angle is sufficient for detecting
    relative change (e.g. repetitions, ROM trend) but not for
    absolute clinical hip ROM.
    """

    geometric_angle = calculate_joint_angle(
        shoulder,
        hip,
        knee,
        min_visibility
    )

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


def calculate_hip_flexion_with_confidence(
    shoulder,
    hip,
    knee,
    min_visibility=MIN_VISIBILITY
):
    """
    Hip flexion with confidence.
    """

    result = calculate_joint_angle_with_confidence(
        shoulder,
        hip,
        knee,
        min_visibility
    )

    if not result["valid"]:
        return result

    result["angle"] = float(
        180.0 - result["angle"]
    )

    return result


# ============================================================
# SHOULDER ELEVATION
# ============================================================

def calculate_shoulder_elevation(
    hip,
    shoulder,
    elbow,
    min_visibility=MIN_VISIBILITY
):
    """
    Calculate shoulder elevation.

    Reference:

        torso axis:
            hip -> shoulder

        arm axis:
            shoulder -> elbow

    Convention:

        0°   = arm alongside body
        90°  = arm approximately horizontal
        180° = arm overhead

    Formula:

        elevation = 180° - angle(
            hip -> shoulder,
            shoulder -> elbow
        )

    CLINICAL LIMITATION:
    This measures total arm elevation away from the trunk
    axis in 3D space. It does NOT distinguish which plane the
    movement happens in (sagittal flexion vs. frontal-plane
    abduction vs. a diagonal/scapular-plane raise), and it does
    not use a fixed anatomical reference plane (e.g. the
    coronal or sagittal plane of the trunk). Two different
    movements (pure forward flexion vs. pure lateral abduction)
    can produce the same elevation value. Use this as a general
    "how far is the arm raised" metric, not as clinical shoulder
    flexion or abduction ROM. Distinguishing flexion from
    abduction would require an anatomical reference plane
    derived from at least the hips and both shoulders, which is
    out of scope for this 3-point angle.
    """

    confidence = joint_confidence(
        hip,
        shoulder,
        elbow
    )

    if confidence < min_visibility:
        return None

    torso_vector = np.array([
        shoulder.x - hip.x,
        shoulder.y - hip.y,
        shoulder.z - hip.z
    ], dtype=np.float64)

    arm_vector = np.array([
        elbow.x - shoulder.x,
        elbow.y - shoulder.y,
        elbow.z - shoulder.z
    ], dtype=np.float64)

    geometric_angle = angle_between_vectors(
        torso_vector,
        arm_vector
    )

    if geometric_angle is None:
        return None

    elevation = (
        180.0
        -
        geometric_angle
    )

    return float(
        np.clip(
            elevation,
            0.0,
            180.0
        )
    )


def calculate_shoulder_elevation_with_confidence(
    hip,
    shoulder,
    elbow,
    min_visibility=MIN_VISIBILITY
):
    """
    Shoulder elevation with confidence.
    """

    confidence = joint_confidence(
        hip,
        shoulder,
        elbow
    )

    if confidence < min_visibility:

        return {
            "angle": None,
            "confidence": float(confidence),
            "valid": False
        }

    angle = calculate_shoulder_elevation(
        hip,
        shoulder,
        elbow,
        min_visibility
    )

    return {
        "angle": angle,
        "confidence": float(confidence),
        "valid": angle is not None
    }


# ============================================================
# ANKLE GEOMETRIC ANGLE
# ============================================================

def calculate_ankle_angle(
    knee,
    ankle,
    foot,
    min_visibility=MIN_VISIBILITY
):
    """
    Calculate the geometric ankle angle.

    Segments:

        lower leg:
            knee -> ankle

        foot:
            ankle -> foot

    This returns the raw geometric angle at the ankle between
    the shank and the foot. It is intentionally NOT converted
    into a flexion-style metric.

    IMPORTANT / CLINICAL LIMITATION:
    Unlike knee/elbow/hip, there is no universal "0° = neutral"
    geometric convention for this triplet: a relaxed standing
    foot is not geometrically flat (typical raw values sit
    ~100-120° depending on shoe/foot shape and camera view),
    so this number is NOT dorsiflexion or plantarflexion.
    Callers that expose this via calculate_ankle_angle_with_
    confidence() will see identical geometric_angle and
    flexion_angle values on purpose — flexion_angle is a
    passthrough placeholder here, not a clinically distinct
    metric, until a per-user neutral-position calibration step
    is added (out of scope for this file). Do not present this
    value to users as dorsiflexion/plantarflexion ROM.
    """

    geometric_angle = calculate_joint_angle(
        knee,
        ankle,
        foot,
        min_visibility
    )

    if geometric_angle is None:
        return None

    return float(
        geometric_angle
    )


def calculate_ankle_angle_with_confidence(
    knee,
    ankle,
    foot,
    min_visibility=MIN_VISIBILITY
):
    """
    Ankle geometric angle with confidence.
    """

    return calculate_joint_angle_with_confidence(
        knee,
        ankle,
        foot,
        min_visibility
    )


# ============================================================
# 2D GENERIC ANGLE
# ============================================================

def calculate_2d_joint_angle(
    A,
    B,
    C
):
    """
    Geometric angle at B using image-space X/Y.

    CLINICAL LIMITATION (2D vs 3D):
    Image-space landmarks have no depth information, so this
    angle is a projection onto the camera's image plane. It is
    only anatomically meaningful when the joint's plane of
    movement is roughly parallel to the camera sensor (e.g. a
    side-on view for sagittal knee/hip flexion). Any
    out-of-plane rotation, forward/backward lean toward the
    camera, or non-frontal camera placement will distort the
    value via foreshortening. World (3D) landmarks are
    preferred whenever depth-sensitive or rotation-sensitive
    movement is expected; 2D values should be treated as a
    supplementary, view-dependent estimate, not interchangeable
    with the 3D measurement.
    """

    v1 = np.array([
        A.x - B.x,
        A.y - B.y
    ], dtype=np.float64)

    v2 = np.array([
        C.x - B.x,
        C.y - B.y
    ], dtype=np.float64)

    return angle_between_vectors(
        v1,
        v2
    )


# ============================================================
# 2D KNEE FLEXION
# ============================================================

def calculate_2d_knee_angle(
    hip,
    knee,
    ankle
):
    """
    2D knee flexion.

        0° = extended
    """

    geometric_angle = calculate_2d_joint_angle(
        hip,
        knee,
        ankle
    )

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


# ============================================================
# 2D ELBOW FLEXION
# ============================================================

def calculate_2d_elbow_angle(
    shoulder,
    elbow,
    wrist
):
    """
    2D elbow flexion.
    """

    geometric_angle = calculate_2d_joint_angle(
        shoulder,
        elbow,
        wrist
    )

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


# ============================================================
# 2D HIP FLEXION
# ============================================================

def calculate_2d_hip_flexion(
    shoulder,
    hip,
    knee
):
    """
    2D hip flexion.
    """

    geometric_angle = calculate_2d_joint_angle(
        shoulder,
        hip,
        knee
    )

    if geometric_angle is None:
        return None

    return float(
        180.0 - geometric_angle
    )


# ============================================================
# 2D SHOULDER ELEVATION
# ============================================================

def calculate_2d_shoulder_elevation(
    hip,
    shoulder,
    elbow
):
    """
    2D shoulder elevation.

        0°   = arm alongside body
        90°  = arm horizontal
        180° = arm overhead
    """

    torso_vector = np.array([
        shoulder.x - hip.x,
        shoulder.y - hip.y
    ], dtype=np.float64)

    arm_vector = np.array([
        elbow.x - shoulder.x,
        elbow.y - shoulder.y
    ], dtype=np.float64)

    geometric_angle = angle_between_vectors(
        torso_vector,
        arm_vector
    )

    if geometric_angle is None:
        return None

    elevation = (
        180.0
        -
        geometric_angle
    )

    return float(
        np.clip(
            elevation,
            0.0,
            180.0
        )
    )


# ============================================================
# 2D ANKLE GEOMETRIC ANGLE
# ============================================================

def calculate_2d_ankle_angle(
    knee,
    ankle,
    foot
):
    """
    2D ankle geometric angle.

    This is intentionally returned as a geometric
    angle. Neutral calibration can later convert
    it into dorsiflexion/plantarflexion.
    """

    return calculate_2d_joint_angle(
        knee,
        ankle,
        foot
    )