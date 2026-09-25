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
    print("MMX REAL VIDEO MEASUREMENT PIPELINE TEST")
    print("=" * 80)

    print("\nVideo:")
    print(VIDEO_PATH)

    print("\nModel:")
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
    # PROCESS VIDEO
    # ========================================================

    print("\n" + "=" * 80)
    print("PROCESSING REAL VIDEO")
    print("=" * 80)

    processed_frames = 0
    valid_frames = 0

    method_counts = {
        "2d": 0,
        "3d": 0
    }

    view_counts = {
        "front": 0,
        "side": 0,
        "intermediate": 0
    }

    selected_angles = []

    sample_every = max(
        total_frames // 10,
        1
    )

    try:

        while True:

            ok, frame = cap.read()

            if not ok:
                break

            processed_frames += 1

            # ------------------------------------------------
            # MEDIA PIPE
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
            # MMX ENGINE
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

            view_result = engine_result.get(
                "view"
            )

            if not view_result:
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
                engine_result
                ["joints"]
                .get("left_knee")
            )

            if knee is None:
                continue

            # ------------------------------------------------
            # MEASUREMENT PIPELINE
            # ------------------------------------------------

            pipeline_result = (
                pipeline.process_joint(
                    joint_name="left_knee",
                    joint_result=knee,
                    view=view,
                    view_confidence=view_confidence
                )
            )

            if not pipeline_result["valid"]:
                continue

            valid_frames += 1

            method = (
                pipeline_result["method"]
            )

            angle = (
                pipeline_result["angle"]
            )

            if method in method_counts:
                method_counts[method] += 1

            selected_angles.append(
                angle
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
                    f" | Raw: "
                    f"{pipeline_result['raw_angle']:7.2f}°"
                    f" | Filtered: "
                    f"{angle:7.2f}°"
                )

    finally:

        cap.release()
        detector.close()

    # ========================================================
    # SUMMARY
    # ========================================================

    print("\n" + "=" * 80)
    print("REAL VIDEO PIPELINE SUMMARY")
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
        f"Valid measurements : "
        f"{valid_frames}"
    )

    if processed_frames > 0:

        detection_rate = (
            valid_frames
            / processed_frames
            * 100.0
        )

        print(
            f"Valid measurement rate : "
            f"{detection_rate:.2f}%"
        )

    print("\nVIEW DISTRIBUTION")

    for name, count in view_counts.items():

        print(
            f"{name:15s}: {count}"
        )

    print("\nSELECTED MEASUREMENT METHOD")

    for name, count in method_counts.items():

        print(
            f"{name:15s}: {count}"
        )

    # ========================================================
    # ANGLE SUMMARY
    # ========================================================

    if selected_angles:

        minimum = min(
            selected_angles
        )

        maximum = max(
            selected_angles
        )

        mean = sum(
            selected_angles
        ) / len(
            selected_angles
        )

        print("\nFINAL SELECTED ANGLE")

        print(
            f"Minimum : {minimum:.2f}°"
        )

        print(
            f"Maximum : {maximum:.2f}°"
        )

        print(
            f"Mean    : {mean:.2f}°"
        )

    # ========================================================
    # VALIDATION
    # ========================================================

    assert processed_frames > 0

    assert valid_frames > 0

    assert len(selected_angles) > 0

    assert (
        method_counts["2d"]
        + method_counts["3d"]
        == valid_frames
    )

    assert (
        sum(view_counts.values())
        > 0
    )

    print("\n" + "=" * 80)
    print(
        "REAL VIDEO MEASUREMENT PIPELINE TEST PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()