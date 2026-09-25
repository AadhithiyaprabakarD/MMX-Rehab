import numpy as np

from .landmarks import Landmark3D
from .joint_angles import calculate_knee_angle
from .filtering import EMAFilter


def create_knee_pose(flexion_degrees):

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


def create_movement_sequence():

    # Simulate a smooth exercise movement:
    #
    # 0 → 120 → 0 degrees

    ascending = np.linspace(
        0,
        120,
        121
    )

    descending = np.linspace(
        120,
        0,
        121
    )

    return np.concatenate([
        ascending,
        descending[1:]
    ])


def evaluate_dynamic_filter(
    alpha,
    noise_std=0.01,
    seed=42
):

    rng = np.random.default_rng(seed)

    true_angles = create_movement_sequence()

    filter_ = EMAFilter(
        alpha=alpha
    )

    raw_angles = []
    filtered_angles = []

    for true_angle in true_angles:

        hip, knee, ankle = create_knee_pose(
            true_angle
        )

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

        filtered_angle = filter_.update(
            raw_angle
        )

        raw_angles.append(raw_angle)
        filtered_angles.append(filtered_angle)

    true_angles = np.asarray(true_angles)
    raw_angles = np.asarray(raw_angles)
    filtered_angles = np.asarray(filtered_angles)

    raw_errors = raw_angles - true_angles
    filtered_errors = filtered_angles - true_angles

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

    filtered_jitter = np.std(
        np.diff(filtered_angles)
    )

    return {
        "alpha": alpha,
        "raw_mae": raw_mae,
        "filtered_mae": filtered_mae,
        "raw_rmse": raw_rmse,
        "filtered_rmse": filtered_rmse,
        "jitter": filtered_jitter,
        "true_angles": true_angles,
        "raw_angles": raw_angles,
        "filtered_angles": filtered_angles
    }


def run_dynamic_test():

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

    print("\n")
    print("=" * 85)
    print("MMX DYNAMIC FILTER VALIDATION")
    print("=" * 85)

    print(
        "\nMovement: 0° → 120° → 0°"
    )

    print(
        "Noise STD: 0.01"
    )

    print("\n")

    print(
        "Alpha | Raw MAE | Filtered MAE | "
        "Raw RMSE | Filtered RMSE | Jitter"
    )

    print("-" * 85)

    results = []

    for alpha in alpha_values:

        result = evaluate_dynamic_filter(
            alpha=alpha,
            noise_std=0.01
        )

        results.append(result)

        print(
            f"{alpha:5.1f} | "
            f"{result['raw_mae']:8.4f} | "
            f"{result['filtered_mae']:12.4f} | "
            f"{result['raw_rmse']:9.4f} | "
            f"{result['filtered_rmse']:13.4f} | "
            f"{result['jitter']:7.4f}"
        )

    best = min(
        results,
        key=lambda x: x["filtered_mae"]
    )

    print("\n")
    print("=" * 85)

    print(
        f"Best dynamic MAE alpha: "
        f"{best['alpha']}"
    )

    print(
        f"Filtered MAE: "
        f"{best['filtered_mae']:.4f}°"
    )

    print(
        f"Filtered RMSE: "
        f"{best['filtered_rmse']:.4f}°"
    )

    print(
        f"Jitter: "
        f"{best['jitter']:.4f}°"
    )

    print("=" * 85)

    return results

