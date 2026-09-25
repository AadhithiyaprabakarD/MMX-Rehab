"""
MMX Exercise Analyzer

Combines:

    - Exercise configuration
    - Measurement quality validation
    - EMA filtering
    - Neutral calibration
    - ROM analysis
    - Robust bidirectional repetition detection

Pipeline:

    Raw joint angle
        ↓
    Measurement Quality
        ↓
    EMA Filter
        ↓
    Neutral Deviation
        ↓
    ROM
        ↓
    Repetition Detection
        ↓
    Exercise Result

This component operates on an already-selected joint angle.

It is intentionally independent of MediaPipe so it can be
tested safely before integration with the camera processor.
"""

from backend.mmx_kinematics.exercise_definitions import (
    ExerciseDefinition,
)

from backend.mmx_kinematics.filtering import EMAFilter

from backend.mmx_kinematics.neutral_calibration import (
    NeutralCalibration,
)

from backend.mmx_kinematics.rom_analyzer import (
    ROMAnalyzer,
)

from backend.mmx_kinematics.robust_repetition_detector import (
    RobustRepetitionDetector,
)

from backend.mmx_kinematics.exercise_config import (
    ExerciseConfig,
)

from backend.mmx_kinematics.measurement_quality import (
    MeasurementQualityChecker,
)

from backend.mmx_kinematics.exercise_start_calibration import (
    ExerciseStartCalibration,
)


class ExerciseAnalyzer:

    def __init__(
        self,
        config=None,
        joint_name=None,
        start_angle=None,
        target_angle=None,
        ema_alpha=0.1,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing",
        max_angle_change=45.0,
        calibration_required_samples=15,
        calibration_stability_tolerance=3.0,
    ):
        """
        Create an exercise analyzer.

        Preferred usage:

            config = ExerciseConfig(...)

            analyzer = ExerciseAnalyzer(
                config=config
            )

        The individual parameters are retained for backward
        compatibility with the existing MMX tests.

        Parameters
        ----------
        max_angle_change:
            Maximum allowed frame-to-frame angle change
            for the measurement quality layer.

            This is a measurement-quality threshold,
            NOT a clinical movement limit.
        """

        # ====================================================
        # CONFIGURATION
        # ====================================================

        if config is not None:

            if not isinstance(
                config,
                ExerciseConfig,
            ):
                raise TypeError(
                    "config must be an ExerciseConfig"
                )

            self.config = config

        else:

            if joint_name is None:
                raise ValueError(
                    "joint_name is required"
                )

            if start_angle is None:
                raise ValueError(
                    "start_angle is required"
                )

            if target_angle is None:
                raise ValueError(
                    "target_angle is required"
                )

            self.config = ExerciseConfig(
                name="Unnamed Exercise",
                joint_name=joint_name,
                start_angle=start_angle,
                target_angle=target_angle,
                direction=direction,
                tolerance=tolerance,
                confirmation_frames=confirmation_frames,
            )

        # ====================================================
        # BASIC PARAMETERS
        # ====================================================

        self.joint_name = (
            self.config.joint_name
        )

        self.start_angle = (
            self.config.start_angle
        )

        self.target_angle = (
            self.config.target_angle
        )

        self.direction = (
            self.config.direction
        )

        self.tolerance = (
            self.config.tolerance
        )

        self.confirmation_frames = (
            self.config.confirmation_frames
        )

        # ====================================================
        # PROCESSING COMPONENTS
        # ====================================================

        self.measurement_quality = (
            MeasurementQualityChecker(
                min_angle=0.0,
                max_angle=180.0,
                max_angle_change=max_angle_change,
            )
        )

        self.filter = EMAFilter(
            alpha=ema_alpha
        )

        self.calibration = (
            NeutralCalibration()
        )

        self.rom = ROMAnalyzer()

        self.repetition_detector = (
            RobustRepetitionDetector(
                start_angle=self.start_angle,
                target_angle=self.target_angle,
                tolerance=self.tolerance,
                confirmation_frames=(
                    self.confirmation_frames
                ),
                direction=self.direction,
            )
        )

        self.calibrated = False

        # ====================================================
        # SESSION-SPECIFIC START CALIBRATION (new)
        # ====================================================
        #
        # This is distinct from NeutralCalibration above:
        #   NeutralCalibration  -> user's neutral joint posture
        #   ExerciseStartCalibration -> this exercise's actual
        #                               START angle, for this
        #                               session only
        #
        # It is owned by ExerciseAnalyzer, never by
        # ExerciseConfig (which stays a static, reusable
        # definition) and never by RobustRepetitionDetector
        # (which stays responsible only for repetition
        # detection).

        self.start_calibration = ExerciseStartCalibration(
            required_samples=(
                calibration_required_samples
            ),
            stability_tolerance=(
                calibration_stability_tolerance
            ),
        )

        # Explicit analyzer-level phase. Defaults to normal
        # analysis so existing callers that never invoke
        # begin_start_calibration() see no behavior change at
        # all: update() takes the exact same code path as
        # before this change.
        self.phase = self.PHASE_ANALYSIS

        # Tracks whether at least one frame has gone through
        # the normal (non-calibration) pipeline yet. Used only
        # to derive the UI/XR-facing session status
        # (CALIBRATING / READY / PROCESSING) - does not affect
        # any existing control flow.
        self._has_processed_frame = False

    # ========================================================
    # SESSION START CALIBRATION
    # ========================================================

    PHASE_ANALYSIS = "ANALYSIS"
    PHASE_CALIBRATING = "CALIBRATING"

    SESSION_CALIBRATING = "CALIBRATING"
    SESSION_READY = "READY"
    SESSION_PROCESSING = "PROCESSING"

    # ========================================================
    # EXERCISE DEFINITION FACTORY
    # ========================================================

    @classmethod
    def from_definition(
        cls,
        definition,
        **kwargs,
    ):
        """
        Create an ExerciseAnalyzer from an
        ExerciseDefinition.
        """

        from backend.mmx_kinematics.exercise_config import (
            ExerciseConfig,
        )

        if not isinstance(
            definition,
            ExerciseDefinition,
        ):
            raise TypeError(
                "definition must be an ExerciseDefinition"
            )

        config = ExerciseConfig(
            name=definition.name,
            joint_name=definition.joint_name,
            start_angle=definition.start_angle,
            target_angle=definition.target_angle,
            direction=definition.direction,
            tolerance=definition.tolerance,
            confirmation_frames=(
                definition.confirmation_frames
            ),
        )

        analyzer = cls(
            config=config,
            **kwargs,
        )

        # Preserve landmark mapping from the exercise definition.
        analyzer.landmarks = definition.landmarks

        return analyzer

    
    def get_session_status(self):
        """
        UI/XR-facing session status.

        Returns exactly one of:

            CALIBRATING - session START calibration is active
            READY       - calibration complete (or never
                          required), no frame processed yet
            PROCESSING  - at least one frame has gone through
                          the normal EMA -> ROM -> repetition
                          pipeline

        This is purely a derived/reporting view. It does not
        introduce any new stored phase and does not change
        update()'s control flow.
        """

        return self._compute_session_status()

    def _compute_session_status(self):
        """
        Internal helper: returns the bare session-status
        string (CALIBRATING / READY / PROCESSING). Used by
        get_session_status() and get_calibration_status() so
        both stay consistent with each other.
        """

        if self.phase == self.PHASE_CALIBRATING:
            return self.SESSION_CALIBRATING

        if not self._has_processed_frame:
            return self.SESSION_READY

        return self.SESSION_PROCESSING

    def begin_start_calibration(
        self,
        required_samples=None,
        stability_tolerance=None,
    ):
        """
        Enter the session-specific START calibration phase.

        While in this phase, update() routes incoming angles
        into ExerciseStartCalibration instead of the normal
        measurement-quality -> EMA -> ROM -> repetition-
        detection pipeline. The repetition detector receives
        no frames at all during calibration, so it stays
        exactly in its initial WAIT_START phase throughout.

        This is opt-in: analyzers that never call this method
        behave exactly as before this change.

        Parameters
        ----------
        required_samples : int, optional
            If given, reconfigures the existing
            ExerciseStartCalibration instance's
            required_samples before starting this
            calibration session. Same validation as
            ExerciseStartCalibration.__init__.

        stability_tolerance : float, optional
            If given, reconfigures the existing
            ExerciseStartCalibration instance's
            stability_tolerance before starting this
            calibration session. Same validation as
            ExerciseStartCalibration.__init__.

        Omitting both arguments preserves prior behavior
        exactly: the instance keeps whatever
        required_samples/stability_tolerance it was already
        configured with (from ExerciseAnalyzer's own
        constructor) and simply starts a fresh session.
        """

        if required_samples is not None:
            if required_samples < 1:
                raise ValueError(
                    "required_samples must be >= 1"
                )
            self.start_calibration.required_samples = int(
                required_samples
            )

        if stability_tolerance is not None:
            if stability_tolerance < 0:
                raise ValueError(
                    "stability_tolerance must be "
                    "non-negative"
                )
            self.start_calibration.stability_tolerance = (
                float(stability_tolerance)
            )

        self.start_calibration.reset()
        self.phase = self.PHASE_CALIBRATING

    def get_calibration_status(self):
        """
        Expose calibration progress/status to the caller
        (e.g. for UI/XR display) at any point, whether or not
        calibration is currently active.
        """

        return {
            "phase": self.phase,
            "session_status": self._compute_session_status(),
            "calibration": (
                self.start_calibration.get_progress()
            ),
        }

    def _update_start_calibration(self, raw_angle):
        """
        Process one frame while in the CALIBRATING phase.

        Reuses the existing MeasurementQualityChecker instance
        so calibration samples are subject to the same
        validity checks as normal analysis frames. Only
        quality-valid, numeric angles are fed into
        ExerciseStartCalibration.

        Deliberately does NOT touch EMA, ROM, or the
        repetition detector.
        """

        numeric_angle = None
        quality = None

        if raw_angle is None:
            quality = self.measurement_quality.update(None)
        else:
            try:
                numeric_angle = float(raw_angle)
            except (TypeError, ValueError):
                quality = self.measurement_quality.update(
                    raw_angle
                )
            else:
                quality = self.measurement_quality.update(
                    numeric_angle
                )

        accepted = False

        if numeric_angle is not None and quality["valid"]:
            accepted = self.start_calibration.add_sample(
                numeric_angle,
                valid=True,
            )

        newly_finalized = False

        if self.start_calibration.is_finalized():
            newly_finalized = self._apply_calibrated_start(
                self.start_calibration.get_start_angle()
            )

        return {
            "joint": self.joint_name,
            "exercise": self.config.name,
            "phase": self.phase,
            "raw_angle": numeric_angle,
            "quality_valid": quality["valid"],
            "quality_reason": quality["reason"],
            "sample_accepted": accepted,
            "calibration": (
                self.start_calibration.get_progress()
            ),
            "transitioned_to_analysis": newly_finalized,
        }

    def _apply_calibrated_start(self, calibrated_start_angle):
        """
        Apply the finalized session START angle only when it is
        valid for the configured exercise direction.

        Returns
        -------
        bool
            True  -> calibration accepted
            False -> calibration rejected and must be repeated
        """

        if calibrated_start_angle is None:
            return False

        calibrated_start_angle = float(calibrated_start_angle)

        # Validate START/TARGET ordering before touching
        # RobustRepetitionDetector.
        if self.direction == "decreasing":
            if calibrated_start_angle <= self.target_angle:
                print(
                    f"\nCALIBRATION REJECTED: "
                    f"START={calibrated_start_angle:.2f}° "
                    f"must be greater than "
                    f"TARGET={self.target_angle:.2f}° "
                    f"for decreasing exercise."
                )

                self.start_calibration.reset()
                self.phase = self.PHASE_CALIBRATING
                return False

        elif self.direction == "increasing":
            if calibrated_start_angle >= self.target_angle:
                print(
                    f"\nCALIBRATION REJECTED: "
                    f"START={calibrated_start_angle:.2f}° "
                    f"must be less than "
                    f"TARGET={self.target_angle:.2f}° "
                    f"for increasing exercise."
                )

                self.start_calibration.reset()
                self.phase = self.PHASE_CALIBRATING
                return False

        # Safe to apply.
        self.repetition_detector.set_start_angle(
            calibrated_start_angle
        )

        self.start_angle = calibrated_start_angle
        self.phase = self.PHASE_ANALYSIS

        print(
            f"\nCALIBRATION COMPLETED: "
            f"START={calibrated_start_angle:.2f}°"
        )

        return True
    # ========================================================
    # CALIBRATION
    # ========================================================

    def calibrate(
        self,
        neutral_angle,
    ):
        """
        Store a single joint's neutral angle.
        """

        measurements = {
            self.joint_name: {
                "angle": neutral_angle,
                "valid": (
                    neutral_angle is not None
                ),
            }
        }

        self.calibration.calibrate(
            measurements
        )

        self.calibrated = (
            self.calibration.is_calibrated(
                self.joint_name
            )
        )

        return self.calibrated


    def update_from_landmarks(
        self,
        landmarks,
        min_visibility=0.60,
    ):
        """
        Calculate the exercise joint angle from landmarks
        and pass it through the existing analysis pipeline.

        Pipeline:

            landmarks
                ↓
            3D joint angle
                ↓
            ExerciseAnalyzer.update()
                ↓
            quality → EMA → ROM → repetitions
        """

        from .exercise_measurements import calculate_measurement

        measurement = calculate_measurement(
            landmarks,
            self.landmarks,
            min_visibility=min_visibility,
        )

        # ----------------------------------------------------
        # Invalid landmark measurement
        # ----------------------------------------------------

        if not measurement["valid"]:
            result = self.update(None)

            result["measurement_confidence"] = (
                measurement["confidence"]
            )

            result["measurement_reason"] = (
                measurement["reason"]
            )

            return result

        # ----------------------------------------------------
        # Valid measurement
        # ----------------------------------------------------

        result = self.update(
            measurement["angle"]
        )

        result["measurement_confidence"] = (
            measurement["confidence"]
        )

        result["measurement_reason"] = (
            measurement["reason"]
        )

        return result

    
    # ========================================================
    # PROCESS ONE MEASUREMENT
    # ========================================================

    def update(
        self,
        raw_angle,
    ):
        """
        Process one incoming joint angle.

        Processing order:

            1. Measurement quality
            2. EMA filtering
            3. Neutral deviation
            4. ROM
            5. Repetition detection

        Invalid measurements are rejected before they
        reach the downstream analysis components.

        If the analyzer is currently in the CALIBRATING phase
        (see begin_start_calibration()), this routes to
        session START calibration instead, and the repetition
        detector receives no frame at all. Analyzers that
        never enter that phase are unaffected by this branch.
        """

        # ====================================================
        # SESSION START CALIBRATION (new, opt-in)
        # ====================================================

        if self.phase == self.PHASE_CALIBRATING:
            return self._update_start_calibration(raw_angle)

        # Any call that reaches here is normal-pipeline
        # processing (calibration complete or never used).
        self._has_processed_frame = True

        # ====================================================
        # MISSING INPUT
        # ====================================================

        if raw_angle is None:

            quality = (
                self.measurement_quality.update(
                    None
                )
            )

            return {
                "joint": self.joint_name,
                "exercise": self.config.name,
                "raw_angle": None,
                "filtered_angle": (
                    self.filter.previous
                ),
                "neutral_angle": (
                    self.calibration.get_neutral_angle(
                        self.joint_name
                    )
                    if self.calibrated
                    else None
                ),
                "deviation": None,
                "rom": self.rom.get_rom(),
                "repetitions": (
                    self.repetition_detector.get_status()[
                        "repetitions"
                    ]
                ),
                "state": (
                    self.repetition_detector.get_status()[
                        "state"
                    ]
                ),
                "target_reached": (
                    self.repetition_detector.get_status()[
                        "target_reached"
                    ]
                ),
                "direction": self.direction,
                "quality_valid": False,
                "quality_reason": quality["reason"],
                "measurement_change": None,
                "valid": False,
            }

        # ====================================================
        # CONVERT INPUT
        # ====================================================

        try:

            raw_angle = float(
                raw_angle
            )

        except (
            TypeError,
            ValueError,
        ):

            quality = (
                self.measurement_quality.update(
                    raw_angle
                )
            )

            return {
                "joint": self.joint_name,
                "exercise": self.config.name,
                "raw_angle": None,
                "filtered_angle": (
                    self.filter.previous
                ),
                "neutral_angle": (
                    self.calibration.get_neutral_angle(
                        self.joint_name
                    )
                    if self.calibrated
                    else None
                ),
                "deviation": None,
                "rom": self.rom.get_rom(),
                "repetitions": (
                    self.repetition_detector.get_status()[
                        "repetitions"
                    ]
                ),
                "state": (
                    self.repetition_detector.get_status()[
                        "state"
                    ]
                ),
                "target_reached": (
                    self.repetition_detector.get_status()[
                        "target_reached"
                    ]
                ),
                "direction": self.direction,
                "quality_valid": False,
                "quality_reason": quality["reason"],
                "measurement_change": None,
                "valid": False,
            }

        # ====================================================
        # MEASUREMENT QUALITY
        # ====================================================

        quality = (
            self.measurement_quality.update(
                raw_angle
            )
        )

        # ----------------------------------------------------
        # Reject invalid measurement
        # ----------------------------------------------------

        if not quality["valid"]:

            repetition_status = (
                self.repetition_detector.get_status()
            )

            return {
                "joint": self.joint_name,
                "exercise": self.config.name,
                "raw_angle": raw_angle,
                "filtered_angle": (
                    self.filter.previous
                ),
                "neutral_angle": (
                    self.calibration.get_neutral_angle(
                        self.joint_name
                    )
                    if self.calibrated
                    else None
                ),
                "deviation": None,
                "rom": self.rom.get_rom(),
                "repetitions": (
                    repetition_status[
                        "repetitions"
                    ]
                ),
                "state": (
                    repetition_status[
                        "state"
                    ]
                ),
                "target_reached": (
                    repetition_status[
                        "target_reached"
                    ]
                ),
                "direction": self.direction,
                "quality_valid": False,
                "quality_reason": quality["reason"],
                "measurement_change": quality[
                    "change"
                ],
                "valid": False,
            }

        # ====================================================
        # EMA FILTER
        # ====================================================

        filtered_angle = (
            self.filter.update(
                raw_angle
            )
        )

        if filtered_angle is None:

            return self.get_status()

        # ====================================================
        # NEUTRAL DEVIATION
        # ====================================================

        deviation = (
            self.calibration.calculate_deviation(
                self.joint_name,
                filtered_angle,
            )
            if self.calibrated
            else None
        )

        # ====================================================
        # ROM
        # ====================================================

        current_rom = (
            self.rom.update(
                filtered_angle
            )
        )

        # ====================================================
        # REPETITION
        # ====================================================

        repetition_status = (
            self.repetition_detector.update(
                filtered_angle
            )
        )

        # ====================================================
        # RESULT
        # ====================================================

        return {
            "joint": self.joint_name,
            "exercise": self.config.name,
            "raw_angle": float(
                raw_angle
            ),
            "filtered_angle": float(
                filtered_angle
            ),
            "neutral_angle": (
                self.calibration.get_neutral_angle(
                    self.joint_name
                )
                if self.calibrated
                else None
            ),
            "deviation": deviation,
            "rom": current_rom,
            "repetitions": (
                repetition_status[
                    "repetitions"
                ]
            ),
            "state": (
                repetition_status[
                    "state"
                ]
            ),
            "target_reached": (
                repetition_status[
                    "target_reached"
                ]
            ),
            "direction": self.direction,
            "quality_valid": True,
            "quality_reason": None,
            "measurement_change": quality[
                "change"
            ],
            "valid": True,
        }

    # ========================================================
    # STATUS
    # ========================================================

    def get_status(self):
        """
        Return the current analyzer status.
        """

        repetition_status = (
            self.repetition_detector.get_status()
        )

        quality_status = (
            self.measurement_quality.get_status()
        )

        return {
            "joint": self.joint_name,
            "exercise": self.config.name,
            "raw_angle": None,
            "filtered_angle": (
                self.filter.previous
            ),
            "neutral_angle": (
                self.calibration.get_neutral_angle(
                    self.joint_name
                )
            ),
            "deviation": None,
            "rom": self.rom.get_rom(),
            "repetitions": (
                repetition_status[
                    "repetitions"
                ]
            ),
            "state": (
                repetition_status[
                    "state"
                ]
            ),
            "target_reached": (
                repetition_status[
                    "target_reached"
                ]
            ),
            "direction": self.direction,
            "quality_valid": None,
            "quality_reason": None,
            "measurement_change": None,
            "measurement_quality": quality_status,
            "valid": False,
        }

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        """
        Reset the analysis state while preserving
        the exercise configuration.
        """

        self.measurement_quality.reset()

        self.filter.reset()

        self.calibration.reset()

        self.rom.reset()

        self.repetition_detector.reset()

        # Revert any session-specific calibrated START back to
        # the static exercise definition, and clear the
        # calibration session itself. The calibrated START
        # reference is session-local: it must not survive a
        # reset. repetition_detector.reset() (above) returns
        # the detector to WAIT_START, so this is always safe
        # to call here.
        self.repetition_detector.set_start_angle(
            self.config.start_angle
        )
        self.start_angle = self.config.start_angle
        self.start_calibration.reset()
        self.phase = self.PHASE_ANALYSIS
        self._has_processed_frame = False

        self.calibrated = False

    # ========================================================
    # CONFIGURATION
    # ========================================================

    def get_config(self):
        """
        Return the exercise configuration.
        """

        return self.config.to_dict()