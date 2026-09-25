from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks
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
    print("MMX IMAGE LANDMARK EXTRACTION TEST")
    print("=" * 80)

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        result = detector.detect(
            IMAGE_PATH
        )

        landmarks = extract_image_landmarks(
            result
        )

        if landmarks is None:

            print(
                "\nERROR: Image landmarks not detected."
            )

            return

        print(
            "\nImage landmarks detected:"
        )

        print(
            f"Count: {len(landmarks)}"
        )

        print(
            "\nSelected landmarks:"
        )

        print(
            f"Left Hip    : "
            f"x={landmarks[23].x:.4f}, "
            f"y={landmarks[23].y:.4f}"
        )

        print(
            f"Left Knee   : "
            f"x={landmarks[25].x:.4f}, "
            f"y={landmarks[25].y:.4f}"
        )

        print(
            f"Left Ankle  : "
            f"x={landmarks[27].x:.4f}, "
            f"y={landmarks[27].y:.4f}"
        )

        print(
            f"Right Hip   : "
            f"x={landmarks[24].x:.4f}, "
            f"y={landmarks[24].y:.4f}"
        )

        print(
            f"Right Knee  : "
            f"x={landmarks[26].x:.4f}, "
            f"y={landmarks[26].y:.4f}"
        )

        print(
            f"Right Ankle : "
            f"x={landmarks[28].x:.4f}, "
            f"y={landmarks[28].y:.4f}"
        )

        print(
            "\nIMAGE LANDMARK EXTRACTION PASSED"
        )

        print("=" * 80)

    finally:

        detector.close()


if __name__ == "__main__":
    main()