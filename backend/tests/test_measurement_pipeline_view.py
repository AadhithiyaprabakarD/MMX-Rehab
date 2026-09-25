from backend.mmx_kinematics.measurement_pipeline import (
    MeasurementPipeline
)


def main():

    print("=" * 80)
    print("MMX MEASUREMENT PIPELINE + VIEW INTEGRATION TEST")
    print("=" * 80)

    joint = {
        "metric_angle": 40.0,
        "metric_angle_2d": 12.0,

        "valid": True,
        "valid_2d": True,

        "confidence": 0.95
    }

    # ========================================================
    # TEST 1: FRONT VIEW
    # ========================================================

    print("\nTEST 1: FRONT VIEW")
    print("-" * 70)

    pipeline = MeasurementPipeline(
        measurement_mode="auto",
        alpha=0.1
    )

    result = pipeline.process_joint(
        joint_name="left_knee",
        joint_result=joint,
        view="front",
        view_confidence=0.99
    )

    print(result)

    assert result["valid"] is True
    assert result["method"] == "2d"
    assert result["raw_angle"] == 12.0
    assert result["view"] == "front"

    print("Front-view selection: PASSED")

    # ========================================================
    # TEST 2: SIDE VIEW
    # ========================================================

    print("\nTEST 2: SIDE VIEW")
    print("-" * 70)

    pipeline.reset()

    result = pipeline.process_joint(
        joint_name="left_knee",
        joint_result=joint,
        view="side",
        view_confidence=0.99
    )

    print(result)

    assert result["valid"] is True
    assert result["method"] == "3d"
    assert result["raw_angle"] == 40.0
    assert result["view"] == "side"

    print("Side-view selection: PASSED")

    # ========================================================
    # TEST 3: EXPLICIT 2D
    # ========================================================

    print("\nTEST 3: EXPLICIT 2D MODE")
    print("-" * 70)

    pipeline.reset()

    result = pipeline.process_joint(
        joint_name="left_knee",
        joint_result=joint,
        mode="2d",
        view="side",
        view_confidence=0.99
    )

    print(result)

    assert result["method"] == "2d"
    assert result["raw_angle"] == 12.0

    print("Explicit 2D mode: PASSED")

    # ========================================================
    # TEST 4: EXPLICIT 3D
    # ========================================================

    print("\nTEST 4: EXPLICIT 3D MODE")
    print("-" * 70)

    pipeline.reset()

    result = pipeline.process_joint(
        joint_name="left_knee",
        joint_result=joint,
        mode="3d",
        view="front",
        view_confidence=0.99
    )

    print(result)

    assert result["method"] == "3d"
    assert result["raw_angle"] == 40.0

    print("Explicit 3D mode: PASSED")

    # ========================================================
    # TEST 5: INTERMEDIATE VIEW
    # ========================================================

    print("\nTEST 5: INTERMEDIATE VIEW")
    print("-" * 70)

    pipeline.reset()

    result = pipeline.process_joint(
        joint_name="left_knee",
        joint_result=joint,
        view="intermediate",
        view_confidence=0.8
    )

    print(result)

    assert result["valid"] is True
    assert result["view"] == "intermediate"

    print("Intermediate-view selection: PASSED")

    # ========================================================
    # TEST 6: INVALID MEASUREMENT
    # ========================================================

    print("\nTEST 6: INVALID MEASUREMENT")
    print("-" * 70)

    invalid_joint = {
        "metric_angle": None,
        "metric_angle_2d": None,

        "valid": False,
        "valid_2d": False,

        "confidence": 0.0
    }

    pipeline.reset()

    result = pipeline.process_joint(
        joint_name="left_knee",
        joint_result=invalid_joint,
        view="front",
        view_confidence=0.99
    )

    print(result)

    assert result["valid"] is False
    assert result["angle"] is None
    assert result["filtered"] is False

    print("Invalid-measurement handling: PASSED")

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print(
        "ALL MEASUREMENT PIPELINE + VIEW "
        "INTEGRATION TESTS PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()