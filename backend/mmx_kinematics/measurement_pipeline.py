from .filtering import EMAFilter
from .measurement_selector import MeasurementSelector


class MeasurementPipeline:
    """
    MMX measurement pipeline.

    Responsible for:
        1. Selecting the appropriate measurement
        2. Applying temporal filtering
        3. Returning the final angle

    Angle calculation itself remains inside MMXEngine.

    The pipeline can optionally use view information
    produced by MMXEngine/ViewAssessment.
    """

    def __init__(
        self,
        measurement_mode="auto",
        alpha=0.1
        
    ):
        """
        Parameters
        ----------
        measurement_mode : str
            "2d", "3d", or "auto"

        alpha : float
            EMA smoothing factor.

            Smaller alpha:
                more smoothing
                slower response

            Larger alpha:
                less smoothing
                faster response
        """

        self.selector = MeasurementSelector(
            default_mode=measurement_mode
        )

        self.alpha = alpha
        self.filters = {}
        self.last_methods = {}

    # ========================================================
    # PROCESS ONE JOINT
    # ========================================================

    def process_joint(
        self,
        joint_name,
        joint_result,
        mode=None,
        view=None,
        view_confidence=0.0
    ):
        """
        Select and filter one joint measurement.

        Parameters
        ----------
        joint_name : str
            Name of the joint.

        joint_result : dict
            Joint result produced by MMXEngine.

        mode : str, optional
            "2d", "3d", or "auto".

        view : str, optional
            Body-view classification:

                "front"
                "side"
                "intermediate"

        view_confidence : float
            Confidence of the view assessment.

        Returns
        -------
        dict
            Final filtered measurement.
        """

        # ====================================================
        # SELECT MEASUREMENT
        # ====================================================

        selected = self.selector.select(
            joint_result,
            mode=mode,
            view=view,
            view_confidence=view_confidence
        )

        # ====================================================
        # INVALID MEASUREMENT
        # ====================================================

        if not selected["valid"]:

            return {
                "angle": None,

                "raw_angle": None,

                "method": None,

                "confidence":
                    selected["confidence"],

                "valid": False,

                "filtered": False,

                "reason":
                    selected.get(
                        "reason",
                        "Invalid measurement"
                    ),

                "view": view,

                "view_confidence":
                    float(view_confidence)
            }

        raw_angle = selected["angle"]

        current_method = selected["method"]

        previous_method = self.last_methods.get(
            joint_name
        )

        # If measurement source changes,
        # reset the EMA so the new measurement
        # is not blended with the previous source.
        if (
            previous_method is not None
            and previous_method != current_method
        ):
            self.filters.pop(
                joint_name,
                None
            )

        self.last_methods[joint_name] = (
            current_method
        )

        # ====================================================
        # GET / CREATE FILTER
        # ====================================================

        if joint_name not in self.filters:

            self.filters[joint_name] = (
                EMAFilter(
                    alpha=self.alpha
                )
            )

        angle_filter = self.filters[
            joint_name
        ]

        # ====================================================
        # FILTER
        # ====================================================

        filtered_angle = (
            angle_filter.update(
                raw_angle
            )
        )

        # ====================================================
        # RETURN
        # ====================================================

        return {
            "angle":
                float(filtered_angle),

            "raw_angle":
                float(raw_angle),

            "method":
                selected["method"],

            "confidence":
                float(
                    selected["confidence"]
                ),

            "valid": True,

            "filtered": True,

            "alpha":
                float(self.alpha),

            "view": view,

            "view_confidence":
                float(view_confidence)
        }

    # ========================================================
    # RESET ONE JOINT
    # ========================================================

    def reset_joint(
        self,
        joint_name
    ):
        """
        Reset the filter state for one joint.
        """

        if joint_name in self.filters:

            self.filters[
                joint_name
            ].reset()

    # ========================================================
    # RESET ALL
    # ========================================================

    def reset(self):
        """
        Reset all joint filters.
        """

        for angle_filter in (
            self.filters.values()
        ):

            angle_filter.reset()

        self.filters.clear()
        self.last_methods.clear()

        