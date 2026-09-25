import numpy as np

from .landmarks import Landmark3D
from .joint_angles import calculate_knee_angle
from .filtering import EMAFilter


def create_knee_pose(flexion_degrees):
    """
    Create an ideal 3D knee configuration.

    flexion = 0°   -> fully extended
    flexion = 90°  -> right-angle flexion
    flexion = 120° -> deeper flexion
    """

    hip = Landmark3D(
        0.0,
        1.0,
        0.0
    )

    knee = Landmark3D(
        0.0,
        0.0,
        0.0
    )

    included_angle = np.radians(
        180.0 - flexion_degrees
    )

    ankle = Landmark3D(
        np.sin(included_angle),
        np.cos(included_angle),
        0.0
    )

    return hip, knee, ankle


def add_noise(landmark, noise_std, rng):

    noise = rng.normal(
        0.0,
        noise_std,
        3
    )

    return Landmark3D(
        landmark.x + noise[0],
        landmark.y + noise[1],
        landmark.z + noise[2],
        landmark.visibility
    )


def evaluate_alpha(
    alpha,
    flexion_angles,
    noise_std=0.01,
    samples_per_angle=500,
    warmup=100,
    seed=42
):

    rng = np.random.default_rng(seed)

    raw_errors = []
    filtered_errors = []
    filtered_values = []

    for true_angle in flexion_angles:

        hip, knee, ankle = create_knee_pose(
            true_angle
        )

        angle_filter = EMAFilter(
            alpha=alpha
        )

        for frame in range(samples_per_angle):

            noisy_hip = add_noise(
                hip,
                noise_std,
                rng
            )

            noisy_knee = add_noise(
                knee,
                noise_std,
                rng
            )

            noisy_ankle = add_noise(
                ankle,
                noise_std,
                rng
            )

            raw_angle = calculate_knee_angle(
                noisy_hip,
                noisy_knee,
                noisy_ankle
            )

            if raw_angle is None:
                continue

            filtered_angle = angle_filter.update(
                raw_angle
            )

            # Ignore initial filter warm-up
            if frame >= warmup:

                raw_errors.append(
                    raw_angle - true_angle
                )

                filtered_errors.append(
                    filtered_angle - true_angle
                )

                filtered_values.append(
                    filtered_angle
                )

    raw_errors = np.asarray(raw_errors)
    filtered_errors = np.asarray(filtered_errors)
    filtered_values = np.asarray(filtered_values)

    raw_mae = np.mean(
        np.abs(raw_errors)
    )

    filtered_mae = np.mean(
        np.abs(filtered_errors)
    )

    raw_rmse = np.sqrt(
        np.mean(raw_errors ** 2)
    )

    filtered_rmse = np.sqrt(
        np.mean(filtered_errors ** 2)
    )

    # Frame-to-frame variation.
    # Lower means smoother output.
    jitter = np.std(
        np.diff(filtered_values)
    )

    improvement = (
        (raw_mae - filtered_mae)
        / raw_mae
        * 100
    )

    return {
        "alpha": alpha,
        "raw_mae": raw_mae,
        "filtered_mae": filtered_mae,
        "raw_rmse": raw_rmse,
        "filtered_rmse": filtered_rmse,
        "jitter": jitter,
        "improvement": improvement
    }


def run_optimization():

    flexion_angles = [
        0,
        30,
        60,
        90,
        120,
        150
    ]

    alpha_values = [
        0.1,
        0.2,
        0.3,
        0.4,
        0.5,
        0.6,
        0.7,
        0.8,
        0.9
    ]

    noise_std = 0.01

    print("\n")
    print("=" * 80)
    print("MMX FILTER OPTIMIZATION")
    print("=" * 80)

    print(
        f"\nTesting angles: {flexion_angles}"
    )

    print(
        f"Noise STD: {noise_std}"
    )

    print("\n")
    print(
        "Alpha | Raw MAE | Filtered MAE | "
        "RMSE | Jitter | Improvement"
    )

    print("-" * 80)

    results = []

    for alpha in alpha_values:

        result = evaluate_alpha(
            alpha=alpha,
            flexion_angles=flexion_angles,
            noise_std=noise_std
        )

        results.append(result)

        print(
            f"{alpha:5.1f} | "
            f"{result['raw_mae']:7.4f} | "
            f"{result['filtered_mae']:12.4f} | "
            f"{result['filtered_rmse']:7.4f} | "
            f"{result['jitter']:7.4f} | "
            f"{result['improvement']:10.2f}%"
        )

    best_accuracy = min(
        results,
        key=lambda x: x["filtered_mae"]
    )

    best_smoothness = min(
        results,
        key=lambda x: x["jitter"]
    )

    print("\n")
    print("=" * 80)

    print(
        f"Best MAE alpha: "
        f"{best_accuracy['alpha']}"
    )

    print(
        f"Best filtered MAE: "
        f"{best_accuracy['filtered_mae']:.4f}°"
    )

    print(
        f"Best improvement: "
        f"{best_accuracy['improvement']:.2f}%"
    )

    print("\n")

    print(
        f"Smoothest alpha: "
        f"{best_smoothness['alpha']}"
    )

    print(
        f"Lowest jitter: "
        f"{best_smoothness['jitter']:.4f}°"
    )

    print("=" * 80)

    return results

