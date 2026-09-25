from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks,
    extract_world_landmarks,
)

from backend.mmx_kinematics.processor import (
    MMXProcessor,
)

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


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX REAL CAMERA → EXERCISE ANALYZER TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # CAMERA
    # --------------------------------------------------------

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError(
            "Could not open webcam."
        )

    # --------------------------------------------------------
    # PROCESSOR
    # --------------------------------------------------------

    processor = MMXProcessor(
        measurement_mode="auto",
        min_visibility=0.60,
        alpha=0.1
    )

    # --------------------------------------------------------
    # EXERCISE ANALYZER
    # --------------------------------------------------------

    analyzer = ExerciseAnalyzer(
        joint_name="left_knee",
        start_angle=175.0,
        target_angle=95.0,
        direction = "decreasing" ,
        ema_alpha=0.2,
        tolerance=5.0,
        confirmation_frames=2
    )

    # --------------------------------------------------------
    # MEDIAPIPE
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    print("\nCamera started.")
    print()
    print("CONTROLS")
    print("-" * 40)
    print("C = Calibrate current knee position")
    print("R = Reset exercise analyzer")
    print("Q = Quit")
    print("-" * 40)

    calibrated = False

    try:

        while True:

            # =================================================
            # READ FRAME
            # =================================================

            success, frame = camera.read()

            if not success:
                print(
                    "Failed to read camera frame."
                )
                break

            # =================================================
            # DETECT POSE
            # =================================================

            result = detector.detect_frame(
                frame
            )

            image_landmarks = (
                extract_image_landmarks(
                    result
                )
            )

            world_landmarks = (
                extract_world_landmarks(
                    result
                )
            )

            # =================================================
            # NO POSE
            # =================================================

            if (
                image_landmarks is None
                or world_landmarks is None
            ):

                cv2.putText(
                    frame,
                    "NO POSE DETECTED",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )

                cv2.imshow(
                    "MMX REAL EXERCISE",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):
                    break

                continue

            # =================================================
            # PROCESS THROUGH MMX
            # =================================================

            processed = processor.process(
                world_landmarks,
                image_landmarks
            )

            if not processed["valid"]:

                cv2.putText(
                    frame,
                    "MEASUREMENT INVALID",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )

                cv2.imshow(
                    "MMX REAL EXERCISE",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):
                    break

                continue

            # =================================================
            # GET LEFT KNEE
            # =================================================

            joints = processed[
                "joints"
            ]

            left_knee = joints.get(
                "left_knee"
            )

            if left_knee is None:

                cv2.putText(
                    frame,
                    "LEFT KNEE NOT AVAILABLE",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )

                cv2.imshow(
                    "MMX REAL EXERCISE",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):
                    break

                continue

            # =================================================
            # GET REAL KNEE ANGLE
            # =================================================

            knee_angle = left_knee.get(
                "angle"
            )

            if knee_angle is None:

                cv2.putText(
                    frame,
                    "LEFT KNEE ANGLE INVALID",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )

                cv2.imshow(
                    "MMX REAL EXERCISE",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):
                    break

                continue

            # =================================================
            # CALIBRATION
            # =================================================

            if not calibrated:

                cv2.putText(
                    frame,
                    "Press C to calibrate",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2,
                    cv2.LINE_AA
                )

            else:

                # =============================================
                # EXERCISE ANALYSIS
                # =============================================

                analysis = analyzer.update(
                    knee_angle
                )

                cv2.putText(
                    frame,
                    f"Knee: {analysis['filtered_angle']:.1f} deg",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

                cv2.putText(
                    frame,
                    f"ROM: {analysis['rom']:.1f} deg",
                    (30, 85),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

                cv2.putText(
                    frame,
                    f"Reps: {analysis['repetitions']}",
                    (30, 120),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

                cv2.putText(
                    frame,
                    f"State: {analysis['state']}",
                    (30, 155),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

                cv2.putText(
                    frame,
                    "CALIBRATED",
                    (30, 190),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

            # =================================================
            # SHOW CAMERA
            # =================================================

            cv2.imshow(
                "MMX REAL EXERCISE",
                frame
            )

            # =================================================
            # KEYBOARD
            # =================================================

            key = (
                cv2.waitKey(1)
                & 0xFF
            )

            # -------------------------------------------------
            # QUIT
            # -------------------------------------------------

            if key == ord("q"):
                break

            # -------------------------------------------------
            # CALIBRATE
            # -------------------------------------------------

            if key == ord("c"):

                analyzer.reset()

                calibrated = analyzer.calibrate(
                    knee_angle
                )

                if calibrated:

                    print()
                    print(
                        "=" * 70
                    )
                    print(
                        "KNEE CALIBRATION COMPLETED"
                    )
                    print(
                        f"Neutral angle: "
                        f"{knee_angle:.2f}°"
                    )
                    print(
                        "=" * 70
                    )

            # -------------------------------------------------
            # RESET
            # -------------------------------------------------

            if key == ord("r"):

                analyzer.reset()

                calibrated = False

                print(
                    "\nExercise analyzer reset."
                )

    finally:

        camera.release()

        detector.close()

        cv2.destroyAllWindows()

        print()
        print("=" * 80)
        print("MMX REAL EXERCISE SESSION ENDED")
        print("=" * 80)


if __name__ == "__main__":
    main()