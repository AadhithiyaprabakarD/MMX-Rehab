from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_image_landmarks,
    extract_world_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_joint_angle_with_confidence
)

from backend.mmx_kinematics.visualization import (
    draw_pose,
    draw_joint_measurement,
    draw_measurement_panel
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
    / "mmx_annotated.png"
)


def main():

    print("=" * 80)
    print("MMX VISUALIZATION TEST")
    print("=" * 80)

    print(
        f"\nInput image:\n{IMAGE_PATH}"
    )

    print(
        f"\nOutput image:\n{OUTPUT_PATH}"
    )

    # --------------------------------------------------------
    # LOAD IMAGE
    # --------------------------------------------------------

    image = cv2.imread(
        str(IMAGE_PATH)
    )

    if image is None:

        raise FileNotFoundError(
            f"Could not load image: "
            f"{IMAGE_PATH}"
        )

    # --------------------------------------------------------
    # MEDIAPIPE
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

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
            f"Image landmarks: "
            f"{len(image_landmarks)}"
        )

        print(
            f"World landmarks: "
            f"{len(world_landmarks)}"
        )

        # ----------------------------------------------------
        # DRAW SKELETON
        # ----------------------------------------------------

        output = draw_pose(
            image,
            image_landmarks
        )

        # ----------------------------------------------------
        # CALCULATE KNEES
        # ----------------------------------------------------

        measurements = {}

        left_knee = (
            calculate_joint_angle_with_confidence(
                world_landmarks[23],
                world_landmarks[25],
                world_landmarks[27]
            )
        )

        right_knee = (
            calculate_joint_angle_with_confidence(
                world_landmarks[24],
                world_landmarks[26],
                world_landmarks[28]
            )
        )

        # ----------------------------------------------------
        # CONVERT TO FLEXION
        # ----------------------------------------------------

        if left_knee["valid"]:

            left_knee["angle"] = (
                180.0
                - left_knee["angle"]
            )

        if right_knee["valid"]:

            right_knee["angle"] = (
                180.0
                - right_knee["angle"]
            )

        measurements[
            "left_knee"
        ] = left_knee

        measurements[
            "right_knee"
        ] = right_knee

        # ----------------------------------------------------
        # DRAW KNEES
        # ----------------------------------------------------

        output = draw_joint_measurement(
            output,
            image_landmarks,
            "left_knee",
            left_knee
        )

        output = draw_joint_measurement(
            output,
            image_landmarks,
            "right_knee",
            right_knee
        )

        # ----------------------------------------------------
        # PANEL
        # ----------------------------------------------------

        output = draw_measurement_panel(
            output,
            measurements
        )

        # ----------------------------------------------------
        # SAVE
        # ----------------------------------------------------

        success = cv2.imwrite(
            str(OUTPUT_PATH),
            output
        )

        if not success:

            raise RuntimeError(
                "Failed to save annotated image."
            )

        # ----------------------------------------------------
        # TERMINAL SUMMARY
        # ----------------------------------------------------

        print(
            "\n" + "=" * 80
        )

        print(
            "ANNOTATED MEASUREMENTS"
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
                f"Flexion angle : "
                f"{measurement['angle']:.2f}°"
            )

            print(
                f"Confidence    : "
                f"{measurement['confidence']:.3f}"
            )

            print(
                f"Valid         : "
                f"{measurement['valid']}"
            )

        print(
            "\n" + "=" * 80
        )

        print(
            "ANNOTATED IMAGE SAVED SUCCESSFULLY"
        )

        print(
            "=" * 80
        )

        print(
            f"\n{OUTPUT_PATH}"
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()