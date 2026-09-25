"""
Exercise session integration.

Connects the generic MMX measurement pipeline
to single-joint and multi-joint exercise analysis.

Pipeline:

    MMXProcessor
        ↓
    filtered joint measurements
        ↓
    ExerciseSession
        ↓
    ExerciseAnalyzer / MultiJointAnalyzer
        ↓
    exercise result
"""


from .exercise_analyzer import ExerciseAnalyzer
from .multi_joint_analyzer import MultiJointAnalyzer


class ExerciseSession:
    """
    Connect the generic MMX processor output
    to an exercise analyzer.

    The session does NOT calculate angles.

    It receives already-processed joint measurements
    from MMXProcessor.
    """

    def __init__(
        self,
        analyzer
    ):
        """
        Parameters
        ----------
        analyzer :
            ExerciseAnalyzer or MultiJointAnalyzer.
        """

        if not isinstance(
            analyzer,
            (
                ExerciseAnalyzer,
                MultiJointAnalyzer,
            )
        ):
            raise TypeError(
                "analyzer must be an "
                "ExerciseAnalyzer or MultiJointAnalyzer"
            )

        self.analyzer = analyzer

    # ========================================================
    # PROCESS MMX RESULT
    # ========================================================

    def update(
        self,
        mmx_result
    ):
        """
        Process one MMXProcessor result.

        Parameters
        ----------
        mmx_result : dict
            Result returned by MMXProcessor.process().

        Returns
        -------
        dict
            Exercise analysis result.
        """

        if mmx_result is None:
            raise ValueError(
                "mmx_result cannot be None"
            )

        if not isinstance(
            mmx_result,
            dict
        ):
            raise TypeError(
                "mmx_result must be a dictionary"
            )

        # ----------------------------------------------------
        # INVALID FRAME
        # ----------------------------------------------------

        if not mmx_result.get(
            "valid",
            False
        ):

            return {
                "valid": False,
                "reason": mmx_result.get(
                    "reason",
                    "Invalid MMX frame"
                ),
                "exercise": (
                    self._exercise_name()
                ),
            }

        joints = mmx_result.get(
            "joints",
            {}
        )

        if not isinstance(
            joints,
            dict
        ):
            raise TypeError(
                "mmx_result['joints'] must be a dictionary"
            )

        # ====================================================
        # MULTI-JOINT ANALYZER
        # ====================================================

        if isinstance(
            self.analyzer,
            MultiJointAnalyzer
        ):

            angles = {}

            for name in (
                self.analyzer.measurements
            ):

                joint = joints.get(
                    name
                )

                if (
                    joint is not None
                    and joint.get(
                        "valid",
                        False
                    )
                ):

                    angles[name] = joint.get(
                        "angle"
                    )

                else:

                    angles[name] = None

            result = self.analyzer.update(
                angles
            )

            result["mmx_valid"] = True

            return result

        # ====================================================
        # SINGLE-JOINT ANALYZER
        # ====================================================

        joint_name = (
            self.analyzer.config.joint_name
        )

        joint = joints.get(
            joint_name
        )

        if (
            joint is None
            or not joint.get(
                "valid",
                False
            )
        ):

            result = self.analyzer.update(
                None
            )

            result["mmx_valid"] = True

            return result

        # ----------------------------------------------------
        # USE FILTERED MMX ANGLE
        # ----------------------------------------------------

        angle = joint.get(
            "angle"
        )

        result = self.analyzer.update(
            angle
        )

        result["mmx_valid"] = True

        return result

    # ========================================================
    # EXERCISE NAME
    # ========================================================

    def _exercise_name(
        self
    ):
        """
        Return the configured exercise name.
        """

        if isinstance(
            self.analyzer,
            MultiJointAnalyzer
        ):
            return self.analyzer.definition.name

        return self.analyzer.config.name

    # ========================================================
    # STATUS
    # ========================================================

    def get_status(
        self
    ):
        """
        Return the current exercise-analysis status.
        """

        return self.analyzer.get_status()

    # ========================================================
    # RESET
    # ========================================================

    def reset(
        self
    ):
        """
        Reset the exercise analyzer.
        """

        self.analyzer.reset()