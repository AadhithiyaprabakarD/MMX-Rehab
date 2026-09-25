"""
MMX 3D Knee Cycle Detection Diagnostic

Analyzes the recorded 3D knee-angle trajectory and detects
complete movement cycles.

Expected CSV format:

    frame,angle_3d

A complete cycle is:

    LOW -> HIGH -> LOW

or:

    HIGH -> LOW -> HIGH
"""

from pathlib import Path
import csv
import math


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

MIN_MOVEMENT_RANGE = 40.0

# Smooth the trajectory using a moving average.
SMOOTHING_WINDOW = 7

# Ignore extrema that occur too close together.
MIN_PEAK_DISTANCE = 20


# ============================================================
# LOAD TRAJECTORY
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
                frame = int(row["frame"])
                angle = float(row["angle_3d"])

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
# SMOOTH TRAJECTORY
# ============================================================

def smooth(values, window):

    if not values:
        return []

    result = []

    half = window // 2

    for i in range(len(values)):

        start = max(
            0,
            i - half
        )

        end = min(
            len(values),
            i + half + 1
        )

        section = values[start:end]

        result.append(
            sum(section) / len(section)
        )

    return result


# ============================================================
# FIND LOCAL EXTREMA
# ============================================================

def find_extrema(
    frames,
    angles
):

    extrema = []

    if len(angles) < 3:
        return extrema

    for i in range(
        1,
        len(angles) - 1
    ):

        previous_angle = angles[i - 1]
        current_angle = angles[i]
        next_angle = angles[i + 1]

        # ----------------------------------------------------
        # LOCAL LOW
        # ----------------------------------------------------

        if (
            current_angle <= previous_angle
            and current_angle <= next_angle
        ):

            extrema.append(
                {
                    "type": "LOW",
                    "frame": frames[i],
                    "angle": current_angle,
                    "index": i
                }
            )

        # ----------------------------------------------------
        # LOCAL HIGH
        # ----------------------------------------------------

        elif (
            current_angle >= previous_angle
            and current_angle >= next_angle
        ):

            extrema.append(
                {
                    "type": "HIGH",
                    "frame": frames[i],
                    "angle": current_angle,
                    "index": i
                }
            )

    return extrema


# ============================================================
# FILTER EXTREMA
# ============================================================

def filter_extrema(extrema):

    if not extrema:
        return []

    filtered = []

    for point in extrema:

        if not filtered:

            filtered.append(point)
            continue

        previous = filtered[-1]

        frame_distance = (
            point["frame"]
            - previous["frame"]
        )

        # ----------------------------------------------------
        # If extrema are too close together, keep the
        # stronger one.
        # ----------------------------------------------------

        if frame_distance < MIN_PEAK_DISTANCE:

            if (
                point["type"]
                == previous["type"]
            ):

                if point["type"] == "LOW":

                    if (
                        point["angle"]
                        < previous["angle"]
                    ):

                        filtered[-1] = point

                else:

                    if (
                        point["angle"]
                        > previous["angle"]
                    ):

                        filtered[-1] = point

            continue

        filtered.append(point)

    return filtered


# ============================================================
# FIND COMPLETE CYCLES
# ============================================================

def find_cycles(extrema):

    cycles = []

    if len(extrema) < 3:
        return cycles

    for i in range(
        len(extrema) - 2
    ):

        first = extrema[i]
        second = extrema[i + 1]
        third = extrema[i + 2]

        # ====================================================
        # LOW -> HIGH -> LOW
        # ====================================================

        if (
            first["type"] == "LOW"
            and second["type"] == "HIGH"
            and third["type"] == "LOW"
        ):

            first_range = (
                second["angle"]
                - first["angle"]
            )

            second_range = (
                second["angle"]
                - third["angle"]
            )

            movement_range = min(
                first_range,
                second_range
            )

            if movement_range >= MIN_MOVEMENT_RANGE:

                cycles.append(
                    {
                        "direction": "increasing",
                        "start": first,
                        "target": second,
                        "return": third,
                        "range": movement_range
                    }
                )

        # ====================================================
        # HIGH -> LOW -> HIGH
        # ====================================================

        elif (
            first["type"] == "HIGH"
            and second["type"] == "LOW"
            and third["type"] == "HIGH"
        ):

            first_range = (
                first["angle"]
                - second["angle"]
            )

            second_range = (
                third["angle"]
                - second["angle"]
            )

            movement_range = min(
                first_range,
                second_range
            )

            if movement_range >= MIN_MOVEMENT_RANGE:

                cycles.append(
                    {
                        "direction": "decreasing",
                        "start": first,
                        "target": second,
                        "return": third,
                        "range": movement_range
                    }
                )

    return cycles


# ============================================================
# PRINT SUMMARY
# ============================================================

def print_summary(
    frames,
    angles
):

    print("\n" + "=" * 80)
    print("TRAJECTORY SUMMARY")
    print("=" * 80)

    print(
        f"\nValid trajectory frames : "
        f"{len(frames)}"
    )

    if not angles:
        return

    minimum = min(angles)
    maximum = max(angles)

    min_index = angles.index(
        minimum
    )

    max_index = angles.index(
        maximum
    )

    mean = sum(angles) / len(angles)

    sorted_angles = sorted(angles)

    median = sorted_angles[
        len(sorted_angles) // 2
    ]

    print(
        f"Minimum angle           : "
        f"{minimum:.2f}°"
    )

    print(
        f"Minimum frame           : "
        f"{frames[min_index]}"
    )

    print(
        f"Maximum angle           : "
        f"{maximum:.2f}°"
    )

    print(
        f"Maximum frame           : "
        f"{frames[max_index]}"
    )

    print(
        f"Observed range          : "
        f"{maximum - minimum:.2f}°"
    )

    print(
        f"Mean angle              : "
        f"{mean:.2f}°"
    )

    print(
        f"Median angle            : "
        f"{median:.2f}°"
    )


# ============================================================
# PRINT EXTREMA
# ============================================================

def print_extrema(extrema):

    print("\n" + "=" * 80)
    print("SIGNIFICANT TRAJECTORY EXTREMA")
    print("=" * 80)

    if not extrema:

        print(
            "\nNo significant extrema detected."
        )

        return

    for point in extrema:

        print(
            f"{point['type']:5s} | "
            f"Frame {point['frame']:4d} | "
            f"Angle {point['angle']:7.2f}°"
        )


# ============================================================
# PRINT CYCLES
# ============================================================

def print_cycles(cycles):

    print("\n" + "=" * 80)
    print("DETECTED COMPLETE CYCLES")
    print("=" * 80)

    if not cycles:

        print(
            "\nNo complete movement cycles detected."
        )

        return

    print(
        f"\nComplete cycles detected: "
        f"{len(cycles)}"
    )

    for index, cycle in enumerate(
        cycles,
        start=1
    ):

        start = cycle["start"]
        target = cycle["target"]
        return_point = cycle["return"]

        print(
            f"\nCycle {index}"
        )

        print(
            f"Direction : "
            f"{cycle['direction']}"
        )

        print(
            f"START     : "
            f"Frame {start['frame']} | "
            f"{start['angle']:.2f}°"
        )

        print(
            f"TARGET    : "
            f"Frame {target['frame']} | "
            f"{target['angle']:.2f}°"
        )

        print(
            f"RETURN    : "
            f"Frame {return_point['frame']} | "
            f"{return_point['angle']:.2f}°"
        )

        print(
            f"Cycle ROM : "
            f"{cycle['range']:.2f}°"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 80)
    print("MMX 3D KNEE CYCLE DETECTION")
    print("=" * 80)

    print(
        f"\nCSV:"
    )

    print(CSV_PATH)

    # --------------------------------------------------------
    # LOAD CSV
    # --------------------------------------------------------

    frames, angles = load_trajectory()

    if not angles:

        raise RuntimeError(
            "No valid 3D angle data found in CSV."
        )

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    print_summary(
        frames,
        angles
    )

    # --------------------------------------------------------
    # SMOOTH
    # --------------------------------------------------------

    smoothed = smooth(
        angles,
        SMOOTHING_WINDOW
    )

    # --------------------------------------------------------
    # EXTREMA
    # --------------------------------------------------------

    raw_extrema = find_extrema(
        frames,
        smoothed
    )

    extrema = filter_extrema(
        raw_extrema
    )

    print_extrema(
        extrema
    )

    # --------------------------------------------------------
    # CYCLE DETECTION
    # --------------------------------------------------------

    cycles = find_cycles(
        extrema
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
            "\nA complete movement cycle was detected."
        )

        print(
            "\nRecommended configuration "
            "based on the trajectory:"
        )

        print(
            f"\nStart angle : "
            f"{first['start']['angle']:.2f}°"
        )

        print(
            f"Target angle: "
            f"{first['target']['angle']:.2f}°"
        )

        print(
            f"Return angle: "
            f"{first['return']['angle']:.2f}°"
        )

        print(
            f"Direction   : "
            f"{first['direction']}"
        )

        print(
            f"Movement ROM: "
            f"{first['range']:.2f}°"
        )

    else:

        print(
            "\nNo complete movement cycle was detected."
        )

        print(
            "\nDo NOT modify the repetition detector "
            "based on this result."
        )

        print(
            "The trajectory must contain a complete "
            "START -> TARGET -> START movement."
        )

    print("\n" + "=" * 80)
    print(
        "3D KNEE CYCLE DETECTION COMPLETED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()