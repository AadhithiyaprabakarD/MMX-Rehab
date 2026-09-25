"""
MMX 3D Knee Phase Detection Diagnostic

Purpose
-------
Convert the raw 3D knee-angle trajectory into meaningful
movement phases instead of treating every small fluctuation
as a separate peak.

The diagnostic identifies:

    LOW phase
    HIGH phase
    TRANSITION phase

It is intentionally independent of the repetition detector.
"""

from pathlib import Path
import csv
import math


# ============================================================
# PATH
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "3d_knee_angle_trajectory.csv"
)


# ============================================================
# CONFIGURATION
# ============================================================

# Based on the actual trajectory observed previously.
LOW_THRESHOLD = 30.0
HIGH_THRESHOLD = 90.0

# Minimum number of consecutive valid samples required
# before declaring a phase.
MIN_PHASE_SAMPLES = 5


# ============================================================
# LOAD CSV
# ============================================================

def load_trajectory():

    if not CSV_PATH.exists():

        raise FileNotFoundError(
            f"Trajectory CSV not found:\n{CSV_PATH}"
        )

    frames = []
    angles = []

    with open(
        CSV_PATH,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        print("\nCSV columns:")
        print(reader.fieldnames)

        for row in reader:

            try:

                frame = int(
                    row["frame"]
                )

                angle = float(
                    row["angle_3d"]
                )

            except (
                KeyError,
                ValueError,
                TypeError
            ):

                continue

            if not math.isfinite(angle):

                continue

            frames.append(frame)
            angles.append(angle)

    return frames, angles


# ============================================================
# CLASSIFY ANGLE
# ============================================================

def classify_angle(angle):

    if angle <= LOW_THRESHOLD:

        return "LOW"

    if angle >= HIGH_THRESHOLD:

        return "HIGH"

    return "TRANSITION"


# ============================================================
# CREATE RAW PHASE LABELS
# ============================================================

def create_labels(angles):

    labels = []

    for angle in angles:

        labels.append(
            classify_angle(angle)
        )

    return labels


# ============================================================
# GROUP CONTIGUOUS PHASES
# ============================================================

def group_phases(
    frames,
    angles,
    labels
):

    phases = []

    if not labels:

        return phases

    current_type = labels[0]

    start_index = 0

    for i in range(
        1,
        len(labels)
    ):

        if labels[i] != current_type:

            phases.append(
                {
                    "type": current_type,
                    "start_index": start_index,
                    "end_index": i - 1
                }
            )

            current_type = labels[i]

            start_index = i

    phases.append(
        {
            "type": current_type,
            "start_index": start_index,
            "end_index": len(labels) - 1
        }
    )

    # Add measurements.
    for phase in phases:

        start = phase["start_index"]
        end = phase["end_index"]

        phase_angles = angles[
            start:end + 1
        ]

        phase_frames = frames[
            start:end + 1
        ]

        phase["start_frame"] = phase_frames[0]
        phase["end_frame"] = phase_frames[-1]

        phase["sample_count"] = len(
            phase_angles
        )

        phase["minimum_angle"] = min(
            phase_angles
        )

        phase["maximum_angle"] = max(
            phase_angles
        )

        phase["mean_angle"] = (
            sum(phase_angles)
            / len(phase_angles)
        )

    return phases


# ============================================================
# MERGE SHORT PHASES
# ============================================================

def merge_short_phases(phases):

    if len(phases) < 3:

        return phases

    changed = True

    while changed:

        changed = False

        new_phases = []

        i = 0

        while i < len(phases):

            phase = phases[i]

            if (
                phase["sample_count"]
                >= MIN_PHASE_SAMPLES
            ):

                new_phases.append(
                    phase
                )

                i += 1

                continue

            # ------------------------------------------------
            # Short phase.
            # Merge it into the neighboring phase.
            # ------------------------------------------------

            if (
                i > 0
                and i < len(phases) - 1
            ):

                previous = phases[i - 1]
                following = phases[i + 1]

                # Prefer the neighboring phase with
                # the closer mean angle.

                distance_previous = abs(
                    phase["mean_angle"]
                    - previous["mean_angle"]
                )

                distance_following = abs(
                    phase["mean_angle"]
                    - following["mean_angle"]
                )

                if (
                    distance_previous
                    <= distance_following
                ):

                    previous["end_index"] = (
                        phase["end_index"]
                    )

                    previous["end_frame"] = (
                        phase["end_frame"]
                    )

                    previous["sample_count"] = (
                        previous["end_index"]
                        - previous["start_index"]
                        + 1
                    )

                else:

                    following["start_index"] = (
                        phase["start_index"]
                    )

                    following["start_frame"] = (
                        phase["start_frame"]
                    )

                    following["sample_count"] = (
                        following["end_index"]
                        - following["start_index"]
                        + 1
                    )

                changed = True

                i += 1

                continue

            new_phases.append(
                phase
            )

            i += 1

        phases = new_phases

    # Recalculate statistics.
    for phase in phases:

        start = phase["start_index"]
        end = phase["end_index"]

        # Indices are used later against global arrays,
        # so statistics are recalculated outside this helper
        # when necessary.

    return phases


# ============================================================
# CLEAN PHASES
# ============================================================

def clean_phases(
    phases,
    frames,
    angles
):

    cleaned = []

    for phase in phases:

        start = phase["start_index"]
        end = phase["end_index"]

        phase_angles = angles[
            start:end + 1
        ]

        phase_frames = frames[
            start:end + 1
        ]

        if not phase_angles:

            continue

        phase["start_frame"] = (
            phase_frames[0]
        )

        phase["end_frame"] = (
            phase_frames[-1]
        )

        phase["sample_count"] = (
            len(phase_angles)
        )

        phase["minimum_angle"] = (
            min(phase_angles)
        )

        phase["maximum_angle"] = (
            max(phase_angles)
        )

        phase["mean_angle"] = (
            sum(phase_angles)
            / len(phase_angles)
        )

        cleaned.append(
            phase
        )

    return cleaned


# ============================================================
# FIND LOW-HIGH-LOW / HIGH-LOW-HIGH
# ============================================================

def find_cycles(phases):

    cycles = []

    if len(phases) < 3:

        return cycles

    for i in range(
        len(phases) - 2
    ):

        first = phases[i]
        second = phases[i + 1]
        third = phases[i + 2]

        # ----------------------------------------------------
        # LOW -> HIGH -> LOW
        # ----------------------------------------------------

        if (
            first["type"] == "LOW"
            and second["type"] == "HIGH"
            and third["type"] == "LOW"
        ):

            movement_up = (
                second["maximum_angle"]
                - first["minimum_angle"]
            )

            movement_down = (
                second["maximum_angle"]
                - third["minimum_angle"]
            )

            cycle_rom = min(
                movement_up,
                movement_down
            )

            cycles.append(
                {
                    "direction": "increasing",
                    "start": first,
                    "target": second,
                    "return": third,
                    "rom": cycle_rom
                }
            )

        # ----------------------------------------------------
        # HIGH -> LOW -> HIGH
        # ----------------------------------------------------

        elif (
            first["type"] == "HIGH"
            and second["type"] == "LOW"
            and third["type"] == "HIGH"
        ):

            movement_down = (
                first["maximum_angle"]
                - second["minimum_angle"]
            )

            movement_up = (
                third["maximum_angle"]
                - second["minimum_angle"]
            )

            cycle_rom = min(
                movement_down,
                movement_up
            )

            cycles.append(
                {
                    "direction": "decreasing",
                    "start": first,
                    "target": second,
                    "return": third,
                    "rom": cycle_rom
                }
            )

    return cycles


# ============================================================
# PRINT PHASES
# ============================================================

def print_phases(phases):

    print("\n" + "=" * 80)
    print("DETECTED MOVEMENT PHASES")
    print("=" * 80)

    if not phases:

        print(
            "\nNo movement phases detected."
        )

        return

    for index, phase in enumerate(
        phases,
        start=1
    ):

        print(
            f"\nPhase {index}"
        )

        print(
            f"Type          : "
            f"{phase['type']}"
        )

        print(
            f"Frames        : "
            f"{phase['start_frame']} "
            f"-> "
            f"{phase['end_frame']}"
        )

        print(
            f"Samples       : "
            f"{phase['sample_count']}"
        )

        print(
            f"Minimum angle : "
            f"{phase['minimum_angle']:.2f}°"
        )

        print(
            f"Maximum angle : "
            f"{phase['maximum_angle']:.2f}°"
        )

        print(
            f"Mean angle    : "
            f"{phase['mean_angle']:.2f}°"
        )


# ============================================================
# PRINT CYCLES
# ============================================================

def print_cycles(cycles):

    print("\n" + "=" * 80)
    print("COMPLETE MOVEMENT CYCLES")
    print("=" * 80)

    if not cycles:

        print(
            "\nNo complete movement cycle detected."
        )

        return

    print(
        f"\nDetected cycles: "
        f"{len(cycles)}"
    )

    for index, cycle in enumerate(
        cycles,
        start=1
    ):

        start = cycle["start"]
        target = cycle["target"]
        return_phase = cycle["return"]

        print(
            f"\nCycle {index}"
        )

        print(
            f"Direction : "
            f"{cycle['direction']}"
        )

        print(
            f"START     : "
            f"{start['start_frame']}"
            f" -> "
            f"{start['end_frame']}"
        )

        print(
            f"TARGET    : "
            f"{target['start_frame']}"
            f" -> "
            f"{target['end_frame']}"
        )

        print(
            f"RETURN    : "
            f"{return_phase['start_frame']}"
            f" -> "
            f"{return_phase['end_frame']}"
        )

        print(
            f"Cycle ROM : "
            f"{cycle['rom']:.2f}°"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX 3D KNEE PHASE DETECTION")
    print("=" * 80)

    print(
        f"\nCSV:"
    )

    print(CSV_PATH)

    # --------------------------------------------------------
    # LOAD
    # --------------------------------------------------------

    frames, angles = load_trajectory()

    if not angles:

        raise RuntimeError(
            "No valid 3D angle data found."
        )

    print(
        f"\nValid trajectory frames : "
        f"{len(frames)}"
    )

    print(
        f"Low threshold           : "
        f"{LOW_THRESHOLD:.2f}°"
    )

    print(
        f"High threshold          : "
        f"{HIGH_THRESHOLD:.2f}°"
    )

    # --------------------------------------------------------
    # LABEL
    # --------------------------------------------------------

    labels = create_labels(
        angles
    )

    # --------------------------------------------------------
    # GROUP
    # --------------------------------------------------------

    phases = group_phases(
        frames,
        angles,
        labels
    )

    # --------------------------------------------------------
    # CLEAN SHORT PHASES
    # --------------------------------------------------------

    phases = merge_short_phases(
        phases
    )

    phases = clean_phases(
        phases,
        frames,
        angles
    )

    # --------------------------------------------------------
    # PRINT PHASES
    # --------------------------------------------------------

    print_phases(
        phases
    )

    # --------------------------------------------------------
    # FIND CYCLES
    # --------------------------------------------------------

    cycles = find_cycles(
        phases
    )

    print_cycles(
        cycles
    )

    # --------------------------------------------------------
    # INTERPRETATION
    # --------------------------------------------------------

    print("\n" + "=" * 80)
    print("DIAGNOSTIC INTERPRETATION")
    print("=" * 80)

    if cycles:

        first = cycles[0]

        print(
            "\nA complete movement pattern was detected."
        )

        print(
            "\nRecommended starting configuration:"
        )

        print(
            f"\nDirection : "
            f"{first['direction']}"
        )

        print(
            f"START region : "
            f"{first['start']['minimum_angle']:.2f}° "
            f"to "
            f"{first['start']['maximum_angle']:.2f}°"
        )

        print(
            f"TARGET region: "
            f"{first['target']['minimum_angle']:.2f}° "
            f"to "
            f"{first['target']['maximum_angle']:.2f}°"
        )

        print(
            f"RETURN region: "
            f"{first['return']['minimum_angle']:.2f}° "
            f"to "
            f"{first['return']['maximum_angle']:.2f}°"
        )

        print(
            f"\nApproximate cycle ROM: "
            f"{first['rom']:.2f}°"
        )

    else:

        print(
            "\nNo complete LOW-HIGH-LOW or "
            "HIGH-LOW-HIGH pattern was detected."
        )

        print(
            "\nThis does NOT mean the 3D system is broken."
        )

        print(
            "It means the current video trajectory "
            "does not contain three clearly separated "
            "LOW/HIGH phases using the current thresholds."
        )

    print("\n" + "=" * 80)
    print(
        "3D KNEE PHASE DETECTION COMPLETED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()