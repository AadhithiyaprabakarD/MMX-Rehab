"""
MMX Measurement Quality Test

Tests the MeasurementQualityChecker independently
before integrating it into ExerciseAnalyzer.

Test coverage:

    1. Valid measurement
    2. Missing measurement
    3. Non-numeric measurement
    4. NaN
    5. Infinity
    6. Angle below valid range
    7. Angle above valid range
    8. Normal frame-to-frame movement
    9. Small measurement noise
    10. Implausibly large angle jump
    11. Recovery after rejected measurement
    12. Reset
"""


from backend.mmx_kinematics.measurement_quality import (
    MeasurementQualityChecker,
)


def print_result(name, result):
    """
    Print one test result.
    """

    print(
        f"{name:<45} "
        f"valid={result['valid']} "
        f"reason={result['reason']}"
    )


def main():

    print("=" * 80)
    print("MMX MEASUREMENT QUALITY VALIDATION")
    print("=" * 80)

    checker = MeasurementQualityChecker(
        min_angle=0.0,
        max_angle=180.0,
        max_angle_change=45.0,
    )

    # ========================================================
    # 1. VALID MEASUREMENT
    # ========================================================

    result = checker.update(90.0)

    print_result(
        "Valid measurement",
        result,
    )

    assert result["valid"] is True
    assert result["angle"] == 90.0
    assert result["reason"] is None

    # ========================================================
    # 2. NORMAL MOVEMENT
    # ========================================================

    result = checker.update(100.0)

    print_result(
        "Normal frame-to-frame movement",
        result,
    )

    assert result["valid"] is True
    assert result["change"] == 10.0

    # ========================================================
    # 3. SMALL NOISE
    # ========================================================

    result = checker.update(101.5)

    print_result(
        "Small measurement noise",
        result,
    )

    assert result["valid"] is True
    assert result["change"] == 1.5

    # ========================================================
    # 4. MISSING MEASUREMENT
    # ========================================================

    result = checker.update(None)

    print_result(
        "Missing measurement",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "missing_measurement"
    )

    # Previous valid angle must remain unchanged.
    status = checker.get_status()

    assert status["previous_angle"] == 101.5

    # ========================================================
    # 5. NON-NUMERIC MEASUREMENT
    # ========================================================

    result = checker.update("invalid")

    print_result(
        "Non-numeric measurement",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "non_numeric_measurement"
    )

    # ========================================================
    # 6. NaN
    # ========================================================

    result = checker.update(float("nan"))

    print_result(
        "NaN measurement",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "non_finite_measurement"
    )

    # ========================================================
    # 7. POSITIVE INFINITY
    # ========================================================

    result = checker.update(float("inf"))

    print_result(
        "Positive infinity",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "non_finite_measurement"
    )

    # ========================================================
    # 8. NEGATIVE INFINITY
    # ========================================================

    result = checker.update(float("-inf"))

    print_result(
        "Negative infinity",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "non_finite_measurement"
    )

    # ========================================================
    # 9. ANGLE BELOW RANGE
    # ========================================================

    result = checker.update(-5.0)

    print_result(
        "Angle below valid range",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "angle_out_of_range"
    )

    # ========================================================
    # 10. ANGLE ABOVE RANGE
    # ========================================================

    result = checker.update(185.0)

    print_result(
        "Angle above valid range",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "angle_out_of_range"
    )

    # ========================================================
    # 11. LARGE ANGLE JUMP
    # ========================================================

    # Previous valid measurement is still 101.5°.
    #
    # 160 - 101.5 = 58.5°
    #
    # This exceeds max_angle_change=45°.

    result = checker.update(160.0)

    print_result(
        "Implausibly large angle jump",
        result,
    )

    assert result["valid"] is False
    assert result["reason"] == (
        "implausible_angle_change"
    )

    assert result["change"] == 58.5

    # ========================================================
    # 12. REJECTED MEASUREMENT MUST NOT UPDATE STATE
    # ========================================================

    status = checker.get_status()

    print(
        "\nPrevious valid angle after rejected "
        "measurement : "
        f"{status['previous_angle']}"
    )

    assert status["previous_angle"] == 101.5

    # ========================================================
    # 13. RECOVERY AFTER REJECTED MEASUREMENT
    # ========================================================

    result = checker.update(110.0)

    print_result(
        "Recovery after rejected measurement",
        result,
    )

    assert result["valid"] is True
    assert result["reason"] is None

    assert result["change"] == 8.5

    # ========================================================
    # 14. BOUNDARY TEST
    # ========================================================

    result = checker.update(155.0)

    print_result(
        "Exact maximum-change boundary",
        result,
    )

    # 155 - 110 = 45 exactly.
    assert result["valid"] is True
    assert result["change"] == 45.0

    # ========================================================
    # 15. RESET
    # ========================================================

    checker.reset()

    status = checker.get_status()

    print(
        "\nAfter reset:"
    )

    print(
        f"Previous angle : "
        f"{status['previous_angle']}"
    )

    assert status["previous_angle"] is None

    # ========================================================
    # 16. FIRST MEASUREMENT AFTER RESET
    # ========================================================

    result = checker.update(20.0)

    print_result(
        "First measurement after reset",
        result,
    )

    assert result["valid"] is True
    assert result["angle"] == 20.0
    assert result["change"] is None

    # ========================================================
    # FINAL VALIDATION
    # ========================================================

    print("\n" + "=" * 80)
    print("VALIDATION")
    print("=" * 80)

    print(
        "\nALL MEASUREMENT QUALITY TESTS PASSED"
    )

    print("=" * 80)


if __name__ == "__main__":
    main()