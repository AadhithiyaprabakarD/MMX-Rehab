"""
MMX Real 3D Knee Exercise Validation

Pipeline:

    Video
      ↓
    MediaPipe Pose
      ↓
    World Landmarks
      ↓
    MMX 3D Kinematics
      ↓
    3D Knee Angle
      ↓
    Exercise Configuration
      ↓
    Exercise Analyzer
      ↓
    EMA + ROM + Repetition Detection

Important distinction:

    Neutral angle
        = personalized calibration reference

    Exercise start angle
        = actual starting position used for repetition detection

    Exercise target angle
        = target position used for repetition detection
"""

from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks,
)

from backend.mmx_kinematics.engine import MMXEngine

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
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

# These are exercise positions.
# They are NOT the neutral calibration value.
EXERCISE_START_ANGLE = 15.0
EXERCISE_TARGET_ANGLE = 110.0

DIRECTION = "increasing"

TOLERANCE = 5.0

CONFIRMATION_FRAMES = 2

EMA_ALPHA = 0.1

CALIBRATION_SAMPLES = 20


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX REAL 3D KNEE EXERCISE VALIDATION")
    print("=" * 80)

    print("\nVideo:")
    print(VIDEO_PATH)

    print("\nModel:")
    print(MODEL_PATH)

    # ========================================================
    # FILE VALIDATION
    # ========================================================

    assert MODEL_PATH.exists(), (
        f"Model not found: {MODEL_PATH}"
    )

    assert VIDEO_PATH.exists(), (
        f"Video not found: {VIDEO_PATH}"
    )

    # ========================================================
    # INITIALIZE COMPONENTS
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    engine = MMXEngine()

    cap = cv2.VideoCapture(
        str(VIDEO_PATH)
    )

    assert cap.isOpened(), (
        f"Could not open video: {VIDEO_PATH}"
    )

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    try:

        # ====================================================
        # MULTI-FRAME NEUTRAL CALIBRATION
        # ====================================================

        print("\n" + "=" * 80)
        print("3D NEUTRAL CALIBRATION")
        print("=" * 80)

        calibration_angles = []

        while (
            len(calibration_angles)
            < CALIBRATION_SAMPLES
        ):

            ok, frame = cap.read()

            if not ok:
                break

            result = detector.detect(frame)

            world_landmarks = (
                extract_world_landmarks(result)
            )

            image_landmarks = (
                extract_image_landmarks(result)
            )

            if (
                world_landmarks is None
                or len(world_landmarks) < 33
            ):
                continue

            engine_result = (
                engine.process_landmarks(
                    world_landmarks,
                    image_landmarks,
                )
            )

            if not engine_result["valid"]:
                continue

            knee = (
                engine_result["joints"]
                .get(JOINT_NAME)
            )

            if knee is None:
                continue

            if not knee["valid"]:
                continue

            angle = float(
                knee["metric_angle"]
            )

            calibration_angles.append(angle)

        assert calibration_angles, (
            "No valid 3D calibration measurements"
        )

        neutral_angle = (
            sum(calibration_angles)
            / len(calibration_angles)
        )

        print(
            f"\nCalibration samples : "
            f"{len(calibration_angles)}"
        )

        print(
            f"Neutral angle       : "
            f"{neutral_angle:.2f}°"
        )

        print(
            f"Calibration minimum : "
            f"{min(calibration_angles):.2f}°"
        )

        print(
            f"Calibration maximum : "
            f"{max(calibration_angles):.2f}°"
        )

        # ====================================================
        # EXERCISE CONFIGURATION
        # ====================================================

        print("\n" + "=" * 80)
        print("EXERCISE CONFIGURATION")
        print("=" * 80)

        if DIRECTION == "increasing":

            start_threshold = (
                EXERCISE_START_ANGLE
                + TOLERANCE
            )

            target_threshold = (
                EXERCISE_TARGET_ANGLE
                - TOLERANCE
            )

        else:

            start_threshold = (
                EXERCISE_START_ANGLE
                - TOLERANCE
            )

            target_threshold = (
                EXERCISE_TARGET_ANGLE
                + TOLERANCE
            )

        print(
            "\nExercise          : "
            "3D Knee Flexion"
        )

        print(
            f"Joint             : "
            f"{JOINT_NAME}"
        )

        print(
            f"Neutral angle     : "
            f"{neutral_angle:.2f}°"
        )

        print(
            f"Start angle       : "
            f"{EXERCISE_START_ANGLE:.2f}°"
        )

        print(
            f"Target angle      : "
            f"{EXERCISE_TARGET_ANGLE:.2f}°"
        )

        print(
            f"Direction         : "
            f"{DIRECTION}"
        )

        print(
            f"Tolerance         : "
            f"{TOLERANCE:.2f}°"
        )

        print(
            f"Confirmation      : "
            f"{CONFIRMATION_FRAMES} frames"
        )

        print(
            f"EMA alpha         : "
            f"{EMA_ALPHA}"
        )

        print("\nSTART zone:")

        if DIRECTION == "increasing":

            print(
                f"<= {start_threshold:.2f}°"
            )

        else:

            print(
                f">= {start_threshold:.2f}°"
            )

        print("\nTARGET zone:")

        if DIRECTION == "increasing":

            print(
                f">= {target_threshold:.2f}°"
            )

        else:

            print(
                f"<= {target_threshold:.2f}°"
            )

        # ====================================================
        # CREATE EXERCISE ANALYZER
        # ====================================================

        analyzer = ExerciseAnalyzer(
            joint_name=JOINT_NAME,
            start_angle=EXERCISE_START_ANGLE,
            target_angle=EXERCISE_TARGET_ANGLE,
            ema_alpha=EMA_ALPHA,
            tolerance=TOLERANCE,
            confirmation_frames=CONFIRMATION_FRAMES,
            direction=DIRECTION,
        )

        # ====================================================
        # CALIBRATE ANALYZER
        # ====================================================

        calibrated = analyzer.calibrate(
            neutral_angle
        )

        print(
            f"\nCalibrated        : "
            f"{calibrated}"
        )

        assert calibrated is True

        # ====================================================
        # RESET VIDEO
        # ====================================================

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            0
        )

        print("\n" + "=" * 80)
        print("3D KNEE EXERCISE STREAM")
        print("=" * 80)

        print("\nProcessing...")

        # ====================================================
        # PROCESSING VARIABLES
        # ====================================================

        processed = 0
        valid = 0

        max_rom = 0.0

        minimum_filtered_angle = None
        minimum_filtered_frame = None

        maximum_filtered_angle = None
        maximum_filtered_frame = None

        target_reached_frame = None
        returned_to_start_frame = None

        previous_target_reached = False
        previous_state = "START"

        sample_every = max(
            total_frames // 10,
            1
        )

        # ====================================================
        # REAL VIDEO PROCESSING
        # ====================================================

        while True:

            ok, frame = cap.read()

            if not ok:
                break

            processed += 1

            result = detector.detect(frame)

            world_landmarks = (
                extract_world_landmarks(result)
            )

            image_landmarks = (
                extract_image_landmarks(result)
            )

            if (
                world_landmarks is None
                or len(world_landmarks) < 33
            ):
                continue

            engine_result = (
                engine.process_landmarks(
                    world_landmarks,
                    image_landmarks,
                )
            )

            if not engine_result["valid"]:
                continue

            knee = (
                engine_result["joints"]
                .get(JOINT_NAME)
            )

            if knee is None:
                continue

            if not knee["valid"]:
                continue

            # =================================================
            # DIRECT 3D KNEE MEASUREMENT
            # =================================================

            angle_3d = float(
                knee["metric_angle"]
            )

            analysis = analyzer.update(
                angle_3d
            )

            if not analysis["valid"]:
                continue

            valid += 1

            filtered_angle = float(
                analysis["filtered_angle"]
            )

            rom = float(
                analysis["rom"]
            )

            repetitions = int(
                analysis["repetitions"]
            )

            state = analysis["state"]

            target_reached = bool(
                analysis["target_reached"]
            )

            # =================================================
            # ROM
            # =================================================

            max_rom = max(
                max_rom,
                rom
            )

            # =================================================
            # MINIMUM FILTERED ANGLE
            # =================================================

            if (
                minimum_filtered_angle is None
                or filtered_angle
                < minimum_filtered_angle
            ):

                minimum_filtered_angle = (
                    filtered_angle
                )

                minimum_filtered_frame = (
                    processed
                )

            # =================================================
            # MAXIMUM FILTERED ANGLE
            # =================================================

            if (
                maximum_filtered_angle is None
                or filtered_angle
                > maximum_filtered_angle
            ):

                maximum_filtered_angle = (
                    filtered_angle
                )

                maximum_filtered_frame = (
                    processed
                )

            # =================================================
            # TARGET REACHED
            # =================================================

            if (
                target_reached
                and not previous_target_reached
            ):

                target_reached_frame = (
                    processed
                )

                print(
                    "\n>>> TARGET ZONE REACHED"
                )

                print(
                    f"Frame       : "
                    f"{processed}"
                )

                print(
                    f"3D angle    : "
                    f"{angle_3d:.2f}°"
                )

                print(
                    f"Filtered    : "
                    f"{filtered_angle:.2f}°"
                )

            # =================================================
            # RETURNED TO START
            # =================================================

            if (
                previous_state == "TARGET"
                and state == "START"
            ):

                returned_to_start_frame = (
                    processed
                )

                print(
                    "\n>>> RETURNED TO START"
                )

                print(
                    f"Frame       : "
                    f"{processed}"
                )

                print(
                    f"3D angle    : "
                    f"{angle_3d:.2f}°"
                )

                print(
                    f"Filtered    : "
                    f"{filtered_angle:.2f}°"
                )

                print(
                    f"Repetitions : "
                    f"{repetitions}"
                )

            previous_target_reached = (
                target_reached
            )

            previous_state = state

            # ============================================================
            # TEMPORARY RETURN-PHASE DIAGNOSTIC
            # ============================================================
            
            if 300 <= processed <= 449:
            
                detector_status = (
                    analyzer.repetition_detector.get_status()
                )
            
                if DIRECTION == "increasing":
                    start_zone = (
                        filtered_angle
                        <= EXERCISE_START_ANGLE + TOLERANCE
                    )
                else:
                    start_zone = (
                        filtered_angle
                        >= EXERCISE_START_ANGLE - TOLERANCE
                    )
            
                print(
                    f"[RETURN-DIAG] "
                    f"frame={processed:3d} "
                    f"raw={angle_3d:7.2f} "
                    f"filtered={filtered_angle:7.2f} "
                    f"phase={getattr(analyzer.repetition_detector, 'phase', 'N/A'):<22} "
                    f"state={state:<8} "
                    f"start_zone={str(start_zone):<5} "
                    f"start_ctr={detector_status.get('start_counter', 'N/A')} "
                    f"target_reached={target_reached} "
                    f"reps={repetitions}"
                )

            # =================================================
            # PERIODIC OUTPUT
            # =================================================

            if (
                processed == 1
                or processed % sample_every == 0
            ):

                print(
                    f"Frame {processed:4d}"
                    f" | 3D: "
                    f"{angle_3d:7.2f}°"
                    f" | Filtered: "
                    f"{filtered_angle:7.2f}°"
                    f" | ROM: "
                    f"{rom:7.2f}°"
                    f" | Reps: "
                    f"{repetitions}"
                    f" | State: "
                    f"{state}"
                )

        # ====================================================
        # FINAL STATUS
        # ====================================================

        final = analyzer.get_status()

        print("\n" + "=" * 80)
        print("3D KNEE EXERCISE SUMMARY")
        print("=" * 80)

        print(
            f"\nTotal video frames : "
            f"{total_frames}"
        )

        print(
            f"Processed frames   : "
            f"{processed}"
        )

        print(
            f"Valid frames       : "
            f"{valid}"
        )

        if processed > 0:

            valid_rate = (
                valid / processed
            ) * 100.0

        else:

            valid_rate = 0.0

        print(
            f"Valid rate         : "
            f"{valid_rate:.2f}%"
        )

        # ====================================================
        # ANGLE RANGE
        # ====================================================

        print("\n" + "-" * 80)
        print("3D ANGLE RANGE")
        print("-" * 80)

        if minimum_filtered_angle is not None:

            print(
                f"\nMinimum filtered angle : "
                f"{minimum_filtered_angle:.2f}°"
            )

            print(
                f"Minimum frame         : "
                f"{minimum_filtered_frame}"
            )

        if maximum_filtered_angle is not None:

            print(
                f"\nMaximum filtered angle : "
                f"{maximum_filtered_angle:.2f}°"
            )

            print(
                f"Maximum frame         : "
                f"{maximum_filtered_frame}"
            )

        # ====================================================
        # EXERCISE CONFIGURATION
        # ====================================================

        print("\n" + "-" * 80)
        print("EXERCISE CONFIGURATION")
        print("-" * 80)

        print(
            f"\nNeutral angle     : "
            f"{neutral_angle:.2f}°"
        )

        print(
            f"Start angle       : "
            f"{EXERCISE_START_ANGLE:.2f}°"
        )

        print(
            f"Start threshold   : "
            f"{start_threshold:.2f}°"
        )

        print(
            f"Target angle      : "
            f"{EXERCISE_TARGET_ANGLE:.2f}°"
        )

        print(
            f"Target threshold  : "
            f"{target_threshold:.2f}°"
        )

        print(
            f"Direction         : "
            f"{DIRECTION}"
        )

        print(
            f"EMA alpha         : "
            f"{EMA_ALPHA}"
        )

        # ====================================================
        # ZONE ANALYSIS
        # ====================================================

        print("\n" + "-" * 80)
        print("ZONE ANALYSIS")
        print("-" * 80)

        print(
            "\nInitial START zone : "
            "Frame 1"
        )

        if target_reached_frame is not None:

            print(
                f"Target reached     : "
                f"YES - Frame "
                f"{target_reached_frame}"
            )

        else:

            print(
                "Target reached     : NO"
            )

        if returned_to_start_frame is not None:

            print(
                f"Returned to START  : "
                f"YES - Frame "
                f"{returned_to_start_frame}"
            )

        else:

            print(
                "Returned to START  : NO"
            )

        # ====================================================
        # FINAL RESULT
        # ====================================================

        print("\n" + "-" * 80)
        print("EXERCISE RESULT")
        print("-" * 80)

        print(
            f"\nMaximum ROM : "
            f"{max_rom:.2f}°"
        )

        print(
            f"Repetitions : "
            f"{final['repetitions']}"
        )

        print(
            f"Final state : "
            f"{final['state']}"
        )

        print(
            f"Target flag : "
            f"{final['target_reached']}"
        )

        # ====================================================
        # INTERPRETATION
        # ====================================================

        print("\n" + "-" * 80)
        print("DIAGNOSTIC INTERPRETATION")
        print("-" * 80)

        if target_reached_frame is None:

            print(
                "\nRESULT: Target was not reached."
            )

            print(
                "The measured 3D angle did not "
                "reach the target threshold."
            )

        elif returned_to_start_frame is None:

            print(
                "\nRESULT: Target was reached, "
                "but the movement did not return "
                "to the START zone."
            )

            print(
                "Therefore no complete repetition "
                "can be confirmed."
            )

        else:

            print(
                "\nRESULT: Complete exercise cycle "
                "detected."
            )

            print(
                f"Confirmed repetitions: "
                f"{final['repetitions']}"
            )

        # ====================================================
        # COMPLETE
        # ====================================================

        print("\n" + "=" * 80)
        print(
            "3D KNEE EXERCISE "
            "VALIDATION COMPLETED"
        )
        print("=" * 80)

    finally:

        cap.release()
        detector.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()