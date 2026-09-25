"""
Real MediaPipe → MMXProcessor → ExerciseSession test.

Uses an image/video frame containing a person.

Pipeline:

    Image
      ↓
    MediaPipe
      ↓
    World + image landmarks
      ↓
    MMXProcessor
      ↓
    ExerciseSession
      ↓
    ExerciseAnalyzer
"""

from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
)

from backend.mmx_kinematics.processor import (
    MMXProcessor,
)

from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer,
)

from backend.mmx_kinematics.exercise_definitions import (
    create_exercise,
)

from backend.mmx_kinematics.exercise_session import (
    ExerciseSession,
)


# ============================================================
# CONFIGURATION
# ============================================================

MODEL_PATH = (
    Path("models")
    / "pose_landmarker"
    / "pose_landmarker_full.task"
)

# Change this to an existing test image if needed.
IMAGE_PATH = (
    Path("data")
    / "test_pose_converted.jpg"
)


# ============================================================
# LANDMARK EXTRACTION
# ============================================================

def extract_landmarks(result):
    """
    Extract the first detected pose.

    Returns
    -------
    tuple
        (world_landmarks, image_landmarks)

    or

        (None, None)
    """

    if result is None:
        return None, None

    if not result.pose_world_landmarks:
        return None, None

    if not result.pose_landmarks:
        return None, None

    world_landmarks = (
        result.pose_world_landmarks[0]
    )

    image_landmarks = (
        result.pose_landmarks[0]
    )

    return (
        world_landmarks,
        image_landmarks,
    )


# ============================================================
# MAIN TEST
# ============================================================

def main():

    print("=" * 80)
    print("MMX REAL EXERCISE SESSION TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # MODEL
    # --------------------------------------------------------

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    print(
        f"\nModel: {MODEL_PATH}"
    )

    # --------------------------------------------------------
    # IMAGE
    # --------------------------------------------------------

    if not IMAGE_PATH.exists():

        raise FileNotFoundError(
            f"Test image not found: {IMAGE_PATH}"
        )

    print(
        f"Image: {IMAGE_PATH}"
    )

    # --------------------------------------------------------
    # DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    print(
        "\nMediaPipe detector: CREATED"
    )

    # --------------------------------------------------------
    # PROCESSOR
    # --------------------------------------------------------

    processor = MMXProcessor(
        measurement_mode="3d",
        min_visibility=0.60,
        alpha=0.1,
    )

    print(
        "MMXProcessor: CREATED"
    )

    # --------------------------------------------------------
    # EXERCISE
    # --------------------------------------------------------

    definition = create_exercise(
        name="Elbow Flexion",
        side="left",
        joint="elbow",
        proximal="shoulder",
        distal="wrist",
        start_angle=160.0,
        target_angle=60.0,
        direction="decreasing",
    )

    analyzer = (
        ExerciseAnalyzer.from_definition(
            definition
        )
    )

    session = ExerciseSession(
        analyzer
    )

    print(
        "Exercise:",
        definition.name
    )

    print(
        "Joint:",
        definition.joint_name
    )

    # --------------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------------

    frame = cv2.imread(
        str(IMAGE_PATH)
    )

    if frame is None:

        raise RuntimeError(
            "OpenCV could not load test image"
        )

    print(
        "\nImage loaded:",
        frame.shape
    )

    # --------------------------------------------------------
    # MEDIAPIPE
    # --------------------------------------------------------

    mp_result = detector.detect_frame(
        frame
    )

    (
        world_landmarks,
        image_landmarks,
    ) = extract_landmarks(
        mp_result
    )

    # --------------------------------------------------------
    # DETECTION VALIDATION
    # --------------------------------------------------------

    if world_landmarks is None:

        print(
            "\nNO POSE DETECTED"
        )

        detector.close()

        return

    print(
        "\nPose detected: PASSED"
    )

    print(
        "World landmarks:",
        len(world_landmarks)
    )

    print(
        "Image landmarks:",
        len(image_landmarks)
    )

    assert len(
        world_landmarks
    ) >= 33

    assert len(
        image_landmarks
    ) >= 33

    # --------------------------------------------------------
    # MMX PROCESSOR
    # --------------------------------------------------------

    mmx_result = processor.process(
        world_landmarks=world_landmarks,
        image_landmarks=image_landmarks,
    )

    print(
        "\nMMXProcessor result:"
    )

    print(
        "valid:",
        mmx_result["valid"]
    )

    print(
        "measurement_mode:",
        mmx_result.get(
            "measurement_mode"
        )
    )

    # --------------------------------------------------------
    # CHECK ELBOW
    # --------------------------------------------------------

    left_elbow = (
        mmx_result["joints"]
        .get("left_elbow")
    )

    print(
        "\nLeft elbow measurement:"
    )

    print(
        left_elbow
    )

    assert left_elbow is not None

    if not left_elbow["valid"]:

        print(
            "\nLeft elbow measurement is "
            "not valid because landmark "
            "confidence was insufficient."
        )

        detector.close()

        return

    angle = left_elbow["angle"]

    assert angle is not None

    print(
        "\nLeft elbow filtered angle:",
        angle
    )

    # --------------------------------------------------------
    # EXERCISE SESSION
    # --------------------------------------------------------

    exercise_result = session.update(
        mmx_result
    )

    print(
        "\nExerciseSession result:"
    )

    print(
        exercise_result
    )

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    assert (
        exercise_result["mmx_valid"]
        is True
    )

    assert (
        exercise_result["joint"]
        == "left_elbow"
    )

    assert (
        exercise_result["exercise"]
        == "Elbow Flexion"
    )

    assert (
        exercise_result["filtered_angle"]
        is not None
    )

    print(
        "\nMMX → ExerciseSession: PASSED"
    )

    # --------------------------------------------------------
    # CLEANUP
    # --------------------------------------------------------

    detector.close()

    print(
        "\nMediaPipe detector: CLOSED"
    )

    print("\n" + "=" * 80)
    print(
        "MMX REAL EXERCISE SESSION TEST PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()





