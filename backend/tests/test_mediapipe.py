import mediapipe as mp


def main():

    print("=" * 60)
    print("MMX MEDIAPIPE CONNECTION TEST")
    print("=" * 60)

    print(
        f"MediaPipe version: {mp.__version__}"
    )

    print(
        "MediaPipe imported successfully."
    )

    print(
        "Pose Landmarker API available:"
    )

    print(
        hasattr(
            mp.tasks.vision,
            "PoseLandmarker"
        )
    )

    print("=" * 60)


if __name__ == "__main__":
    main()