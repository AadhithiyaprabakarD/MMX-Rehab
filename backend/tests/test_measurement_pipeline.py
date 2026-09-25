from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks
)

from backend.mmx_kinematics.engine import MMXEngine

from backend.mmx_kinematics.measurement_pipeline import (
    MeasurementPipeline
)


ROOT = Path(__file__).resolve().parents[2]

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


def main():

    print("=" * 80)
    print("MMX MEASUREMENT PIPELINE TEST")
    print("=" * 80)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ----------------------------------------------------
        # DETECT LANDMARKS
        # ----------------------------------------------------

        result = detector.detect(
            IMAGE_PATH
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

        if world_landmarks is None:
            print(
                "\nERROR: World landmarks not detected."
            )
            return

        if image_landmarks is None:
            print(
                "\nERROR: Image landmarks not detected."
            )
            return

        # ----------------------------------------------------
        # MMX ENGINE
        # ----------------------------------------------------

        engine = MMXEngine(
            min_visibility=0.60
        )

        engine_result = (
            engine.process_landmarks(
                world_landmarks,
                image_landmarks
            )
        )

        if not engine_result["valid"]:
            print(
                "\nERROR: Engine returned invalid frame."
            )
            return

        # ----------------------------------------------------
        # MEASUREMENT PIPELINE
        # ----------------------------------------------------

        pipeline = MeasurementPipeline(
            measurement_mode="2d",
            alpha=0.1
        )

        print(
            "\n" + "=" * 80
        )

        print(
            "FILTER CONFIGURATION"
        )

        print(
            "=" * 80
        )

        print(
            "\nMeasurement mode : 2d"
        )

        print(
            "EMA alpha        : 0.1"
        )

        # ----------------------------------------------------
        # PROCESS JOINTS
        # ----------------------------------------------------

        joint_names = [
            "left_knee",
            "right_knee",
            "left_elbow",
            "right_elbow"
        ]

        for joint_name in joint_names:

            joint = engine_result[
                "joints"
            ][joint_name]

            output = pipeline.process_joint(
                joint_name,
                joint
            )

            print(
                "\n" + "-" * 60
            )

            print(
                joint_name.upper()
            )

            print(
                "-" * 60
            )

            print(
                f"Raw selected angle : "
                f"{output['raw_angle']:.2f}°"
            )

            print(
                f"Filtered angle     : "
                f"{output['angle']:.2f}°"
            )

            print(
                f"Method             : "
                f"{output['method']}"
            )

            print(
                f"Confidence         : "
                f"{output['confidence']:.3f}"
            )

            print(
                f"Valid              : "
                f"{output['valid']}"
            )

            print(
                f"Filtered           : "
                f"{output['filtered']}"
            )

            print(
                f"Alpha              : "
                f"{output['alpha']:.2f}"
            )

        # ----------------------------------------------------
        # MULTI-FRAME FILTER TEST
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "MULTI-FRAME EMA TEST"
        )

        print(
            "=" * 80
        )

        pipeline.reset()

        test_values = [
            0.5,
            1.0,
            0.2,
            0.8,
            0.4
        ]

        print(
            "\nInput       Filtered"
        )

        print(
            "-" * 30
        )

        dummy_joint = {
            "flexion_angle": 20.0,
            "confidence": 1.0,
            "valid": True,
            "flexion_angle_2d": None,
            "valid_2d": False
        }

        for value in test_values:

            dummy_joint[
                "flexion_angle_2d"
            ] = value

            dummy_joint[
                "valid_2d"
            ] = True

            output = pipeline.process_joint(
                "test_joint",
                dummy_joint,
                mode="2d"
            )

            print(
                f"{value:8.3f}°   "
                f"{output['angle']:8.3f}°"
            )

        # ----------------------------------------------------
        # COMPLETED
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "MEASUREMENT PIPELINE TEST COMPLETED"
        )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()