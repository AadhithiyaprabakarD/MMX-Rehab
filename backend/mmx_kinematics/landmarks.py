from dataclasses import dataclass
import numpy as np


@dataclass
class Landmark3D:
    """
    Represents one MediaPipe 3D pose landmark.
    """

    x: float
    y: float
    z: float
    visibility: float = 1.0

    def vector(self):
        """
        Convert landmark coordinates into a NumPy vector.
        """
        return np.array(
            [self.x, self.y, self.z],
            dtype=np.float64
        )


# MediaPipe Pose Landmark IDs

LEFT_SHOULDER = 11
RIGHT_SHOULDER = 12

LEFT_ELBOW = 13
RIGHT_ELBOW = 14

LEFT_WRIST = 15
RIGHT_WRIST = 16

LEFT_HIP = 23
RIGHT_HIP = 24

LEFT_KNEE = 25
RIGHT_KNEE = 26

LEFT_ANKLE = 27
RIGHT_ANKLE = 28