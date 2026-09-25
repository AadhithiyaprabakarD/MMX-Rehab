class AnkleCalibration:
    """
    Multi-frame neutral calibration for MMX ankle measurements.

    The calibration stores the average geometric ankle angle
    observed while the user is standing in a neutral position.

    It does NOT calculate the raw ankle geometry.
    MMXEngine remains responsible for that.

    Workflow:

        Raw ankle angle
                ↓
        Collect neutral frames
                ↓
        Average
                ↓
        Store neutral reference
                ↓
        Current angle - neutral angle
                ↓
        Relative ankle movement
                ↓
        Movement classification
    """

    def __init__(
        self,
        required_frames=30,
        neutral_threshold=3.0
    ):
        """
        Parameters
        ----------
        required_frames : int
            Number of valid frames required for calibration.

        neutral_threshold : float
            Relative-angle deadband used to classify movement.

            Example:
                > +3°  -> dorsiflexion
                < -3°  -> plantarflexion
                otherwise -> neutral

            This is an engineering threshold for
            movement-state stability, not a clinical threshold.
        """

        if required_frames <= 0:

            raise ValueError(
                "required_frames must be greater than 0"
            )

        if neutral_threshold < 0:

            raise ValueError(
                "neutral_threshold must be >= 0"
            )

        self.required_frames = (
            required_frames
        )

        self.neutral_threshold = (
            float(neutral_threshold)
        )

        self.reset()

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        """
        Clear the current calibration.
        """

        self.left_samples = []
        self.right_samples = []

        self.left_neutral = None
        self.right_neutral = None

        self.calibrated = False

    # ========================================================
    # ADD ONE FRAME
    # ========================================================

    def add_frame(
        self,
        left_angle,
        right_angle
    ):
        """
        Add one valid neutral frame.

        Parameters
        ----------
        left_angle : float
            Raw left ankle geometric angle.

        right_angle : float
            Raw right ankle geometric angle.

        Returns
        -------
        dict
            Current calibration status.
        """

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        if left_angle is None:

            return self.status()

        if right_angle is None:

            return self.status()

        try:

            left_angle = float(
                left_angle
            )

            right_angle = float(
                right_angle
            )

        except (
            TypeError,
            ValueError
        ):

            return self.status()

        # ----------------------------------------------------
        # STORE FRAME
        # ----------------------------------------------------

        self.left_samples.append(
            left_angle
        )

        self.right_samples.append(
            right_angle
        )

        # ----------------------------------------------------
        # CALIBRATE WHEN ENOUGH FRAMES
        # ----------------------------------------------------

        if (
            len(self.left_samples)
            >= self.required_frames
        ):

            self._finalize()

        return self.status()

    # ========================================================
    # FINALIZE CALIBRATION
    # ========================================================

    def _finalize(self):
        """
        Calculate the neutral reference from
        the collected samples.
        """

        if not self.left_samples:

            return

        if not self.right_samples:

            return

        self.left_neutral = (
            sum(self.left_samples)
            /
            len(self.left_samples)
        )

        self.right_neutral = (
            sum(self.right_samples)
            /
            len(self.right_samples)
        )

        self.calibrated = True

    # ========================================================
    # STATUS
    # ========================================================

    def status(self):
        """
        Return current calibration status.
        """

        collected = min(
            len(self.left_samples),
            len(self.right_samples)
        )

        return {
            "calibrated":
                self.calibrated,

            "collected_frames":
                collected,

            "required_frames":
                self.required_frames,

            "progress":
                min(
                    collected
                    /
                    self.required_frames,
                    1.0
                ),

            "left_neutral":
                (
                    None
                    if self.left_neutral is None
                    else float(
                        self.left_neutral
                    )
                ),

            "right_neutral":
                (
                    None
                    if self.right_neutral is None
                    else float(
                        self.right_neutral
                    )
                ),

            "neutral_threshold":
                float(
                    self.neutral_threshold
                )
        }

    # ========================================================
    # CALCULATE RELATIVE LEFT ANKLE
    # ========================================================

    def left_relative_angle(
        self,
        current_angle
    ):
        """
        Calculate left ankle movement relative
        to the calibrated neutral position.

        Returns:

            current - neutral

        Positive:
            Current angle is greater than neutral.

        Negative:
            Current angle is less than neutral.
        """

        if not self.calibrated:

            return None

        if current_angle is None:

            return None

        return float(
            current_angle
            -
            self.left_neutral
        )

    # ========================================================
    # CALCULATE RELATIVE RIGHT ANKLE
    # ========================================================

    def right_relative_angle(
        self,
        current_angle
    ):
        """
        Calculate right ankle movement relative
        to the calibrated neutral position.

        Returns:

            current - neutral
        """

        if not self.calibrated:

            return None

        if current_angle is None:

            return None

        return float(
            current_angle
            -
            self.right_neutral
        )

    # ========================================================
    # CLASSIFY RELATIVE ANGLE
    # ========================================================

    def classify_relative_angle(
        self,
        relative_angle
    ):
        """
        Classify ankle movement from relative angle.

        Current MMX sign convention:

            positive relative angle
                -> dorsiflexion

            negative relative angle
                -> plantarflexion

            small relative angle
                -> neutral

        The neutral threshold prevents small tracking
        fluctuations from constantly changing the state.

        Returns
        -------
        str or None

            "dorsiflexion"
            "neutral"
            "plantarflexion"

            None if the input is invalid.
        """

        if relative_angle is None:

            return None

        try:

            relative_angle = float(
                relative_angle
            )

        except (
            TypeError,
            ValueError
        ):

            return None

        threshold = (
            self.neutral_threshold
        )

        if relative_angle > threshold:

            return "dorsiflexion"

        if relative_angle < -threshold:

            return "plantarflexion"

        return "neutral"

    # ========================================================
    # LEFT MOVEMENT CLASSIFICATION
    # ========================================================

    def left_movement(
        self,
        current_angle
    ):
        """
        Calculate and classify left ankle movement.

        Returns
        -------
        dict
            Relative angle and movement state.
        """

        relative_angle = (
            self.left_relative_angle(
                current_angle
            )
        )

        movement = (
            self.classify_relative_angle(
                relative_angle
            )
        )

        return {
            "relative_angle":
                relative_angle,

            "movement":
                movement
        }

    # ========================================================
    # RIGHT MOVEMENT CLASSIFICATION
    # ========================================================

    def right_movement(
        self,
        current_angle
    ):
        """
        Calculate and classify right ankle movement.

        Returns
        -------
        dict
            Relative angle and movement state.
        """

        relative_angle = (
            self.right_relative_angle(
                current_angle
            )
        )

        movement = (
            self.classify_relative_angle(
                relative_angle
            )
        )

        return {
            "relative_angle":
                relative_angle,

            "movement":
                movement
        }

    # ========================================================
    # CALCULATE BOTH
    # ========================================================

    def calculate_relative(
        self,
        left_angle,
        right_angle
    ):
        """
        Calculate relative ankle movement
        for both sides.

        Existing MMX interface is preserved.
        """

        return {
            "left":
                self.left_relative_angle(
                    left_angle
                ),

            "right":
                self.right_relative_angle(
                    right_angle
                )
        }

    # ========================================================
    # CALCULATE + CLASSIFY BOTH
    # ========================================================

    def calculate_movement(
        self,
        left_angle,
        right_angle
    ):
        """
        Calculate relative angle and movement
        classification for both ankles.

        Returns
        -------
        dict

            {
                "left": {
                    "relative_angle": ...,
                    "movement": ...
                },

                "right": {
                    "relative_angle": ...,
                    "movement": ...
                }
            }
        """

        return {
            "left":
                self.left_movement(
                    left_angle
                ),

            "right":
                self.right_movement(
                    right_angle
                )
        }


