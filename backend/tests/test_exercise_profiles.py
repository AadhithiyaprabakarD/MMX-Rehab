from backend.mmx_kinematics.exercise_profiles import (
    knee_flexion_3d,
    knee_extension_3d,
)


def main():

    print("=" * 80)
    print("MMX 3D EXERCISE PROFILE TEST")
    print("=" * 80)

    # ========================================================
    # TEST 1: 3D KNEE FLEXION
    # ========================================================

    print("\nTEST 1: 3D KNEE FLEXION")
    print("-" * 70)

    config = knee_flexion_3d(
        neutral_angle=40.57
    )

    print(config.to_dict())

    assert config.name == "3D Knee Flexion"
    assert config.joint_name == "left_knee"
    assert config.start_angle == 40.57
    assert config.target_angle == 110.0
    assert config.direction == "increasing"
    assert config.tolerance == 5.0
    assert config.confirmation_frames == 2

    assert (
        config.get_start_threshold()
        == 45.57
    )

    assert (
        config.get_target_threshold()
        == 105.0
    )

    print(
        "3D knee flexion profile: PASSED"
    )

    # ========================================================
    # TEST 2: 3D KNEE EXTENSION
    # ========================================================

    print("\nTEST 2: 3D KNEE EXTENSION")
    print("-" * 70)

    config = knee_extension_3d()

    print(config.to_dict())

    assert config.name == "3D Knee Extension"
    assert config.joint_name == "left_knee"
    assert config.start_angle == 110.0
    assert config.target_angle == 40.0
    assert config.direction == "decreasing"

    assert (
        config.get_start_threshold()
        == 105.0
    )

    assert (
        config.get_target_threshold()
        == 45.0
    )

    print(
        "3D knee extension profile: PASSED"
    )

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print(
        "ALL 3D EXERCISE PROFILE TESTS PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()