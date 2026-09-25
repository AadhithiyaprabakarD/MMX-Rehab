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
    draw_pose,
    draw_joint_measurement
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


# ============================================================
# JOINT COLORS
# ============================================================

JOINT_COLORS = {

    "left_knee":
        (0, 215, 255),

    "right_knee":
        (0, 165, 255),

    "left_hip":
        (0, 255, 0),

    "right_hip":
        (0, 255, 255),

    "left_elbow":
        (255, 0, 200),

    "right_elbow":
        (255, 100, 180),

    "left_shoulder":
        (255, 170, 0),

    "right_shoulder":
        (0, 180, 255),

    "left_ankle":
        (50, 205, 50),

    "right_ankle":
        (0, 165, 255)
}


# ============================================================
# DASHBOARD
# ============================================================

def create_dashboard(
    measurements,
    width=720,
    height=900
):
    """
    Create the separate MMX dashboard.

    The dashboard is intentionally kept separate
    from the camera overlay.
    """

    dashboard = (
        __import__("numpy")
        .zeros(
            (height, width, 3),
            dtype="uint8"
        )
    )

    # --------------------------------------------------------
    # BACKGROUND
    # --------------------------------------------------------

    dashboard[:] = (
        24,
        18,
        14
    )

    # --------------------------------------------------------
    # TITLE
    # --------------------------------------------------------

    cv2.putText(
        dashboard,
        "MMX JOINT MEASUREMENTS",
        (30, 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.85,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    cv2.putText(
        dashboard,
        "LIVE BIOMECHANICAL ANALYSIS",
        (30, 72),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (180, 180, 180),
        1,
        cv2.LINE_AA
    )

    # --------------------------------------------------------
    # HEADERS
    # --------------------------------------------------------

    cv2.putText(
        dashboard,
        "JOINT",
        (30, 115),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (190, 190, 190),
        1,
        cv2.LINE_AA
    )

    cv2.putText(
        dashboard,
        "ANGLE",
        (360, 115),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (190, 190, 190),
        1,
        cv2.LINE_AA
    )

    cv2.putText(
        dashboard,
        "CONF.",
        (530, 115),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (190, 190, 190),
        1,
        cv2.LINE_AA
    )

    cv2.line(
        dashboard,
        (25, 135),
        (width - 25, 135),
        (80, 80, 80),
        1
    )

    # --------------------------------------------------------
    # JOINT ORDER
    # --------------------------------------------------------

    joint_order = [

        "left_knee",
        "right_knee",

        "left_hip",
        "right_hip",

        "left_elbow",
        "right_elbow",

        "left_shoulder",
        "right_shoulder",

        "left_ankle",
        "right_ankle"
    ]

    # --------------------------------------------------------
    # ROWS
    # --------------------------------------------------------

    y = 170

    for joint_name in joint_order:

        measurement = (
            measurements.get(
                joint_name,
                {}
            )
        )

        valid = measurement.get(
            "valid",
            False
        )

        angle = measurement.get(
            "angle"
        )

        confidence = measurement.get(
            "confidence",
            0.0
        )

        color = JOINT_COLORS.get(
            joint_name,
            (255, 255, 255)
        )

        # ----------------------------------------------------
        # COLOR DOT
        # ----------------------------------------------------

        cv2.circle(
            dashboard,
            (40, y - 6),
            8,
            color,
            -1
        )

        # ----------------------------------------------------
        # NAME
        # ----------------------------------------------------

        display_name = (
            joint_name.upper()
        )

        cv2.putText(
            dashboard,
            display_name,
            (60, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.43,
            (235, 235, 235),
            1,
            cv2.LINE_AA
        )

        # ----------------------------------------------------
        # ANGLE
        # ----------------------------------------------------

        if valid and angle is not None:

            angle_text = (
                f"{angle:.2f}°"
            )

            cv2.putText(
                dashboard,
                angle_text,
                (360, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.62,
                color,
                2,
                cv2.LINE_AA
            )

        else:

            cv2.putText(
                dashboard,
                "--",
                (360, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.62,
                (120, 120, 120),
                2,
                cv2.LINE_AA
            )

        # ----------------------------------------------------
        # CONFIDENCE
        # ----------------------------------------------------

        confidence_text = (
            f"{confidence * 100:.1f}%"
        )

        cv2.putText(
            dashboard,
            confidence_text,
            (530, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.38,
            (200, 200, 200),
            1,
            cv2.LINE_AA
        )

        # ----------------------------------------------------
        # ROW LINE
        # ----------------------------------------------------

        cv2.line(
            dashboard,
            (25, y + 22),
            (width - 25, y + 22),
            (65, 65, 65),
            1
        )

        y += 62

    # --------------------------------------------------------
    # TRACKING STATUS
    # --------------------------------------------------------

    valid_count = sum(

        1

        for joint_name
        in joint_order

        if measurements.get(
            joint_name,
            {}
        ).get(
            "valid",
            False
        )
    )

    status_y = (
        height - 75
    )

    cv2.rectangle(
        dashboard,
        (25, status_y - 25),
        (width - 25, height - 25),
        (38, 32, 24),
        -1
    )

    if valid_count == len(
        joint_order
    ):

        status_color = (
            80,
            220,
            40
        )

        status_text = (
            f"TRACKING: "
            f"{valid_count}/10 JOINTS VALID"
        )

    else:

        status_color = (
            0,
            165,
            255
        )

        status_text = (
            f"TRACKING: "
            f"{valid_count}/10 JOINTS VALID"
        )

    cv2.putText(
        dashboard,
        status_text,
        (45, status_y + 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        status_color,
        2,
        cv2.LINE_AA
    )

    return dashboard


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX LIVE CAMERA + SEPARATE DASHBOARD")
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
    # OPTIONAL CAMERA SETTINGS
    # --------------------------------------------------------

    camera.set(
        cv2.CAP_PROP_FRAME_WIDTH,
        1280
    )

    camera.set(
        cv2.CAP_PROP_FRAME_HEIGHT,
        720
    )

    # --------------------------------------------------------
    # DETECTOR
    # --------------------------------------------------------

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    # --------------------------------------------------------
    # MMX PROCESSOR
    # --------------------------------------------------------

    processor = MMXProcessor(

        measurement_mode="auto",

        min_visibility=0.60,

        alpha=0.1
    )

    print()
    print(
        "Camera started."
    )

    print(
        "Press Q to quit."
    )

    print(
        "Press R to reset smoothing."
    )

    print("=" * 80)

    try:

        while True:

            # =================================================
            # READ CAMERA
            # =================================================

            success, frame = (
                camera.read()
            )

            if not success:

                print(
                    "Could not read camera frame."
                )

                break

            # =================================================
            # DETECT POSE
            # =================================================

            result = detector.detect(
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

                camera_view = (
                    frame.copy()
                )

                cv2.putText(
                    camera_view,
                    "NO POSE DETECTED",
                    (30, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )

                cv2.putText(
                    camera_view,
                    "Move back and keep your full body visible",
                    (30, 85),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (255, 255, 255),
                    1,
                    cv2.LINE_AA
                )

                cv2.imshow(
                    "MMX LIVE CAMERA",
                    camera_view
                )

                # Empty dashboard
                empty_dashboard = (
                    create_dashboard({})
                )

                cv2.imshow(
                    "MMX DASHBOARD",
                    empty_dashboard
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )

                if key == ord("q"):

                    break

                if key == ord("r"):

                    processor.reset()

                continue

            # =================================================
            # DRAW SKELETON
            # =================================================

            camera_view = (
                frame.copy()
            )

            camera_view = draw_pose(
                camera_view,
                image_landmarks
            )

            # =================================================
            # MMX PROCESSING
            # =================================================

            processed = (
                processor.process(
                    world_landmarks,
                    image_landmarks
                )
            )

            # =================================================
            # MEASUREMENTS
            # =================================================

            if processed["valid"]:

                joints = (
                    processed["joints"]
                )

                # ---------------------------------------------
                # DRAW ANGLE MEASUREMENTS ON BODY
                # ---------------------------------------------

                for (
                    joint_name,
                    measurement
                ) in joints.items():

                    if not measurement.get(
                        "valid",
                        False
                    ):

                        continue

                    camera_view = (
                        draw_joint_measurement(
                            camera_view,
                            image_landmarks,
                            joint_name,
                            measurement
                        )
                    )

            else:

                joints = {}

            # =================================================
            # DASHBOARD
            # =================================================

            dashboard = (
                create_dashboard(
                    joints
                )
            )

            # =================================================
            # DISPLAY CAMERA
            # =================================================

            cv2.imshow(
                "MMX LIVE CAMERA",
                camera_view
            )

            # =================================================
            # DISPLAY DASHBOARD
            # =================================================

            cv2.imshow(
                "MMX DASHBOARD",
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
            # RESET FILTER
            # -------------------------------------------------

            if key == ord("r"):

                processor.reset()

                print(
                    "MMX filters reset."
                )

    finally:

        # =====================================================
        # CLEANUP
        # =====================================================

        camera.release()

        cv2.destroyAllWindows()

        detector.close()

        processor.reset()

        print()
        print(
            "MMX live camera test closed."
        )


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()