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


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    ROOT
    / "models"
    / "pose_landmarker"
    / "pose_landmarker_full.task"
)


def main():

    print("=" * 80)
    print("MMX LIVE ANKLE DIRECTION TEST")
    print("=" * 80)

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        raise RuntimeError(
            "Could not open webcam."
        )

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    processor = MMXProcessor(
        measurement_mode="3d",
        min_visibility=0.60,
        alpha=0.1
    )

    # --------------------------------------------------------
    # CALIBRATION STATE
    # --------------------------------------------------------

    calibration_active = False

    print()
    print("Camera started.")
    print()
    print("Controls:")
    print("C = start ankle neutral calibration")
    print("R = reset calibration")
    print("Q = quit")
    print()
    print("Stand still before pressing C.")
    print("=" * 80)

    try:

        while True:

            # ------------------------------------------------
            # CAMERA FRAME
            # ------------------------------------------------

            success, frame = camera.read()

            if not success:

                print(
                    "Could not read camera frame."
                )

                break

            # ------------------------------------------------
            # POSE DETECTION
            # ------------------------------------------------

            result = detector.detect(frame)

            image_landmarks = (
                extract_image_landmarks(result)
            )

            world_landmarks = (
                extract_world_landmarks(result)
            )

            if (
                image_landmarks is None
                or world_landmarks is None
            ):

                cv2.putText(
                    frame,
                    "NO POSE DETECTED",
                    (30, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2
                )

                cv2.imshow(
                    "MMX ANKLE DIRECTION TEST",
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break

                continue

            # ------------------------------------------------
            # PROCESS
            # ------------------------------------------------

            processed = processor.process(
                world_landmarks,
                image_landmarks
            )

            if not processed["valid"]:

                cv2.imshow(
                    "MMX ANKLE DIRECTION TEST",
                    frame
                )

                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break

                continue

            joints = processed["joints"]

            left = joints.get("left_ankle")
            right = joints.get("right_ankle")

            left_angle = None
            right_angle = None

            if left and left["valid"]:

                left_angle = left.get("angle")

            if right and right["valid"]:

                right_angle = right.get("angle")

            # ------------------------------------------------
            # CALIBRATION
            # ------------------------------------------------

            if calibration_active:

                if (
                    left_angle is not None
                    and right_angle is not None
                ):

                    status = (
                        processor.calibrate_ankles(
                            left_angle,
                            right_angle
                        )
                    )

                    progress = (
                        status["progress"]
                        * 100
                    )

                    cv2.putText(
                        frame,
                        f"CALIBRATING: {progress:.0f}%",
                        (30, 330),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        "STAND STILL",
                        (30, 365),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 255),
                        2
                    )

                    if status["calibrated"]:

                        calibration_active = False

                        print()
                        print(
                            "Calibration completed."
                        )

                        print(
                            f"Left neutral  : "
                            f"{status['left_neutral']:.2f}°"
                        )

                        print(
                            f"Right neutral : "
                            f"{status['right_neutral']:.2f}°"
                        )

            # ------------------------------------------------
            # DISPLAY LEFT ANKLE
            # ------------------------------------------------

            if left and left["valid"]:

                raw = left.get("angle")

                neutral = left.get(
                    "neutral_angle"
                )

                relative = left.get(
                    "relative_angle"
                )

                cv2.putText(
                    frame,
                    "LEFT ANKLE",
                    (30, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                if raw is not None:

                    cv2.putText(
                        frame,
                        f"Raw: {raw:.1f} deg",
                        (30, 70),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                if neutral is not None:

                    cv2.putText(
                        frame,
                        f"Neutral: {neutral:.1f} deg",
                        (30, 100),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                if relative is not None:

                    cv2.putText(
                        frame,
                        f"Relative: {relative:+.1f} deg",
                        (30, 130),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

            # ------------------------------------------------
            # DISPLAY RIGHT ANKLE
            # ------------------------------------------------

            if right and right["valid"]:

                raw = right.get("angle")

                neutral = right.get(
                    "neutral_angle"
                )

                relative = right.get(
                    "relative_angle"
                )

                cv2.putText(
                    frame,
                    "RIGHT ANKLE",
                    (30, 180),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2
                )

                if raw is not None:

                    cv2.putText(
                        frame,
                        f"Raw: {raw:.1f} deg",
                        (30, 210),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                if neutral is not None:

                    cv2.putText(
                        frame,
                        f"Neutral: {neutral:.1f} deg",
                        (30, 240),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

                if relative is not None:

                    cv2.putText(
                        frame,
                        f"Relative: {relative:+.1f} deg",
                        (30, 270),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 255),
                        2
                    )

            # ------------------------------------------------
            # STATUS
            # ------------------------------------------------

            status = (
                processor
                .get_ankle_calibration_status()
            )

            if calibration_active:

                status_text = (
                    f"CALIBRATING "
                    f"{status['collected_frames']}/"
                    f"{status['required_frames']}"
                )

            elif status["calibrated"]:

                status_text = (
                    "CALIBRATION COMPLETE"
                )

            else:

                status_text = (
                    "Press C to calibrate"
                )

            cv2.putText(
                frame,
                status_text,
                (30, 420),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            # ------------------------------------------------
            # SHOW CAMERA
            # ------------------------------------------------

            cv2.imshow(
                "MMX ANKLE DIRECTION TEST",
                frame
            )

            # ------------------------------------------------
            # KEYBOARD
            # ------------------------------------------------

            key = cv2.waitKey(1) & 0xFF

            if key == ord("c"):

                processor.reset_ankle_calibration()

                calibration_active = True

                print()
                print(
                    "Calibration started."
                )
                print(
                    "Stand still for 30 valid frames."
                )

            elif key == ord("r"):

                processor.reset_ankle_calibration()

                calibration_active = False

                print()
                print(
                    "Calibration reset."
                )

            elif key == ord("q"):

                break

    finally:

        camera.release()

        cv2.destroyAllWindows()

        detector.close()

        processor.reset()

        print()
        print(
            "MMX ankle direction test closed."
        )


if __name__ == "__main__":
    main()