from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks,
    extract_world_landmarks
)

from backend.mmx_kinematics.processor import (
    MMXProcessor
)

from backend.mmx_kinematics.visualization import (
    draw_camera_measurements,
    draw_measurement_dashboard
)


ROOT = Path(
    __file__
).resolve().parents[2]


MODEL_PATH = (
    ROOT
    / "models"
    / "pose_landmarker"
    / "pose_landmarker_full.task"
)


IMAGE_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "straight.png.png"
)


OUTPUT_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "mmx_camera_overlay.png"
)


DASHBOARD_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "mmx_dashboard.png"
)


def main():

    print("=" * 80)
    print("MMX CAMERA OVERLAY + SEPARATE DASHBOARD TEST")
    print("=" * 80)

    print(
        f"\nInput image:\n{IMAGE_PATH}"
    )

    print(
        f"\nCamera overlay output:\n{OUTPUT_PATH}"
    )

    print(
        f"\nDashboard output:\n{DASHBOARD_PATH}"
    )

    # ========================================================
    # LOAD IMAGE
    # ========================================================

    image = cv2.imread(
        str(IMAGE_PATH)
    )

    if image is None:

        raise FileNotFoundError(
            f"Could not load image:\n{IMAGE_PATH}"
        )

    # ========================================================
    # DETECTOR
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ----------------------------------------------------
        # DETECT POSE
        # ----------------------------------------------------

        result = detector.detect(
            IMAGE_PATH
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

        if (
            image_landmarks is None
            or world_landmarks is None
        ):

            raise RuntimeError(
                "Pose landmarks were not detected."
            )

        print(
            "\nPose detected successfully."
        )

        print(
            f"Image landmarks : "
            f"{len(image_landmarks)}"
        )

        print(
            f"World landmarks : "
            f"{len(world_landmarks)}"
        )

        # ----------------------------------------------------
        # MMX PROCESSOR
        # ----------------------------------------------------

        processor = MMXProcessor(
            measurement_mode="auto",
            min_visibility=0.60,
            alpha=0.1
        )

        processed = processor.process(
            world_landmarks,
            image_landmarks
        )

        if not processed["valid"]:

            raise RuntimeError(
                "MMX processor returned invalid frame."
            )

        measurements = (
            processed["joints"]
        )

        # ====================================================
        # PRINT MEASUREMENTS
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "FINAL MMX MEASUREMENTS"
        )

        print(
            "=" * 80
        )

        for joint_name, measurement in (
            measurements.items()
        ):

            print(
                f"\n{joint_name.upper()}"
            )

            print(
                "-" * 60
            )

            print(
                f"Angle      : "
                f"{measurement.get('angle'):.2f}°"
            )

            print(
                f"Raw angle  : "
                f"{measurement.get('raw_angle'):.2f}°"
            )

            print(
                f"Method     : "
                f"{measurement.get('method')}"
            )

            print(
                f"Confidence : "
                f"{measurement.get('confidence'):.3f}"
            )

            print(
                f"Valid      : "
                f"{measurement.get('valid')}"
            )

            print(
                f"Filtered   : "
                f"{measurement.get('filtered')}"
            )

        # ====================================================
        # CAMERA OVERLAY
        # ====================================================

        camera_overlay = (
            draw_camera_measurements(
                image,
                image_landmarks,
                measurements
            )
        )

        # ====================================================
        # SEPARATE DASHBOARD
        # ====================================================

        dashboard = (
            draw_measurement_dashboard(
                measurements
            )
        )

        # ====================================================
        # SAVE CAMERA OVERLAY
        # ====================================================

        success = cv2.imwrite(
            str(OUTPUT_PATH),
            camera_overlay
        )

        if not success:

            raise RuntimeError(
                "Failed to save camera overlay."
            )

        # ====================================================
        # SAVE DASHBOARD
        # ====================================================

        success = cv2.imwrite(
            str(DASHBOARD_PATH),
            dashboard
        )

        if not success:

            raise RuntimeError(
                "Failed to save dashboard."
            )

        # ====================================================
        # VALIDATION
        # ====================================================

        valid_count = sum(
            1
            for measurement
            in measurements.values()
            if measurement.get(
                "valid",
                False
            )
        )

        assert len(
            measurements
        ) == 10

        assert valid_count == 10

        # ====================================================
        # SUMMARY
        # ====================================================

        print(
            "\n" + "=" * 80
        )

        print(
            "VISUALIZATION SUMMARY"
        )

        print(
            "=" * 80
        )

        print(
            f"\nConfigured joints : "
            f"{len(measurements)}"
        )

        print(
            f"Valid joints      : "
            f"{valid_count}/10"
        )

        print(
            "\nCamera overlay:"
        )

        print(
            OUTPUT_PATH
        )

        print(
            "\nSeparate dashboard:"
        )

        print(
            DASHBOARD_PATH
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "MMX CAMERA + DASHBOARD TEST PASSED"
        )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()


