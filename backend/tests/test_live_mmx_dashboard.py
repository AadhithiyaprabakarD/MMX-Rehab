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

def draw_ankle_status_panel(
    image,
    measurements,
    calibration_status
):
    """
    Draw a dedicated ankle movement panel.

    This function only displays values that have
    already been calculated by MMXProcessor.
    It does not calculate angles or movement.
    """

    output = image.copy()

    height, width = output.shape[:2]

    # --------------------------------------------------------
    # PANEL DIMENSIONS
    # --------------------------------------------------------

    panel_width = 430
    panel_height = 150

    panel_x = 20
    panel_y = height - panel_height - 20

    # Make sure the panel fits on smaller images.
    panel_width = min(
        panel_width,
        width - 40
    )

    panel_height = min(
        panel_height,
        height - 40
    )

    # --------------------------------------------------------
    # PANEL BACKGROUND
    # --------------------------------------------------------

    cv2.rectangle(
        output,
        (
            panel_x,
            panel_y
        ),
        (
            panel_x + panel_width,
            panel_y + panel_height
        ),
        (25, 25, 25),
        -1
    )

    cv2.rectangle(
        output,
        (
            panel_x,
            panel_y
        ),
        (
            panel_x + panel_width,
            panel_y + panel_height
        ),
        (180, 180, 180),
        1
    )

    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    cv2.putText(
        output,
        "ANKLE MOVEMENT",
        (
            panel_x + 15,
            panel_y + 28
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # LEFT ANKLE
    # --------------------------------------------------------

    left = measurements.get(
        "left_ankle"
    )

    if left is not None:

        relative = left.get(
            "relative_angle"
        )

        movement = left.get(
            "movement"
        )

        if (
            relative is not None
            and movement is not None
        ):

            left_text = (
                f"LEFT   "
                f"{relative:+.1f} deg   "
                f"{movement.upper()}"
            )

        else:

            left_text = (
                "LEFT   CALIBRATING"
            )

    else:

        left_text = (
            "LEFT   UNAVAILABLE"
        )

    cv2.putText(
        output,
        left_text,
        (
            panel_x + 15,
            panel_y + 65
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # RIGHT ANKLE
    # --------------------------------------------------------

    right = measurements.get(
        "right_ankle"
    )

    if right is not None:

        relative = right.get(
            "relative_angle"
        )

        movement = right.get(
            "movement"
        )

        if (
            relative is not None
            and movement is not None
        ):

            right_text = (
                f"RIGHT  "
                f"{relative:+.1f} deg   "
                f"{movement.upper()}"
            )

        else:

            right_text = (
                "RIGHT  CALIBRATING"
            )

    else:

        right_text = (
            "RIGHT  UNAVAILABLE"
        )

    cv2.putText(
        output,
        right_text,
        (
            panel_x + 15,
            panel_y + 95
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # CALIBRATION STATUS
    # --------------------------------------------------------

    if calibration_status["calibrated"]:

        calibration_text = (
            "CALIBRATION: COMPLETE"
        )

    else:

        collected = (
            calibration_status[
                "collected_frames"
            ]
        )

        required = (
            calibration_status[
                "required_frames"
            ]
        )

        calibration_text = (
            f"CALIBRATION: "
            f"{collected}/{required}"
        )

    cv2.putText(
        output,
        calibration_text,
        (
            panel_x + 15,
            panel_y + 130
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )

    return output


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX LIVE CAMERA + DASHBOARD")
    print("=" * 80)

    # --------------------------------------------------------
    # CAMERA
    # --------------------------------------------------------

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():

        raise RuntimeError(
            "Could not open webcam."
        )

    # --------------------------------------------------------
    # PROCESSOR
    # --------------------------------------------------------

    processor = MMXProcessor(
        measurement_mode="auto",
        min_visibility=0.60,
        alpha=0.1
    )

    # --------------------------------------------------------
    # MEDIAPIPE
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # --------------------------------------------------------
    # CALIBRATION CONTROL
    # --------------------------------------------------------

    calibration_active = False

    print()
    print("MMX camera started.")
    print()
    print("CONTROLS")
    print("--------------------------------")
    print("C = Start ankle calibration")
    print("R = Reset filters + calibration")
    print("Q = Quit")
    print("--------------------------------")

    try:

        while True:

            # =================================================
            # READ CAMERA
            # =================================================

            success, frame = camera.read()

            if not success:

                print(
                    "Failed to read camera frame."
                )

                break

            # =================================================
            # DETECT POSE
            # =================================================

            result = detector.detect_frame(
                frame
            )

            # =================================================
            # EXTRACT LANDMARKS
            # =================================================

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

            # =================================================
            # NO POSE
            # =================================================

            if (
                image_landmarks is None
                or world_landmarks is None
            ):

                cv2.putText(
                    frame,
                    "NO POSE DETECTED",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )

                cv2.imshow(
                    "MMX LIVE CAMERA",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):

                    break

                continue

            # =================================================
            # PROCESS POSE
            # =================================================

            processed = processor.process(
                world_landmarks,
                image_landmarks
            )

            if not processed["valid"]:

                cv2.imshow(
                    "MMX LIVE CAMERA",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):

                    break

                continue

            measurements = (
                processed["joints"]
            )

            # =================================================
            # ANKLE CALIBRATION
            # =================================================

            if calibration_active:

                left_measurement = (
                    measurements.get(
                        "left_ankle"
                    )
                )

                right_measurement = (
                    measurements.get(
                        "right_ankle"
                    )
                )

                left_angle = None
                right_angle = None

                if left_measurement is not None:

                    left_angle = (
                        left_measurement.get(
                            "angle"
                        )
                    )

                if right_measurement is not None:

                    right_angle = (
                        right_measurement.get(
                            "angle"
                        )
                    )

                # ---------------------------------------------
                # ONLY ADD A FRAME WHEN BOTH ANKLES ARE VALID
                # ---------------------------------------------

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
                    )

                    collected = (
                        status["collected_frames"]
                    )

                    required = (
                        status["required_frames"]
                    )

                    # -----------------------------------------
                    # CALIBRATION TEXT
                    # -----------------------------------------

                    calibration_text = (
                        f"CALIBRATING ANKLES  "
                        f"{collected}/{required}"
                    )

                    cv2.putText(
                        frame,
                        calibration_text,
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (0, 255, 255),
                        2,
                        cv2.LINE_AA
                    )

                    # -----------------------------------------
                    # PROGRESS BAR
                    # -----------------------------------------

                    bar_x = 30
                    bar_y = 70
                    bar_width = 350
                    bar_height = 20

                    cv2.rectangle(
                        frame,
                        (
                            bar_x,
                            bar_y
                        ),
                        (
                            bar_x + bar_width,
                            bar_y + bar_height
                        ),
                        (255, 255, 255),
                        2
                    )

                    filled_width = int(
                        bar_width * progress
                    )

                    if filled_width > 0:

                        cv2.rectangle(
                            frame,
                            (
                                bar_x,
                                bar_y
                            ),
                            (
                                bar_x + filled_width,
                                bar_y + bar_height
                            ),
                            (0, 255, 255),
                            -1
                        )

                    # -----------------------------------------
                    # CALIBRATION COMPLETE
                    # -----------------------------------------

                    if status["calibrated"]:

                        calibration_active = False

                        print()
                        print(
                            "Ankle calibration completed."
                        )

                        print(
                            f"Left neutral  : "
                            f"{status['left_neutral']:.2f}°"
                        )

                        print(
                            f"Right neutral : "
                            f"{status['right_neutral']:.2f}°"
                        )

            # =================================================
            # CAMERA VIEW
            # =================================================

            camera_view = (
                draw_camera_measurements(
                    frame,
                    image_landmarks,
                    measurements
                )
            )

            calibration_status = (
                processor.get_ankle_calibration_status()
            )

            camera_view = draw_ankle_status_panel(
                camera_view,
                measurements,
                calibration_status
            )

            # =================================================
            # DISPLAY CALIBRATION STATUS
            # =================================================

            status = (
                processor
                .get_ankle_calibration_status()
            )

            if status["calibrated"]:

                cv2.putText(
                    camera_view,
                    "ANKLE CALIBRATED",
                    (30, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 0),
                    2,
                    cv2.LINE_AA
                )

            elif not calibration_active:

                cv2.putText(
                    camera_view,
                    "Press C to calibrate ankles",
                    (30, 100),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA
                )

            # =================================================
            # DASHBOARD VIEW
            # =================================================

            dashboard = (
                draw_measurement_dashboard(
                    measurements
                )
            )

            # =================================================
            # SHOW CAMERA
            # =================================================

            cv2.imshow(
                "MMX LIVE CAMERA",
                camera_view
            )

            # =================================================
            # SHOW DASHBOARD
            # =================================================

            cv2.imshow(
                "MMX JOINT MEASUREMENTS",
                dashboard
            )

            # =================================================
            # KEYBOARD
            # =================================================

            key = (
                cv2.waitKey(1)
                & 0xFF
            )

            # -------------------------------------------------
            # QUIT
            # -------------------------------------------------

            if key == ord("q"):

                break

            # -------------------------------------------------
            # START CALIBRATION
            # -------------------------------------------------

            if key == ord("c"):

                processor.reset_ankle_calibration()

                calibration_active = True

                print()
                print("=" * 60)
                print("ANKLE CALIBRATION STARTED")
                print("Stand still in your neutral position.")
                print("Keep your full body visible.")
                print("Collecting 30 valid frames...")
                print("=" * 60)

            # -------------------------------------------------
            # RESET
            # -------------------------------------------------

            if key == ord("r"):

                processor.reset()

                calibration_active = False

                print()
                print(
                    "MMX filters and ankle calibration reset."
                )

    finally:

        # =====================================================
        # CLEANUP
        # =====================================================

        camera.release()

        detector.close()

        cv2.destroyAllWindows()

        print()
        print("=" * 80)
        print("MMX SESSION ENDED")
        print("=" * 80)


if __name__ == "__main__":

    main()