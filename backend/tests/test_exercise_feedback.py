from backend.mmx_kinematics.exercise_feedback import (
    ExerciseFeedback
)


def main():

    print("=" * 80)
    print("MMX EXERCISE FEEDBACK TEST")
    print("=" * 80)

    feedback = ExerciseFeedback(
        target_angle=95.0,
        tolerance=5.0
    )

    # ========================================================
    # TEST 1: TARGET ACHIEVED
    # ========================================================

    print("\nTEST 1: TARGET ACHIEVED")
    print("-" * 70)

    result = feedback.evaluate(
        minimum_angle=98.0,
        maximum_angle=175.0,
        repetitions=2
    )

    print(result)

    assert result["target_reached"] is True
    assert result["rom_adequate"] is True

    # ========================================================
    # TEST 2: TARGET NOT ACHIEVED
    # ========================================================

    print("\nTEST 2: TARGET NOT ACHIEVED")
    print("-" * 70)

    result = feedback.evaluate(
        minimum_angle=120.0,
        maximum_angle=175.0,
        repetitions=2
    )

    print(result)

    assert result["target_reached"] is False
    assert result["rom_adequate"] is False

    # ========================================================
    # TEST 3: NO REPETITIONS
    # ========================================================

    print("\nTEST 3: NO REPETITIONS")
    print("-" * 70)

    result = feedback.evaluate(
        minimum_angle=None,
        maximum_angle=None,
        repetitions=0
    )

    print(result)

    assert result["target_reached"] is False
    assert result["rom_adequate"] is False

    # ========================================================
    # TEST 4: FEEDBACK MESSAGE
    # ========================================================

    print("\nTEST 4: FEEDBACK MESSAGE")
    print("-" * 70)

    result = feedback.evaluate(
        minimum_angle=120.0,
        maximum_angle=175.0,
        repetitions=1
    )

    print(
        f"Feedback: {result['feedback']}"
    )

    assert isinstance(
        result["feedback"],
        str
    )

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("ALL EXERCISE FEEDBACK TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()