"""
MMX LIVE 3D KNEE EXERCISE

Pipeline:

    Webcam
      ↓
    MediaPipe Pose
      ↓
    World Landmarks
      ↓
    MMX 3D Kinematics
      ↓
    3D Knee Angle
      ↓
    Measurement Quality
      ↓
    Exercise Start Calibration
      ↓
    EMA
      ↓
    ROM
      ↓
    Repetition Detection

Controls:

    Hold your exercise START position during calibration.

    R = restart calibration
    Q = quit

Session states:

    CALIBRATING
    READY
    PROCESSING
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


# ============================================================
# EXERCISE CONFIGURATION
# ============================================================

JOINT_NAME = "left_knee"

TARGET_ANGLE = 110.0

DIRECTION = "increasing"

TOLERANCE = 5.0

CONFIRMATION_FRAMES = 2

EMA_ALPHA = 0.5


# ============================================================
# CALIBRATION CONFIGURATION
# ============================================================

CALIBRATION_SAMPLES = 15

CALIBRATION_STABILITY = 3.0


# ============================================================
# DISPLAY
# ============================================================

WINDOW_NAME = "MMX LIVE 3D KNEE EXERCISE"


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX LIVE 3D KNEE EXERCISE")
    print("=" * 80)

    print("\nModel:")
    print(MODEL_PATH)

    # ========================================================
    # MODEL VALIDATION
    # ========================================================

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"MediaPipe model not found:\n{MODEL_PATH}"
        )

    # ========================================================
    # CAMERA
    # ========================================================

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        raise RuntimeError(
            "Could not open webcam."
        )

    camera.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        1280
    )

    camera.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        720
    )

    # ========================================================
    # MEDIAPIPE
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # ========================================================
    # ENGINE
    # ========================================================

    engine = MMXEngine(
        min_visibility=0.60
    )

    # ========================================================
    # EXERCISE ANALYZER
    # ========================================================

    analyzer = ExerciseAnalyzer(
        joint_name=JOINT_NAME,
        start_angle=15.0,
        target_angle=TARGET_ANGLE,
        ema_alpha=EMA_ALPHA,
        tolerance=TOLERANCE,
        confirmation_frames=CONFIRMATION_FRAMES,
        direction=DIRECTION,
    )

    # ========================================================
    # START CALIBRATION
    # ========================================================

    analyzer.begin_start_calibration(
        required_samples=CALIBRATION_SAMPLES,
        stability_tolerance=CALIBRATION_STABILITY,
    )

    print("\n" + "=" * 80)
    print("SESSION START CALIBRATION")
    print("=" * 80)

    print()
    print("Hold the knee in the position where")
    print("you will BEGIN the exercise.")
    print()
    print(
        f"Collecting {CALIBRATION_SAMPLES} "
        "stable measurements..."
    )

    print()
    print("CONTROLS")
    print("-" * 40)
    print("R = Restart calibration")
    print("Q = Quit")
    print("-" * 40)

    # ========================================================
    # SESSION VARIABLES
    # ========================================================

    frame_count = 0

    previous_repetitions = 0

    max_rom = 0.0

    try:

        while True:

            # =================================================
            # READ CAMERA
            # =================================================

            success, frame = camera.read()

            if not success:

                print(
                    "\nERROR: Could not read camera frame."
                )

                break

            frame_count += 1

            # =================================================
            # FLIP FOR MIRROR VIEW
            # =================================================

            frame = cv2.flip(
                frame,
                1
            )

            # =================================================
            # DETECT POSE
            # =================================================

            result = detector.detect(
                frame
            )

            # =================================================
            # EXTRACT LANDMARKS
            # =================================================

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

            # =================================================
            # NO POSE
            # =================================================

            if (
                world_landmarks is None
                or image_landmarks is None
            ):

                cv2.putText(
                    frame,
                    "NO POSE DETECTED",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA,
                )

                cv2.putText(
                    frame,
                    "Keep your full body visible",
                    (30, 85),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA,
                )

                cv2.imshow(
                    WINDOW_NAME,
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):

                    break

                if key == ord("r"):

                    analyzer.reset()

                    analyzer.begin_start_calibration(
                        required_samples=CALIBRATION_SAMPLES,
                        stability_tolerance=CALIBRATION_STABILITY,
                    )

                    previous_repetitions = 0
                    max_rom = 0.0

                continue

            # =================================================
            # 3D ENGINE
            # =================================================

            engine_result = (
                engine.process_landmarks(
                    world_landmarks,
                    image_landmarks,
                )
            )

            if not engine_result["valid"]:

                cv2.putText(
                    frame,
                    "MEASUREMENT INVALID",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 165, 255),
                    2,
                    cv2.LINE_AA,
                )

                cv2.imshow(
                    WINDOW_NAME,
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
            # LEFT KNEE
            # =================================================

            knee = (
                engine_result["joints"]
                .get(JOINT_NAME)
            )

            if knee is None:

                continue

            if not knee["valid"]:

                continue

            angle_3d = float(
                knee["metric_angle"]
            )

            # =================================================
            # EXERCISE ANALYZER
            # =================================================

            analysis = analyzer.update(
                angle_3d
            )

            # =================================================
            # SESSION STATUS
            # =================================================

            session_status = (
                analyzer.get_session_status()
            )

            session_phase = (
                session_status
            )

            # =================================================
            # CALIBRATION DISPLAY
            # =================================================

            if session_phase == "CALIBRATING":

                progress = (
                    analyzer.get_calibration_status()
                )

                calibration_progress = progress.get(
                    "calibration",
                    {}
                )

                collected = int(
                    calibration_progress.get(
                        "collected",
                        0
                    )
                )

                required = int(
                    calibration_progress.get(
                        "required",
                        CALIBRATION_SAMPLES
                    )
                )

                spread = calibration_progress.get(
                    "current_spread"
                )

                cv2.putText(
                    frame,
                    "CALIBRATING START POSITION",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (255, 255, 0),
                    2,
                    cv2.LINE_AA,
                )

                cv2.putText(
                    frame,
                    f"Samples: {collected}/{required}",
                    (30, 90),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                cv2.putText(
                    frame,
                    f"Current knee angle: "
                    f"{angle_3d:.1f} deg",
                    (30, 125),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                if spread is not None:

                    cv2.putText(
                        frame,
                        f"Window spread: "
                        f"{spread:.2f} deg",
                        (30, 160),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (255, 255, 255),
                        2,
                        cv2.LINE_AA,
                    )

                cv2.putText(
                    frame,
                    "HOLD YOUR START POSITION",
                    (30, 205),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

            # =================================================
            # READY DISPLAY
            # =================================================

            elif session_phase == "READY":

                cv2.putText(
                    frame,
                    "CALIBRATION COMPLETE",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA,
                )

                calibration_status = (
                    analyzer.get_calibration_status()
                )

                calibration_progress = (
                    calibration_status.get(
                        "calibration",
                        {}
                    )
                )

                calibrated_start = (
                    calibration_progress.get(
                        "start_angle"
                    )
                )

                if calibrated_start is not None:

                    cv2.putText(
                        frame,
                        f"Start angle: "
                        f"{float(calibrated_start):.2f} deg",
                        (30, 90),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (255, 255, 255),
                        2,
                        cv2.LINE_AA,
                    )

                cv2.putText(
                    frame,
                    "READY - PERFORM THE EXERCISE",
                    (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.75,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA,
                )

            # =================================================
            # PROCESSING DISPLAY
            # =================================================

            elif session_phase == "PROCESSING":

                if not analysis["valid"]:

                    continue

                filtered_angle = float(
                    analysis["filtered_angle"]
                )

                rom = float(
                    analysis["rom"]
                )

                repetitions = int(
                    analysis["repetitions"]
                )

                state = analysis[
                    "state"
                ]

                target_reached = bool(
                    analysis[
                        "target_reached"
                    ]
                )

                max_rom = max(
                    max_rom,
                    rom
                )

                # ---------------------------------------------
                # HEADER
                # ---------------------------------------------

                cv2.putText(
                    frame,
                    "MMX - KNEE FLEXION",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                # ---------------------------------------------
                # RAW ANGLE
                # ---------------------------------------------

                cv2.putText(
                    frame,
                    f"3D Angle: "
                    f"{angle_3d:.1f} deg",
                    (30, 95),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                # ---------------------------------------------
                # FILTERED ANGLE
                # ---------------------------------------------

                cv2.putText(
                    frame,
                    f"Filtered: "
                    f"{filtered_angle:.1f} deg",
                    (30, 130),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                # ---------------------------------------------
                # ROM
                # ---------------------------------------------

                cv2.putText(
                    frame,
                    f"ROM: "
                    f"{rom:.1f} deg",
                    (30, 165),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                # ---------------------------------------------
                # REPETITIONS
                # ---------------------------------------------

                cv2.putText(
                    frame,
                    f"Repetitions: "
                    f"{repetitions}",
                    (30, 205),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA,
                )

                # ---------------------------------------------
                # STATE
                # ---------------------------------------------

                cv2.putText(
                    frame,
                    f"State: {state}",
                    (30, 245),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                # ---------------------------------------------
                # TARGET
                # ---------------------------------------------

                if target_reached:

                    cv2.putText(
                        frame,
                        "TARGET REACHED",
                        (30, 285),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (0, 255, 0),
                        2,
                        cv2.LINE_AA,
                    )

                # ---------------------------------------------
                # REP COMPLETION EVENT
                # ---------------------------------------------

                if repetitions > previous_repetitions:

                    print()
                    print(
                        ">>> REPETITION COMPLETED"
                    )

                    print(
                        f"Repetitions : "
                        f"{repetitions}"
                    )

                    print(
                        f"ROM         : "
                        f"{rom:.2f} deg"
                    )

                previous_repetitions = repetitions

            # =================================================
            # CONTROLS
            # =================================================

            cv2.putText(
                frame,
                "R = recalibrate    Q = quit",
                (30, frame.shape[0] - 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (255, 255, 255),
                2,
                cv2.LINE_AA,
            )

            # =================================================
            # DISPLAY
            # =================================================

            cv2.imshow(
                WINDOW_NAME,
                frame
            )

            key = (
                cv2.waitKey(1)
                & 0xFF
            )

            # =================================================
            # QUIT
            # =================================================

            if key == ord("q"):

                break

            # =================================================
            # RECALIBRATE
            # =================================================

            if key == ord("r"):

                print()
                print(
                    ">>> RESTARTING CALIBRATION"
                )

                analyzer.reset()

                analyzer.begin_start_calibration(
                    required_samples=CALIBRATION_SAMPLES,
                    stability_tolerance=CALIBRATION_STABILITY,
                )

                previous_repetitions = 0
                max_rom = 0.0

    finally:

        # ========================================================
        # CLEANUP
        # ========================================================

        camera.release()

        detector.close()

        cv2.destroyAllWindows()

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    print()
    print("=" * 80)
    print("MMX LIVE 3D KNEE SESSION SUMMARY")
    print("=" * 80)

    final_status = (
        analyzer.get_session_status()
    )
    
    calibration_status = (
        analyzer.get_calibration_status()
    )
    
    calibration_progress = (
        calibration_status.get(
            "calibration",
            {}
        )
    )
    
    print()
    print(
        f"Session status      : "
        f"{final_status}"
    )
    
    print(
        f"Calibrated START    : "
        f"{calibration_progress.get('start_angle')}"
    )
    
    print(
        f"Maximum ROM         : "
        f"{max_rom:.2f} deg"
    )
    
    print(
        f"Repetitions         : "
        f"{previous_repetitions}"
    )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()

