import numpy as np

from .landmarks import Landmark3D
from .joint_angles import calculate_knee_angle
from .filtering import EMAFilter


def add_landmark_noise(
    landmark,
    noise_std=0.01,
    rng=None
):
    """
    Add Gaussian noise to a 3D landmark.

    noise_std:
        Standard deviation of simulated
        landmark tracking noise.
    """

    if rng is None:
        rng = np.random.default_rng()

    noise = rng.normal(
        loc=0.0,
        scale=noise_std,
        size=3
    )

    return Landmark3D(
        x=landmark.x + noise[0],
        y=landmark.y + noise[1],
        z=landmark.z + noise[2],
        visibility=landmark.visibility
    )


def calculate_mae(errors):
    """
    Mean Absolute Error.
    """

    errors = np.asarray(errors)

    return float(
        np.mean(np.abs(errors))
    )


def calculate_rmse(errors):
    """
    Root Mean Squared Error.
    """

    errors = np.asarray(errors)

    return float(
        np.sqrt(np.mean(errors ** 2))
    )


def calculate_max_error(errors):
    """
    Maximum absolute error.
    """

    errors = np.asarray(errors)

    return float(
        np.max(np.abs(errors))
    )


def simulate_knee_noise(
    noise_std=0.01,
    samples=1000,
    alpha=0.4,
    seed=42
):
    """
    Simulate noisy knee landmarks and compare
    raw vs filtered angle measurements.
    """

    rng = np.random.default_rng(seed)

    # Ground-truth 90-degree knee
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

    ankle = Landmark3D(
        1.0,
        0.0,
        0.0
    )

    ground_truth = 90.0

    raw_angles = []
    filtered_angles = []

    angle_filter = EMAFilter(
        alpha=alpha
    )

    for _ in range(samples):

        noisy_hip = add_landmark_noise(
            hip,
            noise_std,
            rng
        )

        noisy_knee = add_landmark_noise(
            knee,
            noise_std,
            rng
        )

        noisy_ankle = add_landmark_noise(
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

        raw_angles.append(
            raw_angle
        )

        filtered_angles.append(
            filtered_angle
        )

    raw_errors = (
        np.asarray(raw_angles)
        - ground_truth
    )

    filtered_errors = (
        np.asarray(filtered_angles)
        - ground_truth
    )

    return {
        "ground_truth": ground_truth,

        "raw_mae":
            calculate_mae(raw_errors),

        "filtered_mae":
            calculate_mae(filtered_errors),

        "raw_rmse":
            calculate_rmse(raw_errors),

        "filtered_rmse":
            calculate_rmse(filtered_errors),

        "raw_max_error":
            calculate_max_error(raw_errors),

        "filtered_max_error":
            calculate_max_error(filtered_errors),

        "raw_angles": raw_angles,

        "filtered_angles":
            filtered_angles
    }