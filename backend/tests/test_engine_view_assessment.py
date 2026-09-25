from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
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
    print("MMX ENGINE + VIEW ASSESSMENT TEST")
    print("=" * 80)

    print(f"\nImage:")
    print(IMAGE_PATH)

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

    assert IMAGE_PATH.exists(), (
        f"Image not found:\n{IMAGE_PATH}"
    )

    print("Model file : FOUND")
    print("Image file : FOUND")

    # ========================================================
    # CREATE DETECTOR
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # ========================================================
    # DETECT POSE
    # ========================================================

    try:

        result = detector.detect(
            str(IMAGE_PATH)
        )

        landmarks = extract_world_landmarks(
            result
        )

        assert landmarks is not None
        assert len(landmarks) >= 33

        print("\n" + "=" * 80)
        print("POSE DETECTION")
        print("=" * 80)

        print(
            f"\nWorld landmarks: "
            f"{len(landmarks)}"
        )

        # ====================================================
        # ENGINE
        # ====================================================

        engine = MMXEngine()

        engine_result = (
            engine.process_landmarks(
                landmarks
            )
        )

        # ====================================================
        # VIEW RESULT
        # ====================================================

        print("\n" + "=" * 80)
        print("VIEW ASSESSMENT")
        print("=" * 80)

        view = engine_result.get(
            "view"
        )

        print(
            f"\nValid       : "
            f"{view['valid']}"
        )

        print(
            f"View        : "
            f"{view['view']}"
        )

        print(
            f"Frontality  : "
            f"{view['frontality']:.4f}"
        )

        print(
            f"Confidence  : "
            f"{view['confidence']:.4f}"
        )

        print(
            f"Shoulders   : "
            f"{view['shoulder_ratio']:.4f}"
        )

        print(
            f"Hips        : "
            f"{view['hip_ratio']:.4f}"
        )

        # ====================================================
        # ENGINE VALIDATION
        # ====================================================

        print("\n" + "=" * 80)
        print("ENGINE VALIDATION")
        print("=" * 80)

        assert engine_result["valid"] is True

        assert view["valid"] is True

        assert view["view"] in {
            "front",
            "side",
            "intermediate"
        }

        assert 0.0 <= view["frontality"] <= 1.0

        assert 0.0 <= view["confidence"] <= 1.0

        assert "left_knee" in (
            engine_result["joints"]
        )

        left_knee = (
            engine_result["joints"]
            ["left_knee"]
        )

        print(
            f"\nLeft knee valid : "
            f"{left_knee['valid']}"
        )

        print(
            f"3D knee metric : "
            f"{left_knee['metric_angle']:.2f}°"
            if left_knee["valid"]
            else "3D knee metric : INVALID"
        )

        print(
            f"2D knee metric : "
            f"{left_knee['metric_angle_2d']:.2f}°"
            if left_knee["valid_2d"]
            else "2D knee metric : INVALID"
        )

        # ====================================================
        # COMPLETE
        # ====================================================

        print("\n" + "=" * 80)
        print("ENGINE + VIEW ASSESSMENT TEST PASSED")
        print("=" * 80)

    finally:

        detector.close()


if __name__ == "__main__":
    main()