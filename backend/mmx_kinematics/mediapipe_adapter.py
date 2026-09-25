from pathlib import Path

import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from .landmarks import Landmark3D


class MediaPipePoseDetector:
    """
    MMX wrapper around MediaPipe Pose Landmarker.

    The detector is responsible only for:

        image/frame -> MediaPipe landmarks

    It does NOT calculate joint angles.

    Supports:

        1. Image file input
        2. OpenCV webcam frame input
    """

    def __init__(
        self,
        model_path,
        min_detection_confidence=0.6,
        min_presence_confidence=0.6,
        min_tracking_confidence=0.6
    ):

        model_path = Path(model_path)

        if not model_path.exists():

            raise FileNotFoundError(
                f"Pose model not found: {model_path}"
            )

        # ----------------------------------------------------
        # MEDIAPIPE OPTIONS
        # ----------------------------------------------------

        base_options = python.BaseOptions(
            model_asset_path=str(model_path)
        )

        options = vision.PoseLandmarkerOptions(

            base_options=base_options,

            running_mode=vision.RunningMode.IMAGE,

            num_poses=1,

            min_pose_detection_confidence=(
                min_detection_confidence
            ),

            min_pose_presence_confidence=(
                min_presence_confidence
            ),

            min_tracking_confidence=(
                min_tracking_confidence
            ),

            output_segmentation_masks=False
        )

        self.detector = (
            vision.PoseLandmarker
            .create_from_options(options)
        )

    # ========================================================
    # DETECT
    # ========================================================

    def detect(self, image_input):
        """
        Run MediaPipe pose detection.

        Supports:

            1. Image file path
            2. OpenCV BGR numpy frame

        Parameters
        ----------
        image_input :
            Path to image OR OpenCV frame.

        Returns
        -------
        MediaPipe PoseLandmarkerResult
        """

        # ----------------------------------------------------
        # OPENCV FRAME
        # ----------------------------------------------------

        if hasattr(
            image_input,
            "shape"
        ):

            if image_input is None:

                raise ValueError(
                    "Input frame is None."
                )

            if image_input.size == 0:

                raise ValueError(
                    "Input frame is empty."
                )

            # OpenCV uses BGR.
            # MediaPipe expects SRGB.

            image_rgb = cv2.cvtColor(
                image_input,
                cv2.COLOR_BGR2RGB
            )

            image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=image_rgb
            )

            return self.detector.detect(
                image
            )

        # ----------------------------------------------------
        # IMAGE FILE
        # ----------------------------------------------------

        image_path = Path(
            image_input
        )

        if not image_path.exists():

            raise FileNotFoundError(
                f"Input image not found: "
                f"{image_path}"
            )

        image = mp.Image.create_from_file(
            str(image_path)
        )

        return self.detector.detect(
            image
        )

    # ========================================================
    # DETECT FRAME
    # ========================================================

    def detect_frame(self, frame):
        """
        Detect pose from an OpenCV webcam frame.

        Parameters
        ----------
        frame : numpy.ndarray
            OpenCV BGR image.

        Returns
        -------
        MediaPipe PoseLandmarkerResult
        """

        if frame is None:

            raise ValueError(
                "Input frame is None."
            )

        if frame.size == 0:

            raise ValueError(
                "Input frame is empty."
            )

        # ----------------------------------------------------
        # BGR -> RGB
        # ----------------------------------------------------

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # ----------------------------------------------------
        # CREATE MEDIAPIPE IMAGE
        # ----------------------------------------------------

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        # ----------------------------------------------------
        # RUN DETECTION
        # ----------------------------------------------------

        result = self.detector.detect(
            mp_image
        )

        return result

    # ========================================================
    # CLOSE
    # ========================================================

    def close(self):
        """
        Release MediaPipe resources.
        """

        self.detector.close()


# ============================================================
# WORLD LANDMARK CONVERSION
# ============================================================

def convert_world_landmarks(
    world_landmarks
):
    """
    Convert MediaPipe world landmarks
    into MMX Landmark3D objects.
    """

    converted = []

    for landmark in world_landmarks:

        visibility = getattr(
            landmark,
            "visibility",
            1.0
        )

        converted.append(

            Landmark3D(

                x=float(
                    landmark.x
                ),

                y=float(
                    landmark.y
                ),

                z=float(
                    landmark.z
                ),

                visibility=float(
                    visibility
                )
            )
        )

    return converted


# ============================================================
# EXTRACT WORLD LANDMARKS
# ============================================================

def extract_world_landmarks(
    result
):

    if result is None:

        return None

    if not result.pose_world_landmarks:

        return None

    world_landmarks = (
        result.pose_world_landmarks[0]
    )

    return convert_world_landmarks(
        world_landmarks
    )


# ============================================================
# EXTRACT IMAGE LANDMARKS
# ============================================================

def extract_image_landmarks(
    result
):
    """
    Extract MediaPipe image-space (2D)
    pose landmarks.

    For 2D joint-angle calculations,
    only x and y are used.

    Returns
    -------
    list
        MediaPipe image landmarks

    None
        If no pose is detected.
    """

    if result is None:

        return None

    if not result.pose_landmarks:

        return None

    return result.pose_landmarks[0]