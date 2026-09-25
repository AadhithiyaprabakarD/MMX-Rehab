import numpy as np

from .landmarks import Landmark3D
from .joint_angles import calculate_knee_angle
from .filtering import EMAFilter


def create_knee_pose(flexion_degrees):

    hip = Landmark3D(0.0, 1.0, 0.0)
    knee = Landmark3D(0.0, 0.0, 0.0)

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


def create_dynamic_sequence():

    # Simulate:
    # 0° → 120° → 0°
    #
    # One sample represents one video frame.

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


def calculate_latency(
    true_angles,
    filtered_angles,
    threshold=0.90
):
    """
    Estimate response latency.

    A target is considered reached when the
    filtered signal reaches 90% of the movement.

    Returns latency in frames.
    """

    true_angles = np.asarray(true_angles)
    filtered_angles = np.asarray(filtered_angles)

    # Find maximum movement
    peak_index = np.argmax(true_angles)

    start_angle = true_angles[0]
    target_angle = true_angles[peak_index]

    movement = target_angle - start_angle

    if abs(movement) < 1e-8:
        return None

    target_value = (
        start_angle
        + threshold * movement
    )

    # Ground truth reaches target
    true_reach = np.where(
        true_angles >= target_value
    )[0]

    if len(true_reach) == 0:
        return None

    true_index = true_reach[0]

    # Filtered signal reaches target
    filtered_reach = np.where(
        filtered_angles >= target_value
    )[0]

    # Only consider values after movement begins
    filtered_reach = filtered_reach[
        filtered_reach >= true_index
    ]

    if len(filtered_reach) == 0:
        return None

    filtered_index = filtered_reach[0]

    return filtered_index - true_index


def evaluate_alpha(
    alpha,
    noise_std=0.01,
    seed=42
):

    rng = np.random.default_rng(seed)

    true_angles = create_dynamic_sequence()

    filter_ = EMAFilter(alpha)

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

    raw_errors = (
        raw_angles - true_angles
    )

    filtered_errors = (
        filtered_angles - true_angles
    )

    raw_mae = np.mean(
        np.abs(raw_errors)
    )

    filtered_mae = np.mean(
        np.abs(filtered_errors)
    )

    filtered_rmse = np.sqrt(
        np.mean(filtered_errors ** 2)
    )

    jitter = np.std(
        np.diff(filtered_angles)
    )

    latency_frames = calculate_latency(
        true_angles,
        filtered_angles
    )

    return {
        "alpha": alpha,
        "raw_mae": raw_mae,
        "filtered_mae": filtered_mae,
        "filtered_rmse": filtered_rmse,
        "jitter": jitter,
        "latency_frames": latency_frames
    }


def run_latency_test():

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

    fps = 30

    print("\n")
    print("=" * 95)
    print("MMX FILTER ACCURACY / JITTER / LATENCY VALIDATION")
    print("=" * 95)

    print("\nMovement: 0° → 120° → 0°")
    print("Noise STD: 0.01")
    print("Assumed frame rate: 30 FPS")

    print("\n")

    print(
        "Alpha | Filtered MAE | RMSE | "
        "Jitter | Latency(frames) | Latency(ms)"
    )

    print("-" * 95)

    results = []

    for alpha in alpha_values:

        result = evaluate_alpha(
            alpha=alpha,
            noise_std=0.01
        )

        latency_frames = result["latency_frames"]

        if latency_frames is None:
            latency_ms = None
        else:
            latency_ms = (
                latency_frames / fps
            ) * 1000

        result["latency_ms"] = latency_ms

        results.append(result)

        if latency_ms is None:
            latency_text = "N/A"
        else:
            latency_text = (
                f"{latency_ms:10.2f}"
            )

        print(
            f"{alpha:5.1f} | "
            f"{result['filtered_mae']:12.4f} | "
            f"{result['filtered_rmse']:6.4f} | "
            f"{result['jitter']:7.4f} | "
            f"{str(latency_frames):15} | "
            f"{latency_text}"
        )

    print("\n")
    print("=" * 95)

    # Best MAE
    best_mae = min(
        results,
        key=lambda x: x["filtered_mae"]
    )

    # Best latency
    valid_latency = [
        r for r in results
        if r["latency_ms"] is not None
    ]

    best_latency = min(
        valid_latency,
        key=lambda x: x["latency_ms"]
    )

    # Best overall score
    #
    # Normalize the metrics first.

    mae_values = np.array([
        r["filtered_mae"]
        for r in results
    ])

    jitter_values = np.array([
        r["jitter"]
        for r in results
    ])

    latency_values = np.array([
        r["latency_ms"]
        for r in results
    ])

    mae_norm = (
        mae_values / mae_values.max()
    )

    jitter_norm = (
        jitter_values / jitter_values.max()
    )

    latency_norm = (
        latency_values / latency_values.max()
    )

    # Engineering starting weights.
    #
    # Accuracy is most important,
    # then latency,
    # then smoothness.

    score = (
        0.50 * mae_norm
        + 0.30 * latency_norm
        + 0.20 * jitter_norm
    )

    best_index = np.argmin(score)

    best_overall = results[best_index]

    print(
        f"Lowest MAE alpha: "
        f"{best_mae['alpha']}"
    )

    print(
        f"Lowest MAE: "
        f"{best_mae['filtered_mae']:.4f}°"
    )

    print()

    print(
        f"Lowest latency alpha: "
        f"{best_latency['alpha']}"
    )

    print(
        f"Lowest latency: "
        f"{best_latency['latency_ms']:.2f} ms"
    )

    print()

    print(
        f"Best overall alpha: "
        f"{best_overall['alpha']}"
    )

    print(
        f"Overall MAE: "
        f"{best_overall['filtered_mae']:.4f}°"
    )

    print(
        f"Overall RMSE: "
        f"{best_overall['filtered_rmse']:.4f}°"
    )

    print(
        f"Overall jitter: "
        f"{best_overall['jitter']:.4f}°"
    )

    print(
        f"Overall latency: "
        f"{best_overall['latency_ms']:.2f} ms"
    )

    print("=" * 95)

    return results

