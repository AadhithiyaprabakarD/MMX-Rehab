"""
MMX Exercise Feedback

Evaluates exercise performance using configured target
angle and observed movement results.

This module provides rule-based exercise feedback.
It does not provide medical diagnosis.
"""


class ExerciseFeedback:

    def __init__(
        self,
        target_angle,
        tolerance=5.0
    ):
        """
        Parameters
        ----------
        target_angle : float
            Desired minimum angle for the exercise.

        tolerance : float
            Allowed deviation from the target angle.
        """

        if target_angle is None:
            raise ValueError(
                "target_angle must not be None"
            )

        if tolerance < 0:
            raise ValueError(
                "tolerance must not be negative"
            )

        self.target_angle = float(
            target_angle
        )

        self.tolerance = float(
            tolerance
        )

    # ========================================================
    # EVALUATE EXERCISE
    # ========================================================

    def evaluate(
        self,
        minimum_angle,
        maximum_angle,
        repetitions
    ):
        """
        Evaluate the observed exercise performance.

        For exercises such as knee flexion, a lower angle
        represents greater flexion.

        Therefore the target is considered reached when
        the observed minimum angle is at or below:

            target_angle + tolerance
        """

        repetitions = int(
            repetitions
        )

        # ----------------------------------------------------
        # INVALID / EMPTY SESSION
        # ----------------------------------------------------

        if (
            minimum_angle is None
            or maximum_angle is None
            or repetitions <= 0
        ):
            return {
                "target_angle": self.target_angle,
                "tolerance": self.tolerance,
                "minimum_angle": minimum_angle,
                "maximum_angle": maximum_angle,
                "repetitions": repetitions,
                "target_reached": False,
                "rom_adequate": False,
                "feedback": (
                    "No completed exercise movement detected."
                )
            }

        minimum_angle = float(
            minimum_angle
        )

        maximum_angle = float(
            maximum_angle
        )

        # ----------------------------------------------------
        # TARGET CHECK
        # ----------------------------------------------------

        target_limit = (
            self.target_angle
            + self.tolerance
        )

        target_reached = (
            minimum_angle
            <= target_limit
        )

        # ----------------------------------------------------
        # ROM
        # ----------------------------------------------------

        rom = (
            maximum_angle
            - minimum_angle
        )

        rom_adequate = (
            target_reached
        )

        # ----------------------------------------------------
        # FEEDBACK
        # ----------------------------------------------------

        if target_reached:

            feedback = (
                "Good range of motion. "
                "Target movement was reached."
            )

        else:

            difference = (
                minimum_angle
                - target_limit
            )

            feedback = (
                "Increase the range of movement. "
                f"Approximately {difference:.1f}° "
                "more movement is needed to reach "
                "the configured target."
            )

        # ----------------------------------------------------
        # RESULT
        # ----------------------------------------------------

        return {
            "target_angle": self.target_angle,
            "tolerance": self.tolerance,
            "minimum_angle": minimum_angle,
            "maximum_angle": maximum_angle,
            "rom": float(rom),
            "repetitions": repetitions,
            "target_reached": target_reached,
            "rom_adequate": rom_adequate,
            "feedback": feedback
        }