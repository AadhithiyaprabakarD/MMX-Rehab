import math


class ViewAssessment:
    """
    Basic body-view assessment for MMX.

    This component estimates whether the observed body is
    more front-facing, side-facing, or intermediate.

    IMPORTANT:
    This is currently an analysis component only.
    It does NOT change the selected measurement.
    """

    def __init__(
        self,
        front_threshold=0.75,
        side_threshold=0.35
    ):
        self.front_threshold = front_threshold
        self.side_threshold = side_threshold

    # ========================================================
    # MAIN ASSESSMENT
    # ========================================================

    def assess(self, landmarks):

        if landmarks is None:
            return self._invalid(
                "No landmarks supplied"
            )

        if len(landmarks) < 33:
            return self._invalid(
                "Incomplete landmark set"
            )

        # ----------------------------------------------------
        # SHOULDERS
        # ----------------------------------------------------

        left_shoulder = landmarks[11]
        right_shoulder = landmarks[12]

        # ----------------------------------------------------
        # HIPS
        # ----------------------------------------------------

        left_hip = landmarks[23]
        right_hip = landmarks[24]

        # ----------------------------------------------------
        # BODY WIDTH / DEPTH ESTIMATION
        # ----------------------------------------------------

        shoulder_dx = (
            right_shoulder.x
            - left_shoulder.x
        )

        shoulder_dz = (
            right_shoulder.z
            - left_shoulder.z
        )

        hip_dx = (
            right_hip.x
            - left_hip.x
        )

        hip_dz = (
            right_hip.z
            - left_hip.z
        )

        shoulder_ratio = self._frontality_ratio(
            shoulder_dx,
            shoulder_dz
        )

        hip_ratio = self._frontality_ratio(
            hip_dx,
            hip_dz
        )

        # ----------------------------------------------------
        # COMBINE UPPER + LOWER BODY
        # ----------------------------------------------------

        frontality = (
            shoulder_ratio
            + hip_ratio
        ) / 2.0

        # ----------------------------------------------------
        # CLASSIFICATION
        # ----------------------------------------------------

        if frontality >= self.front_threshold:

            view = "front"

        elif frontality <= self.side_threshold:

            view = "side"

        else:

            view = "intermediate"

        # ----------------------------------------------------
        # CONFIDENCE
        # ----------------------------------------------------

        confidence = self._view_confidence(
            frontality
        )

        return {
            "valid": True,
            "view": view,
            "frontality": float(
                frontality
            ),
            "confidence": float(
                confidence
            ),
            "shoulder_ratio": float(
                shoulder_ratio
            ),
            "hip_ratio": float(
                hip_ratio
            )
        }

    # ========================================================
    # FRONTALITY RATIO
    # ========================================================

    @staticmethod
    def _frontality_ratio(
        horizontal,
        depth
    ):
        """
        Estimate how strongly a segment is expressed
        horizontally compared with depth.

        Values approach:

            1 → front-facing
            0 → side-facing
        """

        horizontal = abs(
            float(horizontal)
        )

        depth = abs(
            float(depth)
        )

        denominator = math.sqrt(
            horizontal ** 2
            +
            depth ** 2
        )

        if denominator < 1e-8:
            return 0.0

        return (
            horizontal
            /
            denominator
        )

    # ========================================================
    # VIEW CONFIDENCE
    # ========================================================

    @staticmethod
    def _view_confidence(
        frontality
    ):
        """
        Distance from the ambiguous middle region.

        This is a heuristic confidence score, NOT a
        clinically validated confidence measure.
        """

        distance = abs(
            frontality - 0.5
        )

        confidence = min(
            distance * 2.0,
            1.0
        )

        return confidence

    # ========================================================
    # INVALID RESULT
    # ========================================================

    @staticmethod
    def _invalid(reason):

        return {
            "valid": False,
            "view": None,
            "frontality": None,
            "confidence": 0.0,
            "reason": reason
        }