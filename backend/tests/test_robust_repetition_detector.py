"""
Unit tests for RobustRepetitionDetector.

Run with:

    python -m backend.tests.test_robust_repetition_detector

Covers:

    A. Increasing exercise, complete repetition
    B. Decreasing exercise, complete repetition
    C. Target held for many frames -> exactly one rep
    D. Start position held -> zero reps
    E. Partial movement (never reaches target) -> zero reps
    F. Invalid None frames -> no false rep
    G. Noisy threshold crossings -> no double count
    H. reset() -> state and repetition count reset
"""

from backend.mmx_kinematics.robust_repetition_detector import (
    RobustRepetitionDetector,
)


# ============================================================
# HELPERS
# ============================================================

def knee_detector():
    """Left knee flexion: 5 -> 90, increasing."""

    return RobustRepetitionDetector(
        start_angle=5.0,
        target_angle=90.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="increasing",
    )


def elbow_detector():
    """Left/right elbow flexion: 160 -> 60, decreasing."""

    return RobustRepetitionDetector(
        start_angle=160.0,
        target_angle=60.0,
        tolerance=5.0,
        confirmation_frames=2,
        direction="decreasing",
    )


def feed(detector, angles):
    status = detector.get_status()

    for angle in angles:
        status = detector.update(angle)

    return status


# ============================================================
# A. INCREASING COMPLETE REPETITION
# ============================================================

def test_increasing_complete_repetition():

    detector = knee_detector()

    states = []

    for angle in [
        3.0,                      # START
        20.0, 45.0, 70.0,         # MOVING
        88.0, 92.0,               # TARGET_REACHED
        70.0, 40.0, 15.0,         # RETURNING
        6.0, 4.0,                 # back at START -> rep
    ]:
        states.append(
            detector.update(angle)["state"]
        )

    assert detector.repetitions == 1, detector.repetitions

    assert "MOVING" in states
    assert "TARGET_REACHED" in states
    assert states[-1] == "START"

    print("A. increasing complete repetition      OK")


# ============================================================
# B. DECREASING COMPLETE REPETITION
# ============================================================

def test_decreasing_complete_repetition():

    detector = elbow_detector()

    status = feed(
        detector,
        [
            162.0,
            140.0, 110.0, 80.0,
            62.0, 58.0,
            90.0, 120.0, 150.0,
            159.0, 161.0,
        ],
    )

    assert status["repetitions"] == 1, status
    assert status["state"] == "START"

    print("B. decreasing complete repetition      OK")


# ============================================================
# C. TARGET HELD FOR MANY FRAMES -> ONE REP
# ============================================================

def test_target_held_counts_once():

    detector = knee_detector()

    status = feed(
        detector,
        [4.0, 40.0]
        + [91.0] * 30            # long hold at target
        + [50.0, 20.0, 6.0, 4.0],
    )

    assert status["repetitions"] == 1, status

    print("C. long target hold -> exactly one rep OK")


# ============================================================
# D. START POSITION HELD -> ZERO REPS
# ============================================================

def test_start_hold_counts_nothing():

    detector = knee_detector()

    status = feed(detector, [4.0] * 50)

    assert status["repetitions"] == 0, status
    assert status["state"] == "START"

    print("D. start hold -> zero reps             OK")


# ============================================================
# E. PARTIAL MOVEMENT -> ZERO REPS
# ============================================================

def test_partial_movement_counts_nothing():

    detector = knee_detector()

    status = feed(
        detector,
        [
            4.0,
            20.0, 40.0, 60.0, 70.0,   # never reaches 85
            50.0, 20.0, 4.0, 3.0,
        ],
    )

    assert status["repetitions"] == 0, status
    assert status["target_reached"] is False

    print("E. partial movement -> zero reps       OK")


# ============================================================
# F. INVALID (None) FRAMES -> NO FALSE REP
# ============================================================

def test_invalid_frames_do_not_create_reps():

    detector = knee_detector()

    # Dropouts only.
    status = feed(detector, [None] * 20)

    assert status["repetitions"] == 0, status
    assert status["state"] == "START"

    # Dropouts scattered through a genuine repetition:
    # the rep must still be counted exactly once, and the
    # dropouts must not reset progress.
    detector.reset()

    status = feed(
        detector,
        [
            4.0,
            None,
            40.0,
            None, None,
            88.0, 92.0,
            None,
            50.0,
            None,
            6.0, 4.0,
        ],
    )

    assert status["repetitions"] == 1, status

    print("F. None frames -> no false rep         OK")


# ============================================================
# G. NOISY THRESHOLD CROSSINGS -> NO DOUBLE COUNT
# ============================================================

def test_noise_does_not_double_count():

    detector = knee_detector()

    status = feed(
        detector,
        [
            4.0,
            40.0,
            # oscillate around the target threshold (85)
            86.0, 84.0, 87.0, 83.0, 88.0, 86.0, 84.0, 91.0,
            50.0,
            # oscillate around the start threshold (10)
            11.0, 9.0, 12.0, 8.0, 11.0, 9.0, 4.0, 6.0,
        ],
    )

    assert status["repetitions"] == 1, status

    print("G. noisy thresholds -> no double count OK")


# ============================================================
# H. RESET
# ============================================================

def test_reset():

    detector = knee_detector()

    feed(
        detector,
        [4.0, 40.0, 88.0, 92.0, 50.0, 6.0, 4.0],
    )

    assert detector.repetitions == 1

    detector.reset()

    status = detector.get_status()

    assert status["repetitions"] == 0, status
    assert status["state"] == "START"
    assert status["phase"] == "WAIT_START"
    assert status["target_reached"] is False
    assert status["last_angle"] is None
    assert status["minimum_angle"] is None
    assert status["maximum_angle"] is None

    print("H. reset()                             OK")


# ============================================================
# EXTRA: MULTIPLE REPS + CONFIGURED DEFINITIONS
# ============================================================

def test_three_repetitions():

    detector = knee_detector()

    one_rep = [
        4.0,
        30.0, 60.0,
        88.0, 92.0,
        60.0, 30.0,
        6.0, 4.0,
    ]

    status = feed(detector, one_rep * 3)

    assert status["repetitions"] == 3, status

    print("   three consecutive repetitions       OK")


def test_shoulder_raise_definition():

    from backend.mmx_kinematics.exercise_definitions import (
        get_exercise_definition,
    )

    definition = get_exercise_definition("shoulder_raise")

    detector = RobustRepetitionDetector(
        start_angle=definition.start_angle,
        target_angle=definition.target_angle,
        tolerance=definition.tolerance,
        confirmation_frames=(
            definition.confirmation_frames
        ),
        direction=definition.direction,
    )

    status = feed(
        detector,
        [
            19.0,
            40.0, 65.0,
            88.0, 92.0,
            60.0, 35.0,
            21.0, 19.0,
        ],
    )

    assert status["repetitions"] == 1, status

    print("   shoulder raise definition           OK")


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 62)
    print("ROBUST REPETITION DETECTOR TESTS")
    print("=" * 62)

    test_increasing_complete_repetition()
    test_decreasing_complete_repetition()
    test_target_held_counts_once()
    test_start_hold_counts_nothing()
    test_partial_movement_counts_nothing()
    test_invalid_frames_do_not_create_reps()
    test_noise_does_not_double_count()
    test_reset()
    test_three_repetitions()
    test_shoulder_raise_definition()

    print("=" * 62)
    print("ALL REPETITION DETECTOR TESTS PASSED")
    print("=" * 62)


if __name__ == "__main__":
    main()
