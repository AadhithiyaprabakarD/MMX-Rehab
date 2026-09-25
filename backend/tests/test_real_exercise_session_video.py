"""
MMX Real Exercise Session Video Validation

Pipeline:

    Video
      ↓
    MediaPipe Pose
      ↓
    World + Image Landmarks
      ↓
    MMXProcessor
      ↓
    ExerciseSession
      ↓
    ExerciseAnalyzer
      ↓
    EMA + ROM + Repetition Detection
"""

from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks,
)

from backend.mmx_kinematics.processor import (
    MMXProcessor,
)

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
)

from backend.mmx_kinematics.exercise_session import (
    ExerciseSession,
)


# ============================================================
# PATHS
# ============================================================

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


# ============================================================
# EXERCISE CONFIGURATION
# ============================================================

JOINT_NAME = "left_knee"

EXERCISE_NAME = "Knee Flexion"

START_ANGLE = 15.0
TARGET_ANGLE = 110.0

DIRECTION = "increasing"

TOLERANCE = 5.0

CONFIRMATION_FRAMES = 2

EMA_ALPHA = 0.1


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX REAL EXERCISE SESSION VIDEO VALIDATION")
    print("=" * 80)

    print(f"\nVideo:\n{VIDEO_PATH}")
    print(f"\nModel:\n{MODEL_PATH}")

    # ========================================================
    # FILE VALIDATION
    # ========================================================

    assert MODEL_PATH.exists(), (
        f"Pose model not found:\n{MODEL_PATH}"
    )

    assert VIDEO_PATH.exists(), (
        f"Video not found:\n{VIDEO_PATH}"
    )

    print("\nModel file : FOUND")
    print("Video file : FOUND")

    # ========================================================
    # CREATE COMPONENTS
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    processor = MMXProcessor(
        measurement_mode="3d",
        alpha=EMA_ALPHA,
    )

    analyzer = ExerciseAnalyzer(
        joint_name=JOINT_NAME,
        start_angle=START_ANGLE,
        target_angle=TARGET_ANGLE,
        ema_alpha=EMA_ALPHA,
        tolerance=TOLERANCE,
        confirmation_frames=CONFIRMATION_FRAMES,
        direction=DIRECTION,
    )

    session = ExerciseSession(
        analyzer
    )

    # ========================================================
    # OPEN VIDEO
    # ========================================================

    cap = cv2.VideoCapture(
        str(VIDEO_PATH)
    )

    assert cap.isOpened(), (
        f"Could not open video:\n{VIDEO_PATH}"
    )

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    fps = cap.get(
        cv2.CAP_PROP_FPS
    )

    # ========================================================
    # PROCESSING VARIABLES
    # ========================================================

    processed_frames = 0
    pose_frames = 0
    mmx_valid_frames = 0
    exercise_valid_frames = 0

    maximum_rom = 0.0

    minimum_filtered_angle = None
    maximum_filtered_angle = None

    target_reached_frame = None

    previous_target_reached = False

    last_result = None

    sample_every = max(
        total_frames // 10,
        1,
    )

    try:

        # ====================================================
        # PROCESS VIDEO
        # ====================================================

        print("\n" + "=" * 80)
        print("PROCESSING VIDEO")
        print("=" * 80)

        while True:

            success, frame = cap.read()

            if not success:
                break

            processed_frames += 1

            # ------------------------------------------------
            # MEDIAPIPE
            # ------------------------------------------------

            result = detector.detect(frame)

            world_landmarks = (
                extract_world_landmarks(result)
            )

            image_landmarks = (
                extract_image_landmarks(result)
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

            pose_frames += 1

            # ------------------------------------------------
            # MMX PROCESSOR
            # ------------------------------------------------

            mmx_result = processor.process(
                world_landmarks,
                image_landmarks,
            )

            if not mmx_result["valid"]:
                continue

            mmx_valid_frames += 1

            # ------------------------------------------------
            # EXERCISE SESSION
            # ------------------------------------------------

            exercise_result = session.update(
                mmx_result
            )

            last_result = exercise_result

            if not exercise_result["valid"]:
                continue

            exercise_valid_frames += 1

            # ------------------------------------------------
            # EXERCISE DATA
            # ------------------------------------------------

            filtered_angle = exercise_result.get(
                "filtered_angle"
            )

            rom = exercise_result.get(
                "rom"
            )

            repetitions = exercise_result.get(
                "repetitions"
            )

            state = exercise_result.get(
                "state"
            )

            target_reached = exercise_result.get(
                "target_reached",
                False,
            )

            # ------------------------------------------------
            # ANGLE TRACKING
            # ------------------------------------------------

            if filtered_angle is not None:

                filtered_angle = float(
                    filtered_angle
                )

                if (
                    minimum_filtered_angle is None
                    or filtered_angle
                    < minimum_filtered_angle
                ):
                    minimum_filtered_angle = (
                        filtered_angle
                    )

                if (
                    maximum_filtered_angle is None
                    or filtered_angle
                    > maximum_filtered_angle
                ):
                    maximum_filtered_angle = (
                        filtered_angle
                    )

            # ------------------------------------------------
            # ROM
            # ------------------------------------------------

            if rom is not None:

                maximum_rom = max(
                    maximum_rom,
                    float(rom),
                )

            # ------------------------------------------------
            # TARGET DETECTION
            # ------------------------------------------------

            if (
                target_reached
                and not previous_target_reached
            ):

                target_reached_frame = (
                    processed_frames
                )

                print(
                    "\n>>> TARGET ZONE REACHED"
                )

                print(
                    f"Frame       : "
                    f"{processed_frames}"
                )

                print(
                    f"Filtered    : "
                    f"{filtered_angle:.2f}°"
                )

                print(
                    f"ROM         : "
                    f"{float(rom):.2f}°"
                )

            previous_target_reached = (
                target_reached
            )

            # ------------------------------------------------
            # PERIODIC OUTPUT
            # ------------------------------------------------

            if (
                processed_frames == 1
                or processed_frames % sample_every == 0
            ):

                print(
                    f"Frame {processed_frames:4d}"
                    f" | Filtered: "
                    f"{filtered_angle:7.2f}°"
                    f" | ROM: "
                    f"{float(rom):7.2f}°"
                    f" | Reps: "
                    f"{repetitions}"
                    f" | State: "
                    f"{state}"
                )

    finally:

        cap.release()
        detector.close()

    # ========================================================
    # FINAL STATUS
    # ========================================================

    final_status = session.get_status()

    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n" + "=" * 80)
    print("REAL EXERCISE SESSION VIDEO SUMMARY")
    print("=" * 80)

    print(
        f"\nTotal video frames : "
        f"{total_frames}"
    )

    print(
        f"Processed frames   : "
        f"{processed_frames}"
    )

    print(
        f"Pose frames        : "
        f"{pose_frames}"
    )

    print(
        f"MMX valid frames   : "
        f"{mmx_valid_frames}"
    )

    print(
        f"Exercise valid     : "
        f"{exercise_valid_frames}"
    )

    if processed_frames > 0:

        print(
            f"MMX valid rate     : "
            f"{mmx_valid_frames / processed_frames * 100:.2f}%"
        )

    # ========================================================
    # EXERCISE RESULTS
    # ========================================================

    print("\n" + "-" * 80)
    print("EXERCISE RESULTS")
    print("-" * 80)

    print(
        f"\nExercise           : "
        f"{EXERCISE_NAME}"
    )

    print(
        f"Joint              : "
        f"{JOINT_NAME}"
    )

    if minimum_filtered_angle is not None:

        print(
            f"Minimum filtered   : "
            f"{minimum_filtered_angle:.2f}°"
        )

    if maximum_filtered_angle is not None:

        print(
            f"Maximum filtered   : "
            f"{maximum_filtered_angle:.2f}°"
        )

    print(
        f"Maximum ROM        : "
        f"{maximum_rom:.2f}°"
    )

    print(
        f"Repetitions        : "
        f"{final_status.get('repetitions', 0)}"
    )

    print(
        f"Final state        : "
        f"{final_status.get('state')}"
    )

    print(
        f"Target reached     : "
        f"{final_status.get('target_reached')}"
    )

    if target_reached_frame is not None:

        print(
            f"Target first seen  : "
            f"Frame {target_reached_frame}"
        )

    else:

        print(
            "Target first seen  : NO"
        )

    # ========================================================
    # PIPELINE VALIDATION
    # ========================================================

    print("\n" + "-" * 80)
    print("PIPELINE VALIDATION")
    print("-" * 80)

    assert processed_frames > 0, (
        "No video frames were processed"
    )

    assert pose_frames > 0, (
        "No valid MediaPipe poses detected"
    )

    assert mmx_valid_frames > 0, (
        "MMXProcessor produced no valid frames"
    )

    assert exercise_valid_frames > 0, (
        "ExerciseSession produced no valid results"
    )

    assert last_result is not None, (
        "ExerciseSession produced no result"
    )

    print("\nVideo processing : PASSED")
    print("MediaPipe        : PASSED")
    print("MMXProcessor     : PASSED")
    print("ExerciseSession  : PASSED")
    print("ExerciseAnalyzer : PASSED")
    print("Temporal pipeline: PASSED")

    print("\n" + "=" * 80)
    print("MMX REAL EXERCISE SESSION VIDEO TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()