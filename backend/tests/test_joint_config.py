from backend.mmx_kinematics.joint_config import (
    JOINT_CONFIG,
    get_joint_config,
    get_all_joint_names
)


def main():

    print("=" * 80)
    print("MMX JOINT CONFIGURATION TEST")
    print("=" * 80)

    names = get_all_joint_names()

    print(
        f"\nConfigured joints: "
        f"{len(names)}"
    )

    print(
        "\n" + "-" * 80
    )

    for name in names:

        config = get_joint_config(
            name
        )

        print(
            f"{name:<20} "
            f"type={config['type']:<10} "
            f"side={config['side']:<5} "
            f"landmarks={config['landmarks']}"
        )

    # --------------------------------------------------------
    # REQUIRED REFERENCE JOINTS
    # --------------------------------------------------------

    required = [
        "left_knee",
        "right_knee",
        "left_elbow",
        "right_elbow",
        "left_hip",
        "right_hip",
        "left_shoulder",
        "right_shoulder",
        "left_ankle",
        "right_ankle"
    ]

    for joint in required:

        assert joint in JOINT_CONFIG

    # --------------------------------------------------------
    # LANDMARK VALIDATION
    # --------------------------------------------------------

    for name, config in JOINT_CONFIG.items():

        landmarks = config[
            "landmarks"
        ]

        assert len(landmarks) == 3

        for index in landmarks:

            assert (
                isinstance(index, int)
            )

            assert (
                0 <= index < 33
            )

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL JOINT CONFIGURATION TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()