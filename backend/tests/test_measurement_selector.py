from backend.mmx_kinematics.measurement_selector import (
    MeasurementSelector
)


def print_result(title, result):

    print("\n" + title)
    print("-" * 70)
    print(result)


def main():

    print("=" * 80)
    print("MMX MEASUREMENT SELECTOR TEST")
    print("=" * 80)

    selector = MeasurementSelector(
        default_mode="auto"
    )

    joint = {
        "metric_angle": 40.0,
        "metric_angle_2d": 12.0,
        "valid": True,
        "valid_2d": True,
        "confidence": 0.95
    }

    # ========================================================
    # TEST 1: EXPLICIT 2D
    # ========================================================

    result = selector.select(
        joint,
        mode="2d"
    )

    print_result(
        "TEST 1: EXPLICIT 2D",
        result
    )

    assert result["method"] == "2d"
    assert result["angle"] == 12.0

    # ========================================================
    # TEST 2: EXPLICIT 3D
    # ========================================================

    result = selector.select(
        joint,
        mode="3d"
    )

    print_result(
        "TEST 2: EXPLICIT 3D",
        result
    )

    assert result["method"] == "3d"
    assert result["angle"] == 40.0

    # ========================================================
    # TEST 3: AUTO FRONT
    # ========================================================

    result = selector.select(
        joint,
        mode="auto",
        view="front",
        view_confidence=0.99
    )

    print_result(
        "TEST 3: AUTO FRONT VIEW",
        result
    )

    assert result["method"] == "2d"
    assert result["angle"] == 12.0

    # ========================================================
    # TEST 4: AUTO SIDE
    # ========================================================

    result = selector.select(
        joint,
        mode="auto",
        view="side",
        view_confidence=0.99
    )

    print_result(
        "TEST 4: AUTO SIDE VIEW",
        result
    )

    assert result["method"] == "3d"
    assert result["angle"] == 40.0

    # ========================================================
    # TEST 5: AUTO INTERMEDIATE
    # ========================================================

    result = selector.select(
        joint,
        mode="auto",
        view="intermediate",
        view_confidence=0.8
    )

    print_result(
        "TEST 5: AUTO INTERMEDIATE VIEW",
        result
    )

    assert result["valid"] is True

    # ========================================================
    # TEST 6: 2D FALLBACK
    # ========================================================

    joint_2d_only = {
        "metric_angle": 40.0,
        "metric_angle_2d": 12.0,
        "valid": False,
        "valid_2d": True,
        "confidence": 0.95
    }

    result = selector.select(
        joint_2d_only,
        mode="auto",
        view="side",
        view_confidence=0.99
    )

    print_result(
        "TEST 6: 2D FALLBACK",
        result
    )

    assert result["method"] == "2d"
    assert result["valid"] is True

    # ========================================================
    # TEST 7: 3D FALLBACK
    # ========================================================

    joint_3d_only = {
        "metric_angle": 40.0,
        "metric_angle_2d": 12.0,
        "valid": True,
        "valid_2d": False,
        "confidence": 0.95
    }

    result = selector.select(
        joint_3d_only,
        mode="auto",
        view="front",
        view_confidence=0.99
    )

    print_result(
        "TEST 7: 3D FALLBACK",
        result
    )

    assert result["method"] == "3d"
    assert result["valid"] is True

    # ========================================================
    # TEST 8: NOTHING AVAILABLE
    # ========================================================

    empty_joint = {
        "valid": False,
        "valid_2d": False,
        "confidence": 0.0
    }

    result = selector.select(
        empty_joint,
        mode="auto",
        view="front",
        view_confidence=0.99
    )

    print_result(
        "TEST 8: NO VALID MEASUREMENT",
        result
    )

    assert result["valid"] is False
    assert result["angle"] is None

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("ALL MEASUREMENT SELECTOR TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()