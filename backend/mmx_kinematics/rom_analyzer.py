"""
MMX Range of Motion Analyzer

Tracks the range of motion of a joint over time.

The analyzer is joint-agnostic. It works with any
angle measurement supplied to it.

Example:

    angles = [175, 160, 140, 120, 100, 120, 145, 170]

ROM = maximum angle - minimum angle
"""



class ROMAnalyzer:

    def __init__(self):

        self.reset()

    def update(self, angle):

        """
        Add one valid joint-angle measurement.

        Returns the current ROM.
        """

        if angle is None:
            return self.get_rom()

        angle = float(angle)

        if self.minimum is None:
            self.minimum = angle

        else:
            self.minimum = min(
                self.minimum,
                angle
            )

        if self.maximum is None:
            self.maximum = angle

        else:
            self.maximum = max(
                self.maximum,
                angle
            )

        return self.get_rom()

    def get_minimum(self):

        return self.minimum

    def get_maximum(self):

        return self.maximum

    def get_rom(self):

        if (
            self.minimum is None
            or self.maximum is None
        ):
            return 0.0

        return float(
            self.maximum - self.minimum
        )

    def get_summary(self):

        return {
            "minimum": self.minimum,
            "maximum": self.maximum,
            "rom": self.get_rom()
        }

    def reset(self):

        """
        Clear all accumulated measurements.
        """

        self.minimum = None
        self.maximum = None