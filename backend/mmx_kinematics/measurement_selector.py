"""
MMX Measurement Selection Layer

Selects which already-calculated measurement should be
used as the final rehabilitation measurement.

Supported modes:

    "2d"   -> image-space measurement
    "3d"   -> world-space measurement
    "auto" -> view-aware automatic selection

AUTO policy:

    front:
        Prefer 2D because the current camera-based
        validation shows that image-space knee flexion
        is more stable for the frontal view.

    side:
        Prefer 3D because depth information becomes
        more useful for side-oriented movement.

    intermediate:
        Use the measurement with the better available
        confidence/validity.

The selector does NOT calculate angles.
It only selects between measurements produced by MMXEngine.
"""


class MeasurementSelector:

    """
    Select the final joint measurement.

    Selection policy:

        2d:
            Use 2D only.

        3d:
            Use 3D only.

        auto:
            Select according to the estimated body view.

    Both measurements remain available in the
    MMXEngine result for traceability.
    """

    VALID_MODES = {
        "2d",
        "3d",
        "auto"
    }

    VALID_VIEWS = {
        "front",
        "side",
        "intermediate"
    }

    def __init__(
        self,
        default_mode="auto"
    ):

        if default_mode not in self.VALID_MODES:
            raise ValueError(
                f"Invalid measurement mode: "
                f"{default_mode}"
            )

        self.default_mode = default_mode

    # ========================================================
    # SELECT
    # ========================================================

    def select(
        self,
        joint,
        mode=None,
        view=None,
        view_confidence=0.0
    ):
        """
        Select the final measurement.

        Parameters
        ----------
        joint : dict
            Joint result produced by MMXEngine.

        mode : str, optional
            "2d", "3d", or "auto".

        view : str, optional
            "front", "side", or "intermediate".

        view_confidence : float
            Confidence of the view assessment.

        Returns
        -------
        dict
            Selected measurement.
        """

        if mode is None:
            mode = self.default_mode

        if mode not in self.VALID_MODES:
            raise ValueError(
                f"Invalid measurement mode: "
                f"{mode}"
            )

        # ====================================================
        # EXTRACT 3D
        # ====================================================

        angle_3d = joint.get(
            "metric_angle",
            joint.get("flexion_angle")
        )

        valid_3d = joint.get(
            "valid",
            False
        )

        confidence_3d = joint.get(
            "confidence_3d",
            joint.get(
                "confidence",
                0.0
            )
        )

        # ====================================================
        # EXTRACT 2D
        # ====================================================

        angle_2d = joint.get(
            "metric_angle_2d",
            joint.get("flexion_angle_2d")
        )

        valid_2d = joint.get(
            "valid_2d",
            False
        )

        confidence_2d = joint.get(
            "confidence_2d",
            joint.get(
                "confidence",
                0.0
            )
        )

        # ====================================================
        # EXPLICIT 2D MODE
        # ====================================================

        if mode == "2d":

            if not valid_2d:
                return self._invalid_result(
                    confidence_2d,
                    "2d measurement unavailable"
                )

            return self._result(
                angle=angle_2d,
                method="2d",
                confidence=confidence_2d
            )

        # ====================================================
        # EXPLICIT 3D MODE
        # ====================================================

        if mode == "3d":

            if not valid_3d:
                return self._invalid_result(
                    confidence_3d,
                    "3d measurement unavailable"
                )

            return self._result(
                angle=angle_3d,
                method="3d",
                confidence=confidence_3d
            )

        # ====================================================
        # AUTO MODE
        # ====================================================

        # ----------------------------------------------------
        # FRONT VIEW
        # ----------------------------------------------------
        #
        # Our real knee-video validation showed that 3D
        # reconstruction produced substantially larger
        # flexion estimates than 2D for this viewpoint.
        #
        # Therefore prefer 2D for a confidently detected
        # frontal view.
        # ----------------------------------------------------

        if (
            view == "front"
            and view_confidence >= 0.5
        ):

            if valid_2d:
                return self._result(
                    angle=angle_2d,
                    method="2d",
                    confidence=confidence_2d
                )

            if valid_3d:
                return self._result(
                    angle=angle_3d,
                    method="3d",
                    confidence=confidence_3d
                )

        # ----------------------------------------------------
        # SIDE VIEW
        # ----------------------------------------------------
        #
        # Prefer 3D when the side view is confidently
        # detected.
        # ----------------------------------------------------

        if (
            view == "side"
            and view_confidence >= 0.5
        ):

            if valid_3d:
                return self._result(
                    angle=angle_3d,
                    method="3d",
                    confidence=confidence_3d
                )

            if valid_2d:
                return self._result(
                    angle=angle_2d,
                    method="2d",
                    confidence=confidence_2d
                )

        # ----------------------------------------------------
        # INTERMEDIATE / UNKNOWN VIEW
        # ----------------------------------------------------
        #
        # When the view is uncertain, select the valid
        # measurement with the better confidence.
        # ----------------------------------------------------

        if valid_2d and valid_3d:

            if confidence_2d >= confidence_3d:

                return self._result(
                    angle=angle_2d,
                    method="2d",
                    confidence=confidence_2d
                )

            return self._result(
                angle=angle_3d,
                method="3d",
                confidence=confidence_3d
            )

        # ----------------------------------------------------
        # ONLY 2D AVAILABLE
        # ----------------------------------------------------

        if valid_2d:

            return self._result(
                angle=angle_2d,
                method="2d",
                confidence=confidence_2d
            )

        # ----------------------------------------------------
        # ONLY 3D AVAILABLE
        # ----------------------------------------------------

        if valid_3d:

            return self._result(
                angle=angle_3d,
                method="3d",
                confidence=confidence_3d
            )

        # ----------------------------------------------------
        # NOTHING AVAILABLE
        # ----------------------------------------------------

        return self._invalid_result(
            max(
                confidence_2d,
                confidence_3d
            ),
            "no valid measurement available"
        )

    # ========================================================
    # VALID RESULT
    # ========================================================

    @staticmethod
    def _result(
        angle,
        method,
        confidence
    ):

        return {
            "angle": float(angle),
            "method": method,
            "confidence": float(confidence),
            "valid": True
        }

    # ========================================================
    # INVALID RESULT
    # ========================================================

    @staticmethod
    def _invalid_result(
        confidence,
        reason
    ):

        return {
            "angle": None,
            "method": None,
            "confidence": float(
                confidence
            ),
            "valid": False,
            "reason": reason
        }