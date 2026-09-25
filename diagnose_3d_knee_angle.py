"""
DIAGNOSTIC ONLY - reads and reports, never modifies production
files or values.

Traces the real 3D left-knee angle frame-by-frame from
data/knee_validation/knee_flexion.mp4, using the EXISTING,
UNMODIFIED production functions:

    mediapipe_adapter.MediaPipePoseDetector
    mediapipe_adapter.extract_world_landmarks
    joint_angles.calculate_joint_angle_with_confidence

For selected frames it prints:

    - frame number
    - left hip / knee / ankle 3D world coordinates
    - raw 3D knee angle (geometric angle at the knee vertex,
      i.e. BEFORE the 180 - angle flexion conversion that
      engine.py applies downstream)

It also reports the min/max raw angle across ALL valid frames
(not just the sampled ones) and which frame each occurred at.

Nothing here changes start_angle, target_angle, tolerance, EMA,
ROM, the repetition detector, calibration, or MediaPipe
configuration. This script does not import or touch
ExerciseAnalyzer, RobustRepetitionDetector, ExerciseConfig,
ExerciseStartCalibration, or MeasurementQualityChecker at all.
"""

from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
)
from backend.mmx_kinematics.joint_angles import (
    calculate_joint_angle_with_confidence,
)


ROOT = Path(__file__).resolve().parent

MODEL_PATH = (
    ROOT / "models" / "pose_landmarker" / "pose_landmarker_full.task"
)

VIDEO_PATH = (
    ROOT / "data" / "knee_validation" / "knee_flexion.mp4"
)

SAMPLE_FRAMES = {1, 100, 200, 300, 400, 500, 600, 700}

MIN_VISIBILITY = 0.60

LEFT_HIP = 23
LEFT_KNEE = 25
LEFT_ANKLE = 27


def format_point(landmark):
    return (
        f"(x={landmark.x:.4f}, "
        f"y={landmark.y:.4f}, "
        f"z={landmark.z:.4f}, "
        f"vis={landmark.visibility:.3f})"
    )


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    if not VIDEO_PATH.exists():
        raise FileNotFoundError(
            f"Video not found: {VIDEO_PATH}"
        )

    detector = MediaPipePoseDetector(model_path=MODEL_PATH)

    capture = cv2.VideoCapture(str(VIDEO_PATH))

    frame_number = 0

    min_angle = None
    min_angle_frame = None
    max_angle = None
    max_angle_frame = None

    valid_count = 0

    print("=" * 80)
    print("MMX 3D LEFT-KNEE ANGLE DIAGNOSTIC (READ-ONLY)")
    print("=" * 80)
    print(f"\nVideo: {VIDEO_PATH}")
    print(f"Model: {MODEL_PATH}\n")

    try:
        while True:
            ok, frame = capture.read()

            if not ok:
                break

            frame_number += 1

            result = detector.detect_frame(frame)

            world_landmarks = extract_world_landmarks(result)

            if world_landmarks is None:
                continue

            if len(world_landmarks) < 33:
                continue

            hip = world_landmarks[LEFT_HIP]
            knee = world_landmarks[LEFT_KNEE]
            ankle = world_landmarks[LEFT_ANKLE]

            # Unmodified production function - raw geometric
            # angle at the knee, NOT the 180-angle flexion
            # conversion engine.py applies downstream.
            result_angle = calculate_joint_angle_with_confidence(
                hip, knee, ankle, MIN_VISIBILITY
            )

            if not result_angle["valid"]:
                continue

            raw_angle = result_angle["angle"]
            valid_count += 1

            if min_angle is None or raw_angle < min_angle:
                min_angle = raw_angle
                min_angle_frame = frame_number

            if max_angle is None or raw_angle > max_angle:
                max_angle = raw_angle
                max_angle_frame = frame_number

            if frame_number in SAMPLE_FRAMES:
                print(f"Frame {frame_number}")
                print(f"  Left hip   : {format_point(hip)}")
                print(f"  Left knee  : {format_point(knee)}")
                print(f"  Left ankle : {format_point(ankle)}")
                print(
                    f"  Raw 3D knee angle "
                    f"(geometric, pre-flexion-conversion): "
                    f"{raw_angle:.2f}°"
                )
                print()

    finally:
        capture.release()
        detector.close()

    print("=" * 80)
    print("SUMMARY (raw geometric angle, all valid frames)")
    print("=" * 80)
    print(f"Total frames read : {frame_number}")
    print(f"Valid measurements: {valid_count}")
    print(
        f"Minimum raw angle : {min_angle:.2f}° "
        f"at frame {min_angle_frame}"
    )
    print(
        f"Maximum raw angle : {max_angle:.2f}° "
        f"at frame {max_angle_frame}"
    )


if __name__ == "__main__":
    main()
