"""
Multi-joint exercise analysis.

This module supports exercises that require multiple
joint measurements, such as squats.

The analyzer uses:

    MediaPipe landmarks
        ↓
    Generic joint measurements
        ↓
    Existing angle-based analysis
"""

from .exercise_analyzer import ExerciseAnalyzer

from .exercise_measurements import (
    calculate_multi_joint_measurements,
)


class MultiJointAnalyzer:
    """
    Analyzer for exercises involving multiple joints.

    The primary joint is processed through the existing
    ExerciseAnalyzer pipeline.

    Secondary joints are measured and their validity
    is tracked.
    """

    def __init__(
        self,
        definition,
        primary_analyzer=None,
        **kwargs,
    ):
        """
        Parameters
        ----------
        definition:
            MultiJointExerciseDefinition.

        primary_analyzer:
            Optional existing ExerciseAnalyzer.

        **kwargs:
            Passed to ExerciseAnalyzer when creating
            the primary analyzer.
        """

        self.definition = definition

        # ====================================================
        # PRIMARY ANALYZER
        # ====================================================

        if primary_analyzer is None:

            # The primary_joint is a measurement name
            # belonging to this multi-joint definition.
            #
            # It is NOT an exercise-definition ID.
            #
            # Therefore, do not look it up in the
            # single-joint exercise registry.
            #
            # The multi-joint definition already contains
            # the correct exercise configuration.

            self.primary_analyzer = (
                ExerciseAnalyzer(
                    joint_name=(
                        definition.primary_joint
                    ),
                    start_angle=(
                        definition.start_angle
                    ),
                    target_angle=(
                        definition.target_angle
                    ),
                    direction=(
                        definition.direction
                    ),
                    tolerance=(
                        definition.tolerance
                    ),
                    confirmation_frames=(
                        definition.confirmation_frames
                    ),
                    **kwargs,
                )
            )

            # Preserve the multi-joint exercise name.
            self.primary_analyzer.config.name = (
                definition.name
            )

        else:

            self.primary_analyzer = (
                primary_analyzer
            )

        # ====================================================
        # MEASUREMENT STORAGE
        # ====================================================

        self.measurements = {
            measurement.name: None
            for measurement
            in definition.measurements
        }

        self.measurement_validity = {
            measurement.name: False
            for measurement
            in definition.measurements
        }

    # ========================================================
    # LANDMARK PIPELINE
    # ========================================================

    def update_from_landmarks(
        self,
        landmarks,
        min_visibility=0.60,
    ):
        """
        Calculate all joint measurements from landmarks
        and pass the resulting angles through the existing
        multi-joint analysis pipeline.

        Parameters
        ----------
        landmarks:
            Dictionary or object containing MediaPipe-style
            landmarks.

        min_visibility:
            Minimum confidence required for a valid
            measurement.

        Returns
        -------
        dict
            Complete multi-joint analysis result.
        """

        measurement_results = (
            calculate_multi_joint_measurements(
                landmarks,
                self.definition,
                min_visibility=min_visibility,
            )
        )

        # ----------------------------------------------------
        # Convert measurement results into angles
        # ----------------------------------------------------

        angles = {}

        for name, result in (
            measurement_results.items()
        ):

            if result["valid"]:
                angles[name] = result["angle"]

            else:
                angles[name] = None

        # ----------------------------------------------------
        # Existing multi-joint pipeline
        # ----------------------------------------------------

        result = self.update(
            angles
        )

        # ----------------------------------------------------
        # Preserve measurement metadata
        # ----------------------------------------------------

        result["measurement_details"] = (
            measurement_results
        )

        return result

    # ========================================================
    # ANGLE PIPELINE
    # ========================================================

    def update(
        self,
        angles,
    ):
        """
        Process one set of joint-angle measurements.

        Parameters
        ----------
        angles:
            Dictionary mapping joint names to measured angles.

        Example
        -------
        {
            "left_knee": 165.0,
            "right_knee": 166.0,
            "left_hip": 170.0,
            "right_hip": 171.0,
        }
        """

        if angles is None:
            angles = {}

        if not isinstance(
            angles,
            dict,
        ):
            raise TypeError(
                "angles must be a dictionary"
            )

        # ====================================================
        # STORE MEASUREMENTS
        # ====================================================

        for name in self.measurements:

            if name in angles:

                value = angles[name]

                self.measurements[name] = (
                    value
                )

                self.measurement_validity[name] = (
                    value is not None
                )

            else:

                self.measurements[name] = None

                self.measurement_validity[name] = (
                    False
                )

        # ====================================================
        # PRIMARY JOINT
        # ====================================================

        primary_angle = angles.get(
            self.definition.primary_joint
        )

        primary_result = (
            self.primary_analyzer.update(
                primary_angle
            )
        )

        # ====================================================
        # BUILD MULTI-JOINT RESULT
        # ====================================================

        return {
            "exercise": (
                self.definition.name
            ),

            "primary_joint": (
                self.definition.primary_joint
            ),

            "primary_result": (
                primary_result
            ),

            "measurements": dict(
                self.measurements
            ),

            "measurement_validity": dict(
                self.measurement_validity
            ),

            "all_measurements_available": (
                all(
                    self.measurement_validity.values()
                )
            ),

            "valid_measurement_count": (
                sum(
                    self.measurement_validity.values()
                )
            ),

            "total_measurements": (
                len(
                    self.measurements
                )
            ),
        }

    # ========================================================
    # STATUS
    # ========================================================

    def get_status(self):
        """
        Return the current multi-joint analyzer status.
        """

        return {
            "exercise": (
                self.definition.name
            ),

            "primary_joint": (
                self.definition.primary_joint
            ),

            "primary_result": (
                self.primary_analyzer.get_status()
            ),

            "measurements": dict(
                self.measurements
            ),

            "measurement_validity": dict(
                self.measurement_validity
            ),

            "all_measurements_available": (
                all(
                    self.measurement_validity.values()
                )
            ),

            "valid_measurement_count": (
                sum(
                    self.measurement_validity.values()
                )
            ),

            "total_measurements": (
                len(
                    self.measurements
                )
            ),
        }

    # ========================================================
    # CONFIGURATION
    # ========================================================

    def get_config(self):
        """
        Return the multi-joint exercise definition.
        """

        return self.definition

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        """
        Reset the analyzer and all stored measurements.
        """

        self.primary_analyzer.reset()

        for name in self.measurements:

            self.measurements[name] = None

            self.measurement_validity[name] = False