MIN_VISIBILITY = 0.60


def landmark_is_reliable(
    landmark,
    threshold=MIN_VISIBILITY
):
    """
    Check whether a landmark has sufficient
    visibility confidence.
    """

    if landmark is None:
        return False

    return (
        landmark.visibility >= threshold
    )


def joint_confidence(
    *landmarks
):
    """
    Conservative confidence for a joint.

    Uses the weakest landmark because a joint
    angle requires every point in the triplet.
    """

    if not landmarks:
        return 0.0

    values = []

    for landmark in landmarks:

        if landmark is None:
            return 0.0

        values.append(
            landmark.visibility
        )

    return min(values)


def joint_is_reliable(
    *landmarks,
    threshold=MIN_VISIBILITY
):
    """
    Determine whether all landmarks required
    for a joint calculation are reliable.
    """

    confidence = joint_confidence(
        *landmarks
    )

    return confidence >= threshold


def confidence_label(
    confidence
):
    """
    Human-readable confidence category.
    """

    if confidence >= 0.80:
        return "HIGH"

    if confidence >= 0.60:
        return "MEDIUM"

    return "LOW"


