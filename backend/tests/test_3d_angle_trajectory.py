from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt

from backend.mmx_kinematics.mediapipe_adapter import (
    MediaPipePoseDetector,
    extract_world_landmarks,
)

from backend.mmx_kinematics.engine import MMXEngine


ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    ROOT
    / "models"
    / "pose_landmarker"
    / "pose_landmarker_full.task"
)

VIDEO_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "knee_flexion.mp4"
)

OUTPUT_PATH = (
    ROOT
    / "data"
    / "knee_validation"
    / "3d_knee_angle_trajectory.png"
)


def main():

    print("=" * 80)
    print("MMX 3D KNEE ANGLE TRAJECTORY DIAGNOSTIC")
    print("=" * 80)

    print("\nVideo:")
    print(VIDEO_PATH)

    print("\nModel:")
    print(MODEL_PATH)

    assert MODEL_PATH.exists(), (
        f"Model not found: {MODEL_PATH}"
    )

    assert VIDEO_PATH.exists(), (
        f"Video not found: {VIDEO_PATH}"
    )

    detector = MediaPipePoseDetector(
        model_path=MODEL_PATH
    )

    engine = MMXEngine()

    cap = cv2.VideoCapture(
        str(VIDEO_PATH)
    )

    assert cap.isOpened(), (
        f"Could not open video: {VIDEO_PATH}"
    )

    angles = []
    frames = []

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    print("\n" + "=" * 80)
    print("PROCESSING VIDEO")
    print("=" * 80)

    try:

        frame_number = 0

        while True:

            ok, frame = cap.read()

            if not ok:
                break

            frame_number += 1

            result = detector.detect(frame)

            world_landmarks = (
                extract_world_landmarks(result)
            )

            if (
                world_landmarks is None
                or len(world_landmarks) < 33
            ):
                continue

            engine_result = (
                engine.process_landmarks(
                    world_landmarks
                )
            )

            if not engine_result["valid"]:
                continue

            knee = (
                engine_result["joints"]
                .get("left_knee")
            )

            if knee is None:
                continue

            if not knee["valid"]:
                continue

            angle = float(
                knee["metric_angle"]
            )

            angles.append(angle)
            frames.append(frame_number)

        print(
            f"\nTotal video frames : "
            f"{total_frames}"
        )

        print(
            f"Valid angle frames : "
            f"{len(angles)}"
        )

        if not angles:

            print("\nERROR: No valid 3D angles found.")

            return

        angles_np = np.array(
            angles,
            dtype=float
        )

        frames_np = np.array(
            frames,
            dtype=int
        )

        minimum = float(
            np.min(angles_np)
        )

        maximum = float(
            np.max(angles_np)
        )

        mean = float(
            np.mean(angles_np)
        )

        median = float(
            np.median(angles_np)
        )

        min_index = int(
            np.argmin(angles_np)
        )

        max_index = int(
            np.argmax(angles_np)
        )

        print("\n" + "=" * 80)
        print("ANGLE STATISTICS")
        print("=" * 80)

        print(
            f"\nMinimum 3D angle : "
            f"{minimum:.2f}°"
        )

        print(
            f"Minimum frame    : "
            f"{frames_np[min_index]}"
        )

        print(
            f"\nMaximum 3D angle : "
            f"{maximum:.2f}°"
        )

        print(
            f"Maximum frame    : "
            f"{frames_np[max_index]}"
        )

        print(
            f"\nMean angle       : "
            f"{mean:.2f}°"
        )

        print(
            f"Median angle     : "
            f"{median:.2f}°"
        )

        # ----------------------------------------------------
        # SAMPLE ANGLES
        # ----------------------------------------------------

        print("\n" + "=" * 80)
        print("ANGLE SAMPLES")
        print("=" * 80)

        sample_count = 20

        sample_indices = np.linspace(
            0,
            len(angles_np) - 1,
            sample_count,
            dtype=int
        )

        print()

        for index in sample_indices:

            print(
                f"Frame {frames_np[index]:4d}"
                f" | 3D angle: "
                f"{angles_np[index]:7.2f}°"
            )

        # ----------------------------------------------------
        # RANGE ANALYSIS
        # ----------------------------------------------------

        print("\n" + "=" * 80)
        print("RANGE ANALYSIS")
        print("=" * 80)

        print(
            f"\nObserved movement range : "
            f"{minimum:.2f}° → "
            f"{maximum:.2f}°"
        )

        print(
            f"Total observed range    : "
            f"{maximum - minimum:.2f}°"
        )

        # ----------------------------------------------------
        # QUARTILES
        # ----------------------------------------------------

        q25 = float(
            np.percentile(
                angles_np,
                25
            )
        )

        q50 = float(
            np.percentile(
                angles_np,
                50
            )
        )

        q75 = float(
            np.percentile(
                angles_np,
                75
            )
        )

        print("\n" + "=" * 80)
        print("ANGLE DISTRIBUTION")
        print("=" * 80)

        print(
            f"\n25th percentile : "
            f"{q25:.2f}°"
        )

        print(
            f"50th percentile : "
            f"{q50:.2f}°"
        )

        print(
            f"75th percentile : "
            f"{q75:.2f}°"
        )

        # ----------------------------------------------------
        # DETECT LOCAL EXTREMA
        # ----------------------------------------------------

        print("\n" + "=" * 80)
        print("MAJOR LOCAL EXTREMA")
        print("=" * 80)

        extrema = []

        # Small smoothing window to avoid reporting
        # every tiny MediaPipe fluctuation.
        window = 7

        if len(angles_np) >= window:

            kernel = np.ones(
                window
            ) / window

            smoothed = np.convolve(
                angles_np,
                kernel,
                mode="same"
            )

            # Ignore boundary region.
            margin = window

            for i in range(
                margin,
                len(smoothed) - margin
            ):

                previous_value = smoothed[i - 1]
                current_value = smoothed[i]
                next_value = smoothed[i + 1]

                is_minimum = (
                    current_value
                    < previous_value
                    and current_value
                    <= next_value
                )

                is_maximum = (
                    current_value
                    > previous_value
                    and current_value
                    >= next_value
                )

                if is_minimum:

                    extrema.append(
                        (
                            frames_np[i],
                            float(
                                angles_np[i]
                            ),
                            "MIN"
                        )
                    )

                elif is_maximum:

                    extrema.append(
                        (
                            frames_np[i],
                            float(
                                angles_np[i]
                            ),
                            "MAX"
                        )
                    )

        # ----------------------------------------------------
        # REDUCE NEARBY EXTREMA
        # ----------------------------------------------------

        filtered_extrema = []

        minimum_frame_distance = 15

        for item in extrema:

            frame, angle, kind = item

            if not filtered_extrema:

                filtered_extrema.append(item)

                continue

            previous_frame = (
                filtered_extrema[-1][0]
            )

            if (
                frame - previous_frame
                < minimum_frame_distance
            ):

                previous_kind = (
                    filtered_extrema[-1][2]
                )

                previous_angle = (
                    filtered_extrema[-1][1]
                )

                # Keep stronger extremum.
                if kind == "MIN":

                    if angle < previous_angle:

                        filtered_extrema[-1] = item

                elif kind == "MAX":

                    if angle > previous_angle:

                        filtered_extrema[-1] = item

            else:

                filtered_extrema.append(item)

        print()

        for frame, angle, kind in filtered_extrema:

            print(
                f"{kind:3s}"
                f" | Frame {frame:4d}"
                f" | Angle {angle:7.2f}°"
            )

        # ----------------------------------------------------
        # SAVE CSV
        # ----------------------------------------------------

        csv_path = (
            ROOT
            / "data"
            / "knee_validation"
            / "3d_knee_angle_trajectory.csv"
        )

        with open(
            csv_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(
                "frame,angle_3d\n"
            )

            for frame, angle in zip(
                frames_np,
                angles_np
            ):

                file.write(
                    f"{frame},{angle:.6f}\n"
                )

        print("\n" + "=" * 80)
        print("OUTPUT FILES")
        print("=" * 80)

        print(
            f"\nCSV trajectory:"
            f"\n{csv_path}"
        )

        # ----------------------------------------------------
        # PLOT
        # ----------------------------------------------------

        plt.figure(
            figsize=(14, 6)
        )

        plt.plot(
            frames_np,
            angles_np,
            linewidth=1.5
        )

        plt.axhline(
            minimum,
            linestyle="--",
            linewidth=1
        )

        plt.axhline(
            maximum,
            linestyle="--",
            linewidth=1
        )

        plt.xlabel(
            "Video Frame"
        )

        plt.ylabel(
            "3D Knee Angle (degrees)"
        )

        plt.title(
            "MMX 3D Left Knee Angle Trajectory"
        )

        plt.grid(
            True,
            alpha=0.3
        )

        plt.tight_layout()

        plt.savefig(
            OUTPUT_PATH,
            dpi=150
        )

        plt.close()

        print(
            f"\nTrajectory plot:"
            f"\n{OUTPUT_PATH}"
        )

        # ----------------------------------------------------
        # INTERPRETATION
        # ----------------------------------------------------

        print("\n" + "=" * 80)
        print("DIAGNOSTIC INTERPRETATION")
        print("=" * 80)

        print()

        if (
            maximum - minimum
            < 20
        ):

            print(
                "RESULT: Very small movement range."
            )

        else:

            print(
                "RESULT: Significant knee movement detected."
            )

        if filtered_extrema:

            print(
                "\nThe local extrema above should be used "
                "to determine exercise cycles."
            )

        print(
            "\nIMPORTANT:"
        )

        print(
            "Do not modify the repetition detector "
            "based on this output yet."
        )

        print(
            "Use the trajectory to determine the correct "
            "START/TARGET configuration first."
        )

        print("\n" + "=" * 80)
        print(
            "3D KNEE TRAJECTORY DIAGNOSTIC COMPLETED"
        )
        print("=" * 80)

    finally:

        cap.release()
        detector.close()


if __name__ == "__main__":
    main()