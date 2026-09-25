from backend.mmx_kinematics.exercise_analyzer import (
    ExerciseAnalyzer
)

from backend.mmx_kinematics.exercise_feedback import (
    ExerciseFeedback
)

from backend.mmx_kinematics.session_manager import (
    SessionManager
)

from backend.mmx_kinematics.database import (
    Database
)


def main():

    print("=" * 80)
    print("MMX END-TO-END REHABILITATION SESSION TEST")
    print("=" * 80)

    # ========================================================
    # CONFIGURATION
    # ========================================================

    exercise_name = "Knee Flexion"
    joint_name = "left_knee"

    target_angle = 95.0
    tolerance = 5.0

    # ========================================================
    # CREATE COMPONENTS
    # ========================================================

    analyzer = ExerciseAnalyzer(
        joint_name=joint_name,
        start_angle=175.0,
        target_angle=target_angle,
        ema_alpha=1.0,
        tolerance=tolerance,
        confirmation_frames=2
    )

    feedback = ExerciseFeedback(
        target_angle=target_angle,
        tolerance=tolerance
    )

    session = SessionManager(
        exercise_name=exercise_name,
        joint_name=joint_name
    )

    db = Database(":memory:")

    # ========================================================
    # TEST 1: DATABASE
    # ========================================================

    print("\nTEST 1: DATABASE INITIALIZATION")
    print("-" * 70)

    db.initialize()

    print("Database initialized successfully.")

    # ========================================================
    # TEST 2: EXERCISE CALIBRATION
    # ========================================================

    print("\nTEST 2: EXERCISE CALIBRATION")
    print("-" * 70)

    calibrated = analyzer.calibrate(
        175.0
    )

    print(
        f"Calibrated: {calibrated}"
    )

    assert calibrated is True

    # ========================================================
    # TEST 3: START SESSION
    # ========================================================

    print("\nTEST 3: START SESSION")
    print("-" * 70)

    started = session.start()

    print(
        f"Session active: {started['active']}"
    )

    assert started["active"] is True

    # ========================================================
    # TEST 4: EXERCISE STREAM
    # ========================================================

    print("\nTEST 4: EXERCISE STREAM")
    print("-" * 70)

    angles = [
        175.0,
        160.0,
        140.0,
        120.0,
        99.0,
        98.0,
        110.0,
        130.0,
        150.0,
        174.0,
        175.0,

        160.0,
        140.0,
        120.0,
        99.0,
        98.0,
        115.0,
        135.0,
        155.0,
        174.0,
        175.0
    ]

    latest_analysis = None

    for angle in angles:

        latest_analysis = analyzer.update(
            angle
        )

        print(
            f"Angle: {angle:7.2f}° | "
            f"ROM: {latest_analysis['rom']:7.2f}° | "
            f"Reps: {latest_analysis['repetitions']} | "
            f"State: {latest_analysis['state']}"
        )

    assert latest_analysis is not None

    # ========================================================
    # TEST 5: EXERCISE ANALYSIS
    # ========================================================

    print("\nTEST 5: EXERCISE ANALYSIS")
    print("-" * 70)

    repetitions = latest_analysis[
        "repetitions"
    ]

    rom = latest_analysis[
        "rom"
    ]

    print(
        f"Repetitions: {repetitions}"
    )

    print(
        f"ROM        : {rom:.2f}°"
    )

    assert repetitions == 2
    assert rom == 77.0

    # ========================================================
    # TEST 6: EXERCISE FEEDBACK
    # ========================================================

    print("\nTEST 6: EXERCISE FEEDBACK")
    print("-" * 70)

    feedback_result = feedback.evaluate(
        minimum_angle=98.0,
        maximum_angle=175.0,
        repetitions=repetitions
    )

    print(
        f"Target reached: "
        f"{feedback_result['target_reached']}"
    )

    print(
        f"ROM adequate: "
        f"{feedback_result['rom_adequate']}"
    )

    print(
        f"Feedback: "
        f"{feedback_result['feedback']}"
    )

    assert (
        feedback_result["target_reached"]
        is True
    )

    assert (
        feedback_result["rom_adequate"]
        is True
    )

    # ========================================================
    # TEST 7: UPDATE SESSION
    # ========================================================

    print("\nTEST 7: UPDATE SESSION")
    print("-" * 70)

    session.update(
        repetitions=repetitions,
        rom=rom,
        target_reached=(
            feedback_result[
                "target_reached"
            ]
        ),
        feedback=(
            feedback_result[
                "feedback"
            ]
        )
    )

    session_status = session.get_status()

    print(
        f"Repetitions: "
        f"{session_status['repetitions']}"
    )

    print(
        f"ROM        : "
        f"{session_status['rom']:.2f}°"
    )

    print(
        f"Target     : "
        f"{session_status['target_reached']}"
    )

    assert session_status[
        "repetitions"
    ] == 2

    assert session_status[
        "rom"
    ] == 77.0

    # ========================================================
    # TEST 8: END SESSION
    # ========================================================

    print("\nTEST 8: END SESSION")
    print("-" * 70)

    final_session = session.end()

    print(
        f"Session active: "
        f"{final_session['active']}"
    )

    assert (
        final_session["active"]
        is False
    )

    # ========================================================
    # TEST 9: SAVE TO DATABASE
    # ========================================================

    print("\nTEST 9: SAVE SESSION TO DATABASE")
    print("-" * 70)

    session_id = db.save_session(
        final_session
    )

    print(
        f"Saved session ID: {session_id}"
    )

    assert session_id > 0

    # ========================================================
    # TEST 10: RETRIEVE FROM DATABASE
    # ========================================================

    print("\nTEST 10: RETRIEVE STORED SESSION")
    print("-" * 70)

    stored = db.get_session(
        session_id
    )

    print(stored)

    assert stored is not None

    assert stored[
        "exercise"
    ] == "Knee Flexion"

    assert stored[
        "joint"
    ] == "left_knee"

    assert stored[
        "repetitions"
    ] == 2

    assert stored[
        "rom"
    ] == 77.0

    assert stored[
        "target_reached"
    ] is True

    # ========================================================
    # CLEANUP
    # ========================================================

    db.close()

    # ========================================================
    # COMPLETE
    # ========================================================

    print("\n" + "=" * 80)
    print("END-TO-END REHABILITATION SESSION TEST PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()