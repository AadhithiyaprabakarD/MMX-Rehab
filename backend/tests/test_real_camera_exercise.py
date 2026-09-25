"""
MMX Generic Real-Camera Exercise Test

Supports the registered sided exercises plus multi-joint squat.

Pipeline:
    Webcam
      -> MediaPipe Pose
      -> MMXProcessor
      -> ExerciseSession
      -> ExerciseAnalyzer / MultiJointAnalyzer
      -> Repetition detection

This test intentionally does NOT modify:
    - MMXEngine
    - MMXProcessor
    - angle mathematics
    - measurement quality
    - EMA
    - ROM
    - repetition detector
"""

from pathlib import Path
import sys
import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks,
    extract_world_landmarks,
)
from backend.mmx_kinematics.processor import MMXProcessor
from backend.mmx_kinematics.exercise_analyzer import ExerciseAnalyzer
from backend.mmx_kinematics.exercise_session import ExerciseSession
from backend.mmx_kinematics.exercise_definitions import get_exercise_definition
from backend.mmx_kinematics.multi_joint_analyzer import MultiJointAnalyzer
from backend.mmx_kinematics.multi_joint_exercise import get_multi_joint_exercise


ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "models" / "pose_landmarker" / "pose_landmarker_full.task"

EXERCISE_MENU = (
    "left_knee_flexion",
    "right_knee_flexion",
    "left_elbow_flexion",
    "right_elbow_flexion",
    "left_shoulder_raise",
    "right_shoulder_raise",
    "left_hip_flexion",
    "right_hip_flexion",
    "left_ankle_movement",
    "right_ankle_movement",
    "left_squat",
    "right_squat",
)

MULTI_JOINT_EXERCISES = {
    "left_squat",
    "right_squat",
}

EMA_ALPHA = 0.2
MIN_VISIBILITY = 0.60


def build_session(exercise_id):
    """Build an ExerciseSession from the existing registries."""
    if exercise_id in MULTI_JOINT_EXERCISES:
        definition = get_multi_joint_exercise(exercise_id)
        analyzer = MultiJointAnalyzer(
            definition,
            ema_alpha=EMA_ALPHA,
        )
        return ExerciseSession(analyzer), "multi", definition

    definition = get_exercise_definition(exercise_id)
    analyzer = ExerciseAnalyzer.from_definition(
        definition,
        ema_alpha=EMA_ALPHA,
    )
    return ExerciseSession(analyzer), "single", definition


def primary_analyzer(session):
    """Return the underlying single-joint analyzer used for the primary metric."""
    analyzer = session.analyzer
    if isinstance(analyzer, MultiJointAnalyzer):
        return analyzer.primary_analyzer
    return analyzer


def start_calibration(session):
    """
    Start session-specific exercise START calibration.

    For multi-joint exercises, calibration is performed on the
    primary analyzer because repetition detection is driven by
    the configured primary joint.
    """
    analyzer = primary_analyzer(session)
    analyzer.begin_start_calibration()
    return analyzer


def calibration_status(session):
    return primary_analyzer(session).get_session_status()


def normalize_hud(result, kind):
    """Normalize single- and multi-joint result shapes."""
    if kind == "multi":
        primary = result.get("primary_result") or {}
        return {
            "angle": primary.get("filtered_angle"),
            "rom": primary.get("rom"),
            "repetitions": primary.get("repetitions", 0),
            "state": primary.get("state", "START"),
            "target_reached": primary.get("target_reached", False),
            "valid": primary.get("valid", False),
            "mmx_valid": result.get("mmx_valid", False),
            "valid_measurement_count": result.get(
                "valid_measurement_count", 0
            ),
            "total_measurements": result.get(
                "total_measurements", 0
            ),
        }

    return {
        "angle": result.get("filtered_angle"),
        "rom": result.get("rom"),
        "repetitions": result.get("repetitions", 0),
        "state": result.get("state", "START"),
        "target_reached": result.get("target_reached", False),
        "valid": result.get("valid", False),
        "mmx_valid": result.get("mmx_valid", False),
        "valid_measurement_count": None,
        "total_measurements": None,
    }


def show_menu():
    print("\n" + "=" * 72)
    print("MMX CAMERA EXERCISE SELECTOR")
    print("=" * 72)

    for index, exercise_id in enumerate(EXERCISE_MENU, start=1):
        print(f"{index:2d}. {exercise_id}")

    print("=" * 72)


def choose_exercise():
    # Optional non-interactive usage:
    # python -m backend.tests.test_real_camera_exercise 3
    if len(sys.argv) > 1:
        value = sys.argv[1].strip()

        if value.isdigit():
            index = int(value) - 1
            if 0 <= index < len(EXERCISE_MENU):
                return EXERCISE_MENU[index]

        if value in EXERCISE_MENU:
            return value

        raise ValueError(
            f"Invalid exercise argument: {value!r}"
        )

    show_menu()

    while True:
        choice = input("Select exercise (1-12): ").strip()

        if choice.isdigit():
            index = int(choice) - 1
            if 0 <= index < len(EXERCISE_MENU):
                return EXERCISE_MENU[index]

        print("Invalid selection. Enter a number from 1 to 12.")


def draw_hud(frame, exercise_name, hud, calibration_state):
    y = 35

    lines = [
        f"Exercise: {exercise_name}",
        f"Angle: {hud['angle']:.1f} deg"
        if hud["angle"] is not None
        else "Angle: --",
        f"ROM: {hud['rom']:.1f} deg"
        if hud["rom"] is not None
        else "ROM: --",
        f"Reps: {hud['repetitions']}",
        f"State: {hud['state']}",
        f"Calibration: {calibration_state}",
    ]

    if hud["valid_measurement_count"] is not None:
        lines.append(
            "Measurements: "
            f"{hud['valid_measurement_count']}/"
            f"{hud['total_measurements']}"
        )

    for line in lines:
        cv2.putText(
            frame,
            line,
            (25, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )
        y += 32


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"MediaPipe model not found:\n{MODEL_PATH}"
        )

    exercise_id = choose_exercise()
    session, kind, definition = build_session(exercise_id)

    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        raise RuntimeError("Could not open webcam.")

    cv2.namedWindow("MMX GENERIC CAMERA", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("MMX GENERIC CAMERA", 1280, 720)

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    detector = MediaPipePoseDetector(model_path=MODEL_PATH)
    processor = MMXProcessor(
        measurement_mode="auto",
        min_visibility=MIN_VISIBILITY,
        alpha=0.1,
    )

    calibrated = False
    calibration_started = False

    print("\nSelected exercise:", exercise_id)
    print("Type:", kind)
    print("Definition:", definition)
    print("\nCONTROLS")
    print("C = start exercise START calibration")
    print("R = reset exercise session")
    print("Q = quit")
    print("\nHold the exercise START position during calibration.")

    try:
        while True:
            success, frame = camera.read()
            if not success:
                print("Failed to read camera frame.")
                break

            result = detector.detect_frame(frame)
            image_landmarks = extract_image_landmarks(result)
            world_landmarks = extract_world_landmarks(result)

            if image_landmarks is None or world_landmarks is None:
                cv2.putText(
                    frame,
                    "NO POSE DETECTED",
                    (25, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA,
                )
                cv2.imshow("MMX GENERIC CAMERA", frame)

                # Give the OpenCV window time to process keyboard events.
                key = cv2.waitKeyEx(10)

                # Normalize common Windows/OpenCV key codes.
                if key != -1:
                    print(f"KEY PRESSED: {key}")

                # Quit
                if key in (ord("q"), ord("Q"), 27):  # Q / q / ESC
                    print("Exiting camera...")
                    break
                
                # Start calibration
                elif key in (ord("c"), ord("C")):
                    session.reset()
                    start_calibration(session)

                    calibration_started = True
                    calibrated = False

                    print()
                    print("=" * 60)
                    print("START CALIBRATION STARTED")
                    print("Hold the exercise START position.")
                    print("=" * 60)

                # Reset
                elif key in (ord("r"), ord("R")):
                    session.reset()
                    calibration_started = False
                    calibrated = False

                    print()
                    print("Exercise session reset.")

            processed = processor.process(
                world_landmarks,
                image_landmarks,
            )

            # Always pass the processor result through the existing session.
            session_result = session.update(processed)
            hud = normalize_hud(session_result, kind)

            if calibration_started:
                state = calibration_status(session)
                status = primary_analyzer(session).get_calibration_status()
                
                print(
                    f"\rCalibration: "
                    f"status={status['session_status']} "
                    f"progress={status['calibration']}",
                    end="",
                    flush=True,
                )
                if state == "READY":
                    calibrated = True
                    calibration_started = False
                    print("\nEXERCISE START CALIBRATION COMPLETED")
                    print(
                        "Runtime start angle:",
                        primary_analyzer(session).repetition_detector.start_angle,
                    )

            current_calibration = (
                calibration_status(session)
                if calibration_started
                else ("READY" if calibrated else "NOT_STARTED")
            )

            draw_hud(
                frame,
                definition.name,
                hud,
                current_calibration,
            )

            cv2.imshow("MMX GENERIC CAMERA", frame)

            key = cv2.waitKey(1)
            
            # Normalize OpenCV/Windows keyboard input
            if key != -1:
                key = key & 0xFF
            
            # Q / q / ESC → quit
            if key in (ord("q"), ord("Q"), 27):
                print("\nExiting camera...")
                break
            
            # C / c → calibration
            elif key in (ord("c"), ord("C")):
                session.reset()
                start_calibration(session)
            
                calibration_started = True
                calibrated = False
            
                print("\nSTART CALIBRATION STARTED")
                print("Hold the exercise START position.")
            
            # R / r → reset
            elif key in (ord("r"), ord("R")):
                session.reset()
            
                calibration_started = False
                calibrated = False
            
                print("\nExercise session reset.")

    finally:
        camera.release()
        detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
