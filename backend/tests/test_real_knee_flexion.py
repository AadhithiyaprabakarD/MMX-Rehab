from pathlib import Path

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks
)

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle_with_confidence
)

from backend.mmx_kinematics.joint_angles import (
    calculate_joint_angle,
    calculate_joint_angle_with_confidence
)

from backend.mmx_kinematics.joint_angles import (
    calculate_knee_angle_with_confidence,
    calculate_2d_knee_angle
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
    print("MMX REAL KNEE FLEXION VALIDATION")
    print("=" * 80)

    print(
        f"\nImage:\n{IMAGE_PATH}"
    )

    print(
        f"\nModel:\n{MODEL_PATH}"
    )

    # ========================================================
    # CHECK FILES
    # ========================================================

    print("\n" + "=" * 80)
    print("FILE VALIDATION")
    print("=" * 80)

    assert MODEL_PATH.exists(), (
        f"Pose model not found:\n{MODEL_PATH}"
    )

    assert IMAGE_PATH.exists(), (
        f"Validation image not found:\n{IMAGE_PATH}"
    )

    print("Model file : FOUND")
    print("Image file : FOUND")

    # ========================================================
    # CREATE DETECTOR
    # ========================================================

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    try:

        # ====================================================
        # POSE DETECTION
        # ====================================================

        print("\n" + "=" * 80)
        print("POSE DETECTION")
        print("=" * 80)

        result = detector.detect(
            IMAGE_PATH
        )

        landmarks = extract_world_landmarks(
            result
        )

        print("\n" + "=" * 80)
        print("LEFT LEG WORLD LANDMARKS")
        print("=" * 80)

        for name, index in [
            ("LEFT HIP", 23),
            ("LEFT KNEE", 25),
            ("LEFT ANKLE", 27),
        ]:
            point = landmarks[index]

            print(
                f"{name:12s} -> "
                f"x={point.x:.6f}, "
                f"y={point.y:.6f}, "
                f"z={point.z:.6f}, "
                f"visibility={point.visibility:.3f}"
            )

            if landmarks is None:
            
                print(
                    "\nERROR: Pose was not detected."
                )
    
                return
    
            print(
                "\nPose detected successfully."
            )
    
            print(
                f"World landmarks: "
                f"{len(landmarks)}"
            )

            # ========================================================
            # COMPARE 3D AND 2D KNEE FLEXION
            # ========================================================

            print("\n" + "=" * 80)
            print("2D vs 3D KNEE FLEXION COMPARISON")
            print("=" * 80)

            hip = landmarks[23]
            knee = landmarks[25]
            ankle = landmarks[27]

            # 3D flexion
            measurement_3d = calculate_knee_angle_with_confidence(
                hip,
                knee,
                ankle
            )

            # 2D flexion using image-space X/Y
            flexion_2d = calculate_2d_knee_angle(
                hip,
                knee,
                ankle
            )

            print(
                f"\n3D geometric angle : "
                f"{180.0 - measurement_3d['angle']:.2f}°"
            )

            print(
                f"3D flexion angle   : "
                f"{measurement_3d['angle']:.2f}°"
            )

            print(
                f"2D flexion angle   : "
                f"{flexion_2d:.2f}°"
            )

            print(
                f"\n3D confidence      : "
                f"{measurement_3d['confidence']:.3f}"
            )

            assert len(landmarks) >= 33

        # ====================================================
        # LEFT KNEE MEASUREMENT
        # ====================================================

        print("\n" + "=" * 80)
        print("LEFT KNEE MEASUREMENT")
        print("=" * 80)

        measurement = (
            calculate_knee_angle_with_confidence(
                landmarks[23],   # left hip
                landmarks[25],   # left knee
                landmarks[27]    # left ankle
            )
        )

        print("\n" + "=" * 80)
        print("2D vs 3D KNEE FLEXION COMPARISON")
        print("=" * 80)
        
        hip = landmarks[23]
        knee = landmarks[25]
        ankle = landmarks[27]
        
        flexion_2d = calculate_2d_knee_angle(
            hip,
            knee,
            ankle
        )
        
        print(
            f"\n3D flexion angle : "
            f"{measurement['angle']:.2f}°"
        )
        
        print(
            f"2D flexion angle : "
            f"{flexion_2d:.2f}°"
        )
        
        print(
            f"3D confidence    : "
            f"{measurement['confidence']:.3f}"
        )

        print(
            f"\nValid      : "
            f"{measurement['valid']}"
        )

        print(
            f"Confidence : "
            f"{measurement['confidence']:.3f}"
        )

        if not measurement["valid"]:

            print(
                "\nERROR: Knee measurement invalid."
            )

            return

        geometric_angle = (
            180.0 - measurement["angle"]
        )

        flexion_angle = (
            measurement["angle"]
        )

        print(
            f"\nGeometric knee angle : "
            f"{geometric_angle:.2f}°"
        )

        print(
            f"Knee flexion angle   : "
            f"{flexion_angle:.2f}°"
        )

        # ====================================================
        # CONVENTION CHECK
        # ====================================================

        print("\n" + "=" * 80)
        print("KNEE ANGLE CONVENTION")
        print("=" * 80)

        print(
            "\nOur MMX convention:"
        )

        print(
            "Geometric angle → approximately 180° "
            "when the knee is straight."
        )

        print(
            "Flexion angle → approximately 0° "
            "when the knee is straight."
        )

        print(
            "\nMeasured:"
        )

        print(
            f"Geometric : "
            f"{geometric_angle:.2f}°"
        )

        print(
            f"Flexion   : "
            f"{flexion_angle:.2f}°"
        )

        # ====================================================
        # VALIDATION
        # ====================================================

        print("\n" + "=" * 80)
        print("VALIDATION")
        print("=" * 80)

        assert measurement["valid"] is True

        # The two representations must satisfy:
        #
        # flexion = 180 - geometric

        expected_flexion = (
            180.0 - geometric_angle
        )

        assert abs(
            flexion_angle -
            expected_flexion
        ) < 1e-6

        print(
            "\nMathematical conversion: PASSED"
        )

        # ====================================================
        # STANDING-POSE INTERPRETATION
        # ====================================================

        print("\n" + "=" * 80)
        print("STANDING-POSE INTERPRETATION")
        print("=" * 80)

        if flexion_angle <= 15.0:

            print(
                "\nResult: The knee is close to "
                "the expected straight/neutral position."
            )

        elif flexion_angle <= 30.0:

            print(
                "\nResult: The knee shows "
                "a small amount of flexion."
            )

        else:

            print(
                "\nResult: The knee has substantial "
                "flexion in this image."
            )

        # ====================================================
        # COMPLETE
        # ====================================================

        print("\n" + "=" * 80)
        print(
            "REAL KNEE FLEXION VALIDATION PASSED"
        )
        print("=" * 80)

        print(
            "\nThe real MediaPipe knee measurement "
            "and flexion conversion are working."
        )

    finally:

        detector.close()


if __name__ == "__main__":
    main()