from backend.mmx_kinematics.session_manager import (
    SessionManager
)

from backend.mmx_kinematics.database import (
    Database
)


def main():

    print("=" * 80)
    print("MMX SESSION + DATABASE INTEGRATION TEST")
    print("=" * 80)

    # ========================================================
    # CREATE DATABASE
    # ========================================================

    print("\nTEST 1: DATABASE INITIALIZATION")
    print("-" * 70)

    db = Database(":memory:")
    db.initialize()

    print("Database initialized successfully.")

    # ========================================================
    # CREATE SESSION
    # ========================================================

    print("\nTEST 2: CREATE SESSION")
    print("-" * 70)

    session = SessionManager(
        exercise_name="Knee Flexion",
        joint_name="left_knee"
    )

    result = session.start()

    print(
        f"Session active: {result['active']}"
    )

    assert result["active"] is True

    # ========================================================
    # UPDATE SESSION
    # ========================================================

    print("\nTEST 3: UPDATE SESSION")
    print("-" * 70)

    session.update(
        repetitions=10,
        rom=78.0,
        target_reached=True,
        feedback="Good range of motion."
    )

    status = session.get_status()

    print(
        f"Repetitions    : {status['repetitions']}"
    )

    print(
        f"ROM            : {status['rom']:.2f}°"
    )

    print(
        f"Target reached : {status['target_reached']}"
    )

    print(
        f"Feedback       : {status['feedback']}"
    )

    assert status["repetitions"] == 10
    assert status["rom"] == 78.0
    assert status["target_reached"] is True

    # ========================================================
    # END SESSION
    # ========================================================

    print("\nTEST 4: END SESSION")
    print("-" * 70)

    final_session = session.end()

    print(
        f"Session active: {final_session['active']}"
    )

    assert final_session["active"] is False

    # ========================================================
    # SAVE SESSION TO DATABASE
    # ========================================================

    print("\nTEST 5: SAVE SESSION TO DATABASE")
    print("-" * 70)

    session_id = db.save_session(
        final_session
    )

    print(
        f"Saved session ID: {session_id}"
    )

    assert session_id is not None
    assert session_id > 0

    # ========================================================
    # RETRIEVE SESSION
    # ========================================================

    print("\nTEST 6: RETRIEVE SESSION FROM DATABASE")
    print("-" * 70)

    stored_session = db.get_session(
        session_id
    )

    print(stored_session)

    assert stored_session is not None

    assert (
        stored_session["exercise"]
        == "Knee Flexion"
    )

    assert (
        stored_session["joint"]
        == "left_knee"
    )

    assert (
        stored_session["repetitions"]
        == 10
    )

    assert (
        stored_session["rom"]
        == 78.0
    )

    assert (
        stored_session["target_reached"]
        is True
    )

    # ========================================================
    # GET ALL SESSIONS
    # ========================================================

    print("\nTEST 7: GET ALL SESSIONS")
    print("-" * 70)

    sessions = db.get_sessions()

    print(
        f"Total stored sessions: {len(sessions)}"
    )

    assert len(sessions) == 1

    # ========================================================
    # COMPLETE
    # ========================================================

    db.close()

    print("\n" + "=" * 80)
    print("SESSION + DATABASE INTEGRATION TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()