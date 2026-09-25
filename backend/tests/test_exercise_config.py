from backend.mmx_kinematics.exercise_config import (
    ExerciseConfig,
)


def main():

    print("=" * 80)
    print("MMX EXERCISE CONFIGURATION TEST")
    print("=" * 80)

    # ========================================================
    # TEST 1: INCREASING EXERCISE
    # ========================================================

    print("\nTEST 1: INCREASING EXERCISE")
    print("-" * 70)

    config = ExerciseConfig(
        name="Knee Extension",
        joint_name="left_knee",
        start_angle=0.0,
        target_angle=80.0,
        direction="increasing",
        tolerance=5.0,
        confirmation_frames=2,
    )

    print(config.to_dict())

    assert config.name == "Knee Extension"
    assert config.joint_name == "left_knee"
    assert config.start_angle == 0.0
    assert config.target_angle == 80.0
    assert config.direction == "increasing"
    assert config.get_start_threshold() == 5.0
    assert config.get_target_threshold() == 75.0

    print("Increasing configuration: PASSED")

    # ========================================================
    # TEST 2: DECREASING EXERCISE
    # ========================================================

    print("\nTEST 2: DECREASING EXERCISE")
    print("-" * 70)

    config = ExerciseConfig(
        name="Knee Flexion",
        joint_name="left_knee",
        start_angle=175.0,
        target_angle=95.0,
        direction="decreasing",
        tolerance=5.0,
        confirmation_frames=2,
    )

    print(config.to_dict())

    assert config.name == "Knee Flexion"
    assert config.joint_name == "left_knee"
    assert config.start_angle == 175.0
    assert config.target_angle == 95.0
    assert config.direction == "decreasing"
    assert config.get_start_threshold() == 170.0
    assert config.get_target_threshold() == 100.0

    print("Decreasing configuration: PASSED")

    # ========================================================
    # TEST 3: DICTIONARY OUTPUT
    # ========================================================

    print("\nTEST 3: DICTIONARY OUTPUT")
    print("-" * 70)

    data = config.to_dict()

    assert isinstance(data, dict)

    required_keys = {
        "name",
        "joint_name",
        "start_angle",
        "target_angle",
        "direction",
        "tolerance",
        "confirmation_frames",
        "start_threshold",
        "target_threshold",
    }

    assert required_keys.issubset(
        data.keys()
    )

    print("Dictionary representation: PASSED")

    # ========================================================
    # TEST 4: INVALID DIRECTION
    # ========================================================

    print("\nTEST 4: INVALID DIRECTION")
    print("-" * 70)

    try:
        ExerciseConfig(
            name="Invalid Exercise",
            joint_name="left_knee",
            start_angle=0.0,
            target_angle=80.0,
            direction="sideways",
        )

        raise AssertionError(
            "Invalid direction was accepted"
        )

    except ValueError:
        print("Invalid direction protection: PASSED")

    # ========================================================
    # TEST 5: INVALID TOLERANCE
    # ========================================================

    print("\nTEST 5: INVALID TOLERANCE")
    print("-" * 70)

    try:
        ExerciseConfig(
            name="Invalid Exercise",
            joint_name="left_knee",
            start_angle=0.0,
            target_angle=80.0,
            tolerance=-1.0,
        )

        raise AssertionError(
            "Negative tolerance was accepted"
        )

    except ValueError:
        print("Invalid tolerance protection: PASSED")

    # ========================================================
    # TEST 6: INVALID CONFIRMATION FRAMES
    # ========================================================

    print("\nTEST 6: INVALID CONFIRMATION FRAMES")
    print("-" * 70)

    try:
        ExerciseConfig(
            name="Invalid Exercise",
            joint_name="left_knee",
            start_angle=0.0,
            target_angle=80.0,
            confirmation_frames=0,
        )

        raise AssertionError(
            "Invalid confirmation frames were accepted"
        )

    except ValueError:
        print(
            "Invalid confirmation-frame protection: PASSED"
        )

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("ALL EXERCISE CONFIGURATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()