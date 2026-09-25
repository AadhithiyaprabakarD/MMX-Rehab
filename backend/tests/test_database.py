from backend.mmx_kinematics.database import Database


def main():

    print("=" * 80)
    print("MMX DATABASE TEST")
    print("=" * 80)

    db = Database(":memory:")

    # ========================================================
    # TEST 1: DATABASE INITIALIZATION
    # ========================================================

    print("\nTEST 1: DATABASE INITIALIZATION")
    print("-" * 70)

    db.initialize()

    print("Database initialized successfully.")

    # ========================================================
    # TEST 2: SAVE SESSION
    # ========================================================

    print("\nTEST 2: SAVE SESSION")
    print("-" * 70)

    session = {
        "exercise": "Knee Flexion",
        "joint": "left_knee",
        "start_time": "2026-08-28T18:00:00",
        "end_time": "2026-08-28T18:05:00",
        "duration_seconds": 300.0,
        "repetitions": 10,
        "rom": 78.0,
        "target_reached": True,
        "feedback": "Good range of motion."
    }

    session_id = db.save_session(session)

    print(
        f"Saved session ID: {session_id}"
    )

    assert session_id is not None
    assert session_id > 0

    # ========================================================
    # TEST 3: RETRIEVE SESSION
    # ========================================================

    print("\nTEST 3: RETRIEVE SESSION")
    print("-" * 70)

    result = db.get_session(
        session_id
    )

    print(result)

    assert result is not None
    assert result["exercise"] == "Knee Flexion"
    assert result["joint"] == "left_knee"
    assert result["repetitions"] == 10
    assert result["rom"] == 78.0
    assert result["target_reached"] is True

    # ========================================================
    # TEST 4: GET ALL SESSIONS
    # ========================================================

    print("\nTEST 4: GET ALL SESSIONS")
    print("-" * 70)

    sessions = db.get_sessions()

    print(
        f"Sessions stored: {len(sessions)}"
    )

    assert len(sessions) == 1

    # ========================================================
    # TEST 5: DELETE SESSION
    # ========================================================

    print("\nTEST 5: DELETE SESSION")
    print("-" * 70)

    deleted = db.delete_session(
        session_id
    )

    print(
        f"Deleted: {deleted}"
    )

    assert deleted is True

    assert (
        db.get_session(session_id)
        is None
    )

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("ALL DATABASE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()