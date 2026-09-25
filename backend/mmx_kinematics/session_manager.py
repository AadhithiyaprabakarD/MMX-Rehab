"""
MMX Session Manager

Manages one rehabilitation exercise session.

This component is responsible for session state only.
It does not perform pose detection, kinematics, ROM calculation,
or repetition detection.
"""

from datetime import datetime


class SessionManager:

    def __init__(
        self,
        exercise_name,
        joint_name
    ):
        """
        Parameters
        ----------
        exercise_name : str
            Name of the rehabilitation exercise.

        joint_name : str
            Joint being analyzed.
        """

        if not exercise_name:
            raise ValueError(
                "exercise_name must not be empty"
            )

        if not joint_name:
            raise ValueError(
                "joint_name must not be empty"
            )

        self.exercise_name = exercise_name
        self.joint_name = joint_name

        self.reset()

    # ========================================================
    # RESET
    # ========================================================

    def reset(self):
        """
        Reset the session to its initial state.
        """

        self.active = False

        self.start_time = None
        self.end_time = None

        self.repetitions = 0
        self.rom = 0.0

        self.target_reached = False
        self.feedback = None

    # ========================================================
    # START SESSION
    # ========================================================

    def start(self):
        """
        Start a new rehabilitation session.
        """

        self.active = True

        self.start_time = datetime.now()
        self.end_time = None

        self.repetitions = 0
        self.rom = 0.0

        self.target_reached = False
        self.feedback = None

        return self.get_status()

    # ========================================================
    # UPDATE SESSION
    # ========================================================

    def update(
        self,
        repetitions,
        rom,
        target_reached,
        feedback
    ):
        """
        Update the current session with exercise results.
        """

        if not self.active:
            return self.get_status()

        self.repetitions = int(
            repetitions
        )

        self.rom = float(
            rom
        )

        self.target_reached = bool(
            target_reached
        )

        self.feedback = feedback

        return self.get_status()

    # ========================================================
    # END SESSION
    # ========================================================

    def end(self):
        """
        End the current session.
        """

        if self.active:
            self.end_time = datetime.now()
            self.active = False

        return self.get_status()

    # ========================================================
    # DURATION
    # ========================================================

    def _get_duration(self):
        """
        Calculate session duration in seconds.
        """

        if self.start_time is None:
            return 0.0

        end_time = (
            self.end_time
            if self.end_time is not None
            else datetime.now()
        )

        duration = (
            end_time - self.start_time
        ).total_seconds()

        return max(
            float(duration),
            0.0
        )

    # ========================================================
    # STATUS
    # ========================================================

    def get_status(self):
        """
        Return the current session state.
        """

        return {
            "active": self.active,
            "exercise": self.exercise_name,
            "joint": self.joint_name,
            "start_time": (
                self.start_time.isoformat()
                if self.start_time is not None
                else None
            ),
            "end_time": (
                self.end_time.isoformat()
                if self.end_time is not None
                else None
            ),
            "duration_seconds": self._get_duration(),
            "repetitions": self.repetitions,
            "rom": float(self.rom),
            "target_reached": self.target_reached,
            "feedback": self.feedback
        }