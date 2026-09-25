from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.engine import (
    MMXEngine
)


# ============================================================
# PATHS
# ============================================================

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
    / "test_pose_converted.jpg"
)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 75)
    print("MMX BIOMECHANICS ENGINE TEST")
    print("=" * 75)

    # --------------------------------------------------------
    # CREATE MEDIAPIPE DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # --------------------------------------------------------
    # CREATE MMX ENGINE
    # --------------------------------------------------------

    engine = MMXEngine(
        min_visibility=0.60
    )

    try:

        # ----------------------------------------------------
        # DETECT POSE
        # ----------------------------------------------------

        result = detector.detect(
            IMAGE_PATH
        )

        if not result.pose_landmarks:

            print(
                "\nNo pose detected."
            )

            return

        # ----------------------------------------------------
        # EXTRACT WORLD LANDMARKS
        # ----------------------------------------------------

        landmarks = (
            extract_world_landmarks(
                result
            )
        )

        if landmarks is None:

            print(
                "\nWorld landmarks unavailable."
            )

            return

        # ----------------------------------------------------
        # PROCESS THROUGH MMX ENGINE
        # ----------------------------------------------------

        output = engine.process_landmarks(
            landmarks
        )

        # ----------------------------------------------------
        # FRAME RESULT
        # ----------------------------------------------------

        print(
            f"\nFrame valid: "
            f"{output['valid']}"
        )

        # ----------------------------------------------------
        # DISPLAY JOINTS
        # ----------------------------------------------------

        print(
            "\n" + "=" * 75
        )

        print(
            "JOINT MEASUREMENTS"
        )

        print(
            "=" * 75
        )

        for name, joint in (
            output["joints"].items()
        ):

            print(
                f"\n{name.upper()}"
            )

            print(
                "-" * 40
            )

            print(
                f"Geometric angle : "
                f"{joint['geometric_angle']:.2f}°"
            )

            print(
                f"Flexion angle   : "
                f"{joint['flexion_angle']:.2f}°"
            )

            print(
                f"Confidence      : "
                f"{joint['confidence']:.3f}"
            )

            print(
                f"Valid           : "
                f"{joint['valid']}"
            )

        print(
            "\n" + "=" * 75
        )

        print(
            "MMX ENGINE TEST COMPLETED"
        )

        print(
            "=" * 75
        )

    finally:

        detector.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()