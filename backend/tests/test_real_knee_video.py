from pathlib import Path

import cv2
import numpy as np

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle_with_confidence,
    calculate_2d_knee_angle
)


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    ROOT
    / "models"
    / "pose_landmarker"
    / "pose_landmarker_full.task"
)

VIDEO_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "knee_flexion.mp4"
)


def main():

    print("=" * 80)
    print("MMX REAL KNEE VIDEO VALIDATION")
    print("=" * 80)

    print(f"\nVideo:\n{VIDEO_PATH}")
    print(f"\nModel:\n{MODEL_PATH}")

    # ========================================================
    # FILE VALIDATION
    # ========================================================

    print("\n" + "=" * 80)
    print("FILE VALIDATION")
    print("=" * 80)

    assert MODEL_PATH.exists(), (
        f"Pose model not found:\n{MODEL_PATH}"
    )

    assert VIDEO_PATH.exists(), (
        f"Video not found:\n{VIDEO_PATH}"
    )

    print("Model file : FOUND")
    print("Video file : FOUND")

    # ========================================================
    # OPEN VIDEO
    # ========================================================

    cap = cv2.VideoCapture(
        str(VIDEO_PATH)
    )

    if not cap.isOpened():
        raise RuntimeError(
            f"Could not open video:\n{VIDEO_PATH}"
        )

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    fps = cap.get(
        cv2.CAP_PROP_FPS
    )

    width = int(
        cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    )

    height = int(
        cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    )

    duration = (
        total_frames / fps
        if fps > 0
        else 0.0
    )

    print("\n" + "=" * 80)
    print("VIDEO INFORMATION")
    print("=" * 80)

    print(
        f"\nFrames   : {total_frames}"
    )

    print(
        f"FPS      : {fps:.2f}"
    )

    print(
        f"Resolution: {width} x {height}"
    )

    print(
        f"Duration : {duration:.2f} seconds"
    )

    # ========================================================
    # CREATE MEDIAPIPE DETECTOR
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # ========================================================
    # STORAGE
    # ========================================================

    frame_numbers = []

    angles_2d = []
    angles_3d = []
    confidences = []

    valid_frames = 0
    processed_frames = 0

    try:

        print("\n" + "=" * 80)
        print("PROCESSING VIDEO")
        print("=" * 80)

        while True:

            success, frame = cap.read()

            if not success:
                break

            processed_frames += 1

            # ------------------------------------------------
            # MediaPipe adapter expects an image.
            # ------------------------------------------------

            result = detector.detect(
                frame
            )

            world_landmarks = (
                extract_world_landmarks(
                    result
                )
            )

            image_landmarks = (
                extract_image_landmarks(
                    result
                )
            )

            if (
                world_landmarks is None
                or image_landmarks is None
            ):
                continue

            if (
                len(world_landmarks) < 33
                or len(image_landmarks) < 33
            ):
                continue

            # ------------------------------------------------
            # LEFT KNEE LANDMARKS
            # ------------------------------------------------

            world_hip = world_landmarks[23]
            world_knee = world_landmarks[25]
            world_ankle = world_landmarks[27]

            image_hip = image_landmarks[23]
            image_knee = image_landmarks[25]
            image_ankle = image_landmarks[27]

            # ------------------------------------------------
            # 3D KNEE FLEXION
            # ------------------------------------------------

            measurement_3d = (
                calculate_knee_angle_with_confidence(
                    world_hip,
                    world_knee,
                    world_ankle
                )
            )

            if not measurement_3d["valid"]:
                continue

            angle_3d = (
                measurement_3d["angle"]
            )

            # ------------------------------------------------
            # 2D KNEE FLEXION
            # ------------------------------------------------

            angle_2d = calculate_2d_knee_angle(
                image_hip,
                image_knee,
                image_ankle
            )

            if angle_2d is None:
                continue

            # ------------------------------------------------
            # STORE
            # ------------------------------------------------

            valid_frames += 1

            frame_numbers.append(
                processed_frames
            )

            angles_2d.append(
                float(angle_2d)
            )

            angles_3d.append(
                float(angle_3d)
            )

            confidences.append(
                float(
                    measurement_3d[
                        "confidence"
                    ]
                )
            )

            # ------------------------------------------------
            # PRINT PROGRESS
            # ------------------------------------------------

            if (
                processed_frames % 30 == 0
                or processed_frames == 1
            ):

                print(
                    f"Frame {processed_frames:4d} | "
                    f"2D: {angle_2d:7.2f}° | "
                    f"3D: {angle_3d:7.2f}° | "
                    f"Confidence: "
                    f"{measurement_3d['confidence']:.3f}"
                )

    finally:

        cap.release()
        detector.close()

    # ========================================================
    # VALIDATION
    # ========================================================

    print("\n" + "=" * 80)
    print("VIDEO PROCESSING SUMMARY")
    print("=" * 80)

    print(
        f"\nFrames processed : "
        f"{processed_frames}"
    )

    print(
        f"Valid pose frames: "
        f"{valid_frames}"
    )

    if processed_frames > 0:

        detection_rate = (
            valid_frames /
            processed_frames *
            100.0
        )

    else:

        detection_rate = 0.0

    print(
        f"Pose detection rate: "
        f"{detection_rate:.2f}%"
    )

    assert processed_frames > 0

    assert valid_frames > 0

    # ========================================================
    # CONVERT TO NUMPY
    # ========================================================

    angles_2d = np.asarray(
        angles_2d,
        dtype=np.float64
    )

    angles_3d = np.asarray(
        angles_3d,
        dtype=np.float64
    )

    confidences = np.asarray(
        confidences,
        dtype=np.float64
    )

    # ========================================================
    # STATISTICS
    # ========================================================

    difference = (
        angles_3d -
        angles_2d
    )

    absolute_difference = np.abs(
        difference
    )

    print("\n" + "=" * 80)
    print("2D vs 3D KNEE FLEXION")
    print("=" * 80)

    print("\n2D FLEXION")

    print(
        f"Minimum : "
        f"{np.min(angles_2d):.2f}°"
    )

    print(
        f"Maximum : "
        f"{np.max(angles_2d):.2f}°"
    )

    print(
        f"Mean    : "
        f"{np.mean(angles_2d):.2f}°"
    )

    print(
        f"Median  : "
        f"{np.median(angles_2d):.2f}°"
    )

    print("\n3D FLEXION")

    print(
        f"Minimum : "
        f"{np.min(angles_3d):.2f}°"
    )

    print(
        f"Maximum : "
        f"{np.max(angles_3d):.2f}°"
    )

    print(
        f"Mean    : "
        f"{np.mean(angles_3d):.2f}°"
    )

    print(
        f"Median  : "
        f"{np.median(angles_3d):.2f}°"
    )

    print("\n2D vs 3D DIFFERENCE")

    print(
        f"Mean difference : "
        f"{np.mean(difference):.2f}°"
    )

    print(
        f"Mean absolute difference : "
        f"{np.mean(absolute_difference):.2f}°"
    )

    print(
        f"Maximum absolute difference : "
        f"{np.max(absolute_difference):.2f}°"
    )

    print("\nCONFIDENCE")

    print(
        f"Mean confidence : "
        f"{np.mean(confidences):.3f}"
    )

    print(
        f"Minimum confidence : "
        f"{np.min(confidences):.3f}"
    )

    # ========================================================
    # SAMPLE FRAMES
    # ========================================================

    print("\n" + "=" * 80)
    print("SAMPLE MEASUREMENTS")
    print("=" * 80)

    sample_count = min(
        10,
        len(angles_2d)
    )

    sample_indices = np.linspace(
        0,
        len(angles_2d) - 1,
        sample_count,
        dtype=int
    )

    print(
        "\nFrame | 2D Flexion | 3D Flexion | Difference"
    )

    print("-" * 55)

    for index in sample_indices:

        frame_number = (
            frame_numbers[index]
        )

        angle_2d = (
            angles_2d[index]
        )

        angle_3d = (
            angles_3d[index]
        )

        diff = (
            angle_3d -
            angle_2d
        )

        print(
            f"{frame_number:5d} | "
            f"{angle_2d:10.2f}° | "
            f"{angle_3d:10.2f}° | "
            f"{diff:10.2f}°"
        )

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("REAL KNEE VIDEO VALIDATION COMPLETED")
    print("=" * 80)

    print(
        "\nThe complete knee-flexion video was "
        "processed successfully."
    )

    print(
        "No measurement algorithm was modified "
        "during this diagnostic test."
    )

    print("=" * 80)


if __name__ == "__main__":
    main()