from backend.mmx_kinematics.session_manager import (
    SessionManager
)


def main():

    print("=" * 80)
    print("MMX SESSION MANAGER TEST")
    print("=" * 80)

    session = SessionManager(
        exercise_name="Knee Flexion",
        joint_name="left_knee"
    )

    # ========================================================
    # TEST 1: INITIAL STATE
    # ========================================================

    print("\nTEST 1: INITIAL STATE")
    print("-" * 70)

    status = session.get_status()

    print(status)

    assert status["active"] is False
    assert status["exercise"] == "Knee Flexion"
    assert status["joint"] == "left_knee"
    assert status["repetitions"] == 0
    assert status["rom"] == 0.0

    # ========================================================
    # TEST 2: START SESSION
    # ========================================================

    print("\nTEST 2: START SESSION")
    print("-" * 70)

    result = session.start()

    print(result)

    assert result["active"] is True

    # ========================================================
    # TEST 3: UPDATE SESSION
    # ========================================================

    print("\nTEST 3: UPDATE SESSION")
    print("-" * 70)

    result = session.update(
        repetitions=3,
        rom=75.0,
        target_reached=True,
        feedback="Good range of motion."
    )

    print(result)

    assert result["repetitions"] == 3
    assert result["rom"] == 75.0
    assert result["target_reached"] is True
    assert result["feedback"] == (
        "Good range of motion."
    )

    # ========================================================
    # TEST 4: END SESSION
    # ========================================================

    print("\nTEST 4: END SESSION")
    print("-" * 70)

    result = session.end()

    print(result)

    assert result["active"] is False
    assert result["repetitions"] == 3
    assert result["rom"] == 75.0

    # ========================================================
    # TEST 5: RESET
    # ========================================================

    print("\nTEST 5: RESET")
    print("-" * 70)

    session.reset()

    status = session.get_status()

    print(status)

    assert status["active"] is False
    assert status["repetitions"] == 0
    assert status["rom"] == 0.0
    assert status["target_reached"] is False
    assert status["feedback"] is None

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("ALL SESSION MANAGER TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()