from pathlib import Path

import cv2

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle_with_confidence,
    calculate_elbow_angle_with_confidence
)


# ============================================================
# PATHS
# ============================================================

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

OUTPUT_PATH = (
    ROOT
    / "data"
    / "annotated_pose.jpg"
)


# ============================================================
# MEDIAPIPE LANDMARK CONNECTIONS
# ============================================================

CONNECTIONS = [

    # Left arm
    (11, 13),
    (13, 15),

    # Right arm
    (12, 14),
    (14, 16),

    # Left leg
    (23, 25),
    (25, 27),

    # Right leg
    (24, 26),
    (26, 28),

    # Shoulders
    (11, 12),

    # Hips
    (23, 24),

    # Torso
    (11, 23),
    (12, 24)
]


# ============================================================
# IMPORTANT LANDMARKS
# ============================================================

IMPORTANT_LANDMARKS = [
    11, 12,     # shoulders
    13, 14,     # elbows
    15, 16,     # wrists
    23, 24,     # hips
    25, 26,     # knees
    27, 28      # ankles
]


# ============================================================
# DRAW SKELETON
# ============================================================

def draw_skeleton(
    image,
    landmarks,
    width,
    height
):
    """
    Draw the anatomical skeleton directly
    over the detected person.
    """

    for index_a, index_b in CONNECTIONS:

        a = landmarks[index_a]
        b = landmarks[index_b]

        x1 = int(a.x * width)
        y1 = int(a.y * height)

        x2 = int(b.x * width)
        y2 = int(b.y * height)

        cv2.line(
            image,
            (x1, y1),
            (x2, y2),
            (255, 0, 0),
            3,
            cv2.LINE_AA
        )


# ============================================================
# DRAW JOINT LANDMARK
# ============================================================

def draw_joint(
    image,
    landmark,
    width,
    height
):
    """
    Draw a small white outer circle and
    red center directly on the landmark.
    """

    x = int(landmark.x * width)
    y = int(landmark.y * height)

    # White outer circle
    cv2.circle(
        image,
        (x, y),
        7,
        (255, 255, 255),
        -1,
        cv2.LINE_AA
    )

    # Red center
    cv2.circle(
        image,
        (x, y),
        4,
        (0, 0, 255),
        -1,
        cv2.LINE_AA
    )


# ============================================================
# DRAW CLEAN ANGLE LABEL
# ============================================================

def draw_angle_label(
    image,
    text,
    landmark,
    width,
    height,
    dx,
    dy
):
    """
    Draw an angle label at an offset from
    the corresponding anatomical joint.
    """

    x = int(
        landmark.x * width
    ) + dx

    y = int(
        landmark.y * height
    ) + dy

    font = cv2.FONT_HERSHEY_SIMPLEX

    font_scale = 0.48
    thickness = 2

    (text_width, text_height), baseline = (
        cv2.getTextSize(
            text,
            font,
            font_scale,
            thickness
        )
    )

    padding_x = 6
    padding_y = 5

    x = max(
        padding_x,
        min(
            x,
            width - text_width - padding_x
        )
    )

    y = max(
        text_height + padding_y,
        min(
            y,
            height - baseline - padding_y
        )
    )

    top_left = (
        x - padding_x,
        y - text_height - padding_y
    )

    bottom_right = (
        x + text_width + padding_x,
        y + baseline + padding_y
    )

    cv2.rectangle(
        image,
        top_left,
        bottom_right,
        (0, 0, 0),
        -1
    )

    cv2.rectangle(
        image,
        top_left,
        bottom_right,
        (255, 255, 255),
        1
    )

    cv2.putText(
        image,
        text,
        (x, y),
        font,
        font_scale,
        (255, 255, 255),
        thickness,
        cv2.LINE_AA
    )

# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("MMX ANATOMICAL LANDMARK VISUALIZATION")
    print("=" * 70)

    # ========================================================
    # LOAD IMAGE
    # ========================================================

    image = cv2.imread(
        str(IMAGE_PATH)
    )

    if image is None:

        raise RuntimeError(
            f"Could not load image: {IMAGE_PATH}"
        )

    height, width = image.shape[:2]

    print(
        f"\nImage size: {width} x {height}"
    )

    # ========================================================
    # CREATE DETECTOR
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ====================================================
        # DETECT POSE
        # ====================================================

        result = detector.detect(
            IMAGE_PATH
        )

        if not result.pose_landmarks:

            print(
                "\nNo pose detected."
            )

            return

        print(
            "\nPose detected successfully."
        )

        # ====================================================
        # IMAGE LANDMARKS
        # ====================================================

        image_landmarks = (
            result.pose_landmarks[0]
        )

        # ====================================================
        # WORLD LANDMARKS
        # ====================================================

        world_landmarks = (
            extract_world_landmarks(
                result
            )
        )

        if world_landmarks is None:

            print(
                "\nWorld landmarks unavailable."
            )

            return

        print(
            f"World landmarks: "
            f"{len(world_landmarks)}"
        )

        # ====================================================
        # DRAW SKELETON
        # ====================================================

        draw_skeleton(
            image,
            image_landmarks,
            width,
            height
        )

        # ====================================================
        # DRAW IMPORTANT JOINTS
        # ========================================================

        for index in IMPORTANT_LANDMARKS:

            draw_joint(
                image,
                image_landmarks[index],
                width,
                height
            )

        # ====================================================
        # CALCULATE LEFT KNEE
        # ====================================================

        left_knee = (
            calculate_knee_angle_with_confidence(
                world_landmarks[23],
                world_landmarks[25],
                world_landmarks[27]
            )
        )

        # ====================================================
        # CALCULATE RIGHT KNEE
        # ====================================================

        right_knee = (
            calculate_knee_angle_with_confidence(
                world_landmarks[24],
                world_landmarks[26],
                world_landmarks[28]
            )
        )

        # ====================================================
        # CALCULATE LEFT ELBOW
        # ====================================================

        left_elbow = (
            calculate_elbow_angle_with_confidence(
                world_landmarks[11],
                world_landmarks[13],
                world_landmarks[15]
            )
        )

        # ====================================================
        # CALCULATE RIGHT ELBOW
        # ====================================================

        right_elbow = (
            calculate_elbow_angle_with_confidence(
                world_landmarks[12],
                world_landmarks[14],
                world_landmarks[16]
            )
        )

        # ====================================================
        # DRAW LEFT KNEE LABEL
        # ====================================================

        if left_knee["angle"] is not None:

            draw_angle_label(
                image,
                f"L Knee: {left_knee['angle']:.1f} deg",
                image_landmarks[25],
                width,
                height,
                -135,
                45
            )

        # ====================================================
        # DRAW RIGHT KNEE LABEL
        # ====================================================

        if right_knee["angle"] is not None:

            draw_angle_label(
                image,
                f"R Knee: {right_knee['angle']:.1f} deg",
                image_landmarks[26],
                width,
                height,
                15,
                45
            )

        # ====================================================
        # LEFT ELBOW
        # ====================================================

        if left_elbow["angle"] is not None:
        
            draw_angle_label(
                image,
                f"L Elbow: {left_elbow['angle']:.1f} deg",
                image_landmarks[13],
                width,
                height,
                -150,
                -65
            )


        # ====================================================
        # RIGHT ELBOW
        # ====================================================

        if right_elbow["angle"] is not None:
        
            draw_angle_label(
                image,
                f"R Elbow: {right_elbow['angle']:.1f} deg",
                image_landmarks[14],
                width,
                height,
                20,
                -20
            )          
        # ====================================================
        # TITLE
        # ====================================================

        cv2.putText(
            image,
            "MMX Pose Analysis",
            (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.70,
            (255, 0, 255),
            2,
            cv2.LINE_AA
        )

        # ====================================================
        # SAVE IMAGE
        # ====================================================

        success = cv2.imwrite(
            str(OUTPUT_PATH),
            image
        )

        if not success:

            raise RuntimeError(
                "Failed to save annotated image."
            )

        # ====================================================
        # TERMINAL OUTPUT
        # ====================================================

        print(
            "\n============================================================"
        )

        print(
            "MMX JOINT ANGLES"
        )

        print(
            "============================================================"
        )

        print(
            f"Left Knee  : "
            f"{left_knee['angle']:.2f}°"
        )

        print(
            f"Right Knee : "
            f"{right_knee['angle']:.2f}°"
        )

        print(
            f"Left Elbow : "
            f"{left_elbow['angle']:.2f}°"
        )

        print(
            f"Right Elbow: "
            f"{right_elbow['angle']:.2f}°"
        )

        print(
            "\nAnnotated image saved:"
        )

        print(
            OUTPUT_PATH
        )

        print(
            "\nVisualization completed successfully."
        )

    finally:

        detector.close()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()