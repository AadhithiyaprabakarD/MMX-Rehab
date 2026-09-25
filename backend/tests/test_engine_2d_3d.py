from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
    extract_image_landmarks
)

from backend.mmx_kinematics.engine import MMXEngine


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
    print("MMX ENGINE 2D + 3D INTEGRATION TEST")
    print("=" * 80)

    print(f"\nImage:")
    print(IMAGE_PATH)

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

        print(
            "\nPose detected successfully."
        )

        print(
            f"World landmarks : "
            f"{len(world_landmarks)}"
        )

        print(
            f"Image landmarks : "
            f"{len(image_landmarks)}"
        )

        # ----------------------------------------------------
        # ENGINE
        # ----------------------------------------------------

        engine = MMXEngine(
            min_visibility=0.60
        )

        output = engine.process_landmarks(
            world_landmarks,
            image_landmarks
        )

        # ----------------------------------------------------
        # FRAME STATUS
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "ENGINE STATUS"
        )

        print(
            "=" * 80
        )

        print(
            f"\nFrame valid : "
            f"{output['valid']}"
        )

        print(
            f"Reason      : "
            f"{output['reason']}"
        )

        # ----------------------------------------------------
        # JOINT RESULTS
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "2D + 3D JOINT MEASUREMENTS"
        )

        print(
            "=" * 80
        )

        for name, joint in output[
            "joints"
        ].items():

            print(
                f"\n{name.upper()}"
            )

            print(
                "-" * 60
            )

            print(
                f"3D geometric angle : "
                f"{joint['geometric_angle']:.2f}°"
            )

            print(
                f"3D flexion angle   : "
                f"{joint['flexion_angle']:.2f}°"
            )

            print(
                f"2D geometric angle : "
                f"{joint['geometric_angle_2d']:.2f}°"
                if joint["geometric_angle_2d"]
                is not None
                else
                "2D geometric angle : None"
            )

            print(
                f"2D flexion angle   : "
                f"{joint['flexion_angle_2d']:.2f}°"
                if joint["flexion_angle_2d"]
                is not None
                else
                "2D flexion angle   : None"
            )

            print(
                f"Confidence         : "
                f"{joint['confidence']:.3f}"
            )

            print(
                f"3D valid           : "
                f"{joint['valid']}"
            )

            print(
                f"2D valid           : "
                f"{joint['valid_2d']}"
            )

        # ----------------------------------------------------
        # VALIDATION
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "INTEGRATION VALIDATION"
        )

        print(
            "=" * 80
        )

        success = True

        for name, joint in output[
            "joints"
        ].items():

            if not joint["valid"]:

                success = False

            if not joint["valid_2d"]:

                success = False

        if success:

            print(
                "\nALL 2D + 3D JOINT MEASUREMENTS "
                "ARE AVAILABLE"
            )

        else:

            print(
                "\nERROR: One or more joint "
                "measurements are invalid."
            )

        print(
            "=" * 80
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()

    