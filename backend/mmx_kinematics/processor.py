from .engine import MMXEngine
from .measurement_pipeline import MeasurementPipeline
from .ankle_calibration import AnkleCalibration


class MMXProcessor:
    """
    Production-level MMX biomechanics processor.

    Pipeline:

        2D + 3D landmarks
                ↓
           MMX Engine
                ↓
        Measurement Selector
                ↓
             EMA Filter
                ↓
        Ankle Calibration
                ↓
        Movement Classification
                ↓
        Final joint measurements

    Ankle calibration is handled separately from
    normal frame processing.
    """

    def __init__(
        self,
        measurement_mode="auto",
        min_visibility=0.60,
        alpha=0.1
    ):
        """
        Parameters
        ----------
        measurement_mode : str
            "2d", "3d", or "auto"

        min_visibility : float
            Minimum landmark confidence.

        alpha : float
            EMA smoothing factor.
        """

        # ----------------------------------------------------
        # ENGINE
        # ----------------------------------------------------

        self.engine = MMXEngine(
            min_visibility=min_visibility
        )

        # ----------------------------------------------------
        # MEASUREMENT PIPELINE
        # ----------------------------------------------------

        self.pipeline = MeasurementPipeline(
            measurement_mode=measurement_mode,
            alpha=alpha
        )

        self.measurement_mode = (
            measurement_mode
        )

        # ----------------------------------------------------
        # ANKLE CALIBRATION
        # ----------------------------------------------------

        self.ankle_calibration = (
            AnkleCalibration(
                required_frames=30,
                neutral_threshold=3.0
            )
        )

    # ========================================================
    # PROCESS ONE FRAME
    # ========================================================

    def process(
        self,
        world_landmarks,
        image_landmarks=None
    ):
        """
        Process one detected pose frame.

        Normal processing does NOT automatically
        calibrate the ankles.

        Ankle calibration must be explicitly performed
        using calibrate_ankles().
        """

        # ----------------------------------------------------
        # ENGINE
        # ----------------------------------------------------

        engine_result = (
            self.engine.process_landmarks(
                world_landmarks,
                image_landmarks
            )
        )

        view_info = engine_result.get("view") or {}
        current_view = view_info.get("view")
        current_view_confidence = view_info.get("confidence", 0.0)

        if not engine_result["valid"]:

            return {
                "valid": False,
                "reason": engine_result["reason"],
                "joints": {}
            }

        # ----------------------------------------------------
        # FINAL MEASUREMENTS
        # ----------------------------------------------------

        joints = {}

        for (
            joint_name,
            joint_result
        ) in engine_result["joints"].items():

            # ------------------------------------------------
            # MEASUREMENT PIPELINE
            # ------------------------------------------------

            measurement = self.pipeline.process_joint(
                joint_name,
                joint_result,
                mode=self.measurement_mode,
                view=current_view,
                view_confidence=current_view_confidence,
            )

            # ------------------------------------------------
            # ANKLE RELATIVE MEASUREMENT
            # ------------------------------------------------

            if joint_name in (
                "left_ankle",
                "right_ankle"
            ):

                raw_angle = measurement.get(
                    "angle"
                )

                # --------------------------------------------
                # CALIBRATED ANKLE
                # --------------------------------------------

                if (
                    self.ankle_calibration.calibrated
                    and raw_angle is not None
                ):

                    # ----------------------------------------
                    # LEFT ANKLE
                    # ----------------------------------------

                    if joint_name == "left_ankle":

                        relative_angle = (
                            self.ankle_calibration
                            .left_relative_angle(
                                raw_angle
                            )
                        )

                        neutral_angle = (
                            self.ankle_calibration
                            .left_neutral
                        )

                    # ----------------------------------------
                    # RIGHT ANKLE
                    # ----------------------------------------

                    else:

                        relative_angle = (
                            self.ankle_calibration
                            .right_relative_angle(
                                raw_angle
                            )
                        )

                        neutral_angle = (
                            self.ankle_calibration
                            .right_neutral
                        )

                    # ----------------------------------------
                    # MOVEMENT CLASSIFICATION
                    # ----------------------------------------

                    movement = (
                        self.ankle_calibration
                        .classify_relative_angle(
                            relative_angle
                        )
                    )

                    # ----------------------------------------
                    # STORE ANKLE INFORMATION
                    # ----------------------------------------

                    measurement[
                        "raw_angle"
                    ] = raw_angle

                    measurement[
                        "neutral_angle"
                    ] = neutral_angle

                    measurement[
                        "relative_angle"
                    ] = relative_angle

                    measurement[
                        "movement"
                    ] = movement

                    measurement[
                        "metric_type"
                    ] = (
                        "ankle_relative_to_neutral"
                    )

                # --------------------------------------------
                # ANKLE NOT CALIBRATED
                # --------------------------------------------

                else:

                    measurement[
                        "raw_angle"
                    ] = raw_angle

                    measurement[
                        "neutral_angle"
                    ] = None

                    measurement[
                        "relative_angle"
                    ] = None

                    measurement[
                        "movement"
                    ] = None

            # ------------------------------------------------
            # STORE JOINT
            # ------------------------------------------------

            joints[joint_name] = measurement

        # ----------------------------------------------------
        # RETURN FINAL RESULT
        # ----------------------------------------------------

        return {
            "valid": True,
            "reason": None,

            "measurement_mode":
                self.measurement_mode,

            "ankle_calibration":
                self.ankle_calibration.status(),

            "joints":
                joints
        }

    # ========================================================
    # ANKLE CALIBRATION
    # ========================================================

    def calibrate_ankles(
        self,
        left_angle,
        right_angle
    ):
        """
        Add one neutral ankle frame.

        The application should call this only while
        the user is intentionally performing calibration.

        Returns
        -------
        dict
            Current calibration status.
        """

        return (
            self.ankle_calibration.add_frame(
                left_angle,
                right_angle
            )
        )

    # ========================================================
    # CALIBRATION STATUS
    # ========================================================

    def get_ankle_calibration_status(
        self
    ):
        """
        Return current ankle calibration status.
        """

        return (
            self.ankle_calibration.status()
        )

    # ========================================================
    # RESET ANKLE CALIBRATION
    # ========================================================

    def reset_ankle_calibration(
        self
    ):
        """
        Clear the stored ankle neutral reference.
        """

        self.ankle_calibration.reset()

    # ========================================================
    # RESET FILTERS
    # ========================================================

    def reset(
        self
    ):
        """
        Reset temporal filtering state and
        ankle calibration state.
        """

        self.pipeline.reset()

        self.ankle_calibration.reset()

    # ========================================================
    # RESET ONE JOINT
    # ========================================================

    def reset_joint(
        self,
        joint_name
    ):
        """
        Reset filtering for one joint.
        """

        self.pipeline.reset_joint(
            joint_name
        )


        