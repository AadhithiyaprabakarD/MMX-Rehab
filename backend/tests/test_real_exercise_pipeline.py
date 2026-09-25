from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks,
)

from backend.mmx_kinematics.engine import MMXEngine
from backend.mmx_kinematics.measurement_pipeline import (
    MeasurementPipeline,
)
from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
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
    print("MMX REAL EXERCISE PIPELINE TEST")
    print("=" * 80)

    print(f"\nVideo:")
    print(VIDEO_PATH)

    print(f"\nModel:")
    print(MODEL_PATH)

    # ========================================================
    # FILE VALIDATION
    # ========================================================

    print("\n" + "=" * 80)
    print("FILE VALIDATION")
    print("=" * 80)

    assert MODEL_PATH.exists(), (
        f"Model not found:\n{MODEL_PATH}"
    )

    assert VIDEO_PATH.exists(), (
        f"Video not found:\n{VIDEO_PATH}"
    )

    print("Model file : FOUND")
    print("Video file : FOUND")

    # ========================================================
    # CREATE COMPONENTS
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    engine = MMXEngine()

    pipeline = MeasurementPipeline(
        measurement_mode="auto",
        alpha=0.1
    )

    # Knee flexion uses:
    #
    # neutral/start = approximately 0°
    # target        = approximately 80°
    #
    # The detector direction is increasing because
    # knee flexion angle increases during flexion.

    analyzer = ExerciseAnalyzer(
        joint_name="left_knee",
        start_angle=0.0,
        target_angle=80.0,
        ema_alpha=0.1,
        tolerance=5.0,
        confirmation_frames=2
    )

    cap = cv2.VideoCapture(
        str(VIDEO_PATH)
    )

    assert cap.isOpened(), (
        f"Could not open video:\n{VIDEO_PATH}"
    )

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    # ========================================================
    # NEUTRAL CALIBRATION
    # ========================================================
    #
    # We use the first valid knee measurement
    # as the neutral calibration value.
    #
    # This keeps the test independent of a
    # hard-coded camera angle.

    print("\n" + "=" * 80)
    print("NEUTRAL CALIBRATION")
    print("=" * 80)

    calibrated = False

    try:

        while True:

            ok, frame = cap.read()

            if not ok:
                break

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
                or len(world_landmarks) < 33
            ):
                continue

            engine_result = (
                engine.process_landmarks(
                    world_landmarks,
                    image_landmarks
                )
            )

            if not engine_result["valid"]:
                continue

            knee = (
                engine_result["joints"]
                .get("left_knee")
            )

            if knee is None:
                continue

            # Prefer the selected measurement
            # from the actual pipeline.

            view_result = (
                engine_result.get("view")
            )

            if view_result is None:
                continue

            selected = (
                pipeline.process_joint(
                    joint_name="left_knee",
                    joint_result=knee,
                    view=view_result.get("view"),
                    view_confidence=view_result.get(
                        "confidence",
                        0.0
                    )
                )
            )

            if not selected["valid"]:
                continue

            neutral_angle = (
                selected["angle"]
            )

            calibrated = analyzer.calibrate(
                neutral_angle
            )

            print(
                f"Neutral angle : "
                f"{neutral_angle:.2f}°"
            )

            print(
                f"Calibrated    : "
                f"{calibrated}"
            )

            break

        assert calibrated is True

        # Reset the pipeline so calibration
        # does not affect its EMA state.

        pipeline.reset()

        # Reset video to the beginning for
        # the actual exercise stream.

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            0
        )

        # ====================================================
        # EXERCISE STREAM
        # ====================================================

        print("\n" + "=" * 80)
        print("REAL EXERCISE STREAM")
        print("=" * 80)

        processed_frames = 0
        valid_frames = 0

        max_rom = 0.0
        max_repetitions = 0

        view_counts = {
            "front": 0,
            "side": 0,
            "intermediate": 0
        }

        method_counts = {
            "2d": 0,
            "3d": 0
        }

        sample_every = max(
            total_frames // 10,
            1
        )

        while True:

            ok, frame = cap.read()

            if not ok:
                break

            processed_frames += 1

            # ------------------------------------------------
            # MEDIAPIPE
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
                or len(world_landmarks) < 33
            ):
                continue

            # ------------------------------------------------
            # ENGINE
            # ------------------------------------------------

            engine_result = (
                engine.process_landmarks(
                    world_landmarks,
                    image_landmarks
                )
            )

            if not engine_result["valid"]:
                continue

            # ------------------------------------------------
            # VIEW
            # ------------------------------------------------

            view_result = (
                engine_result.get("view")
            )

            if view_result is None:
                continue

            view = view_result.get(
                "view"
            )

            view_confidence = (
                view_result.get(
                    "confidence",
                    0.0
                )
            )

            if view in view_counts:
                view_counts[view] += 1

            # ------------------------------------------------
            # LEFT KNEE
            # ------------------------------------------------

            knee = (
                engine_result["joints"]
                .get("left_knee")
            )

            if knee is None:
                continue

            # ------------------------------------------------
            # MEASUREMENT PIPELINE
            # ------------------------------------------------

            selected = (
                pipeline.process_joint(
                    joint_name="left_knee",
                    joint_result=knee,
                    view=view,
                    view_confidence=view_confidence
                )
            )

            if not selected["valid"]:
                continue

            valid_frames += 1

            method = selected["method"]

            if method in method_counts:
                method_counts[method] += 1

            # ------------------------------------------------
            # EXERCISE ANALYZER
            # ------------------------------------------------

            analysis = analyzer.update(
                selected["angle"]
            )

            if not analysis["valid"]:
                continue

            current_rom = float(
                analysis["rom"]
            )

            repetitions = int(
                analysis["repetitions"]
            )

            max_rom = max(
                max_rom,
                current_rom
            )

            max_repetitions = max(
                max_repetitions,
                repetitions
            )

            # ------------------------------------------------
            # SAMPLE OUTPUT
            # ------------------------------------------------

            if (
                processed_frames == 1
                or processed_frames % sample_every == 0
            ):

                print(
                    f"Frame {processed_frames:4d}"
                    f" | View: {view:12s}"
                    f" | Method: {method:2s}"
                    f" | Angle: "
                    f"{selected['angle']:7.2f}°"
                    f" | ROM: "
                    f"{current_rom:7.2f}°"
                    f" | Reps: "
                    f"{repetitions}"
                    f" | State: "
                    f"{analysis['state']}"
                )

        # ====================================================
        # FINAL RESULT
        # ====================================================

        final_status = analyzer.get_status()

        print("\n" + "=" * 80)
        print("FINAL EXERCISE RESULT")
        print("=" * 80)

        print(
            f"\nProcessed frames : "
            f"{processed_frames}"
        )

        print(
            f"Valid frames     : "
            f"{valid_frames}"
        )

        print(
            f"Maximum ROM      : "
            f"{max_rom:.2f}°"
        )

        print(
            f"Repetitions      : "
            f"{final_status['repetitions']}"
        )

        print(
            f"State            : "
            f"{final_status['state']}"
        )

        print("\nVIEW DISTRIBUTION")

        for name, count in view_counts.items():

            print(
                f"{name:15s}: {count}"
            )

        print("\nMEASUREMENT METHOD")

        for name, count in method_counts.items():

            print(
                f"{name:15s}: {count}"
            )

        # ====================================================
        # VALIDATION
        # ====================================================

        assert processed_frames > 0

        assert valid_frames > 0

        assert max_rom > 0.0

        assert max_repetitions >= 0

        print("\n" + "=" * 80)
        print(
            "REAL EXERCISE PIPELINE TEST PASSED"
        )
        print("=" * 80)

    finally:

        cap.release()
        detector.close()


if __name__ == "__main__":
    main()