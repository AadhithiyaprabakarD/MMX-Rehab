from backend.mmx_kinematics.filter_optimization import (
    run_optimization
)

from backend.mmx_kinematics.validation import (
    simulate_knee_noise
)

def test_noise_reduction():

    print("\n")
    print("=" * 70)
    print("MMX NOISE REDUCTION EXPERIMENT")
    print("=" * 70)

    noise_levels = [
        0.001,
        0.005,
        0.01,
        0.02,
        0.05
    ]

    for noise in noise_levels:

        result = simulate_knee_noise(
            noise_std=noise,
            samples=1000,
            alpha=0.4,
            seed=42
        )

        print(
            f"\nNoise STD: {noise}"
        )

        print(
            f"Raw MAE:       "
            f"{result['raw_mae']:.4f}°"
        )

        print(
            f"Filtered MAE:  "
            f"{result['filtered_mae']:.4f}°"
        )

        print(
            f"Raw RMSE:      "
            f"{result['raw_rmse']:.4f}°"
        )

        print(
            f"Filtered RMSE: "
            f"{result['filtered_rmse']:.4f}°"
        )

        print(
            f"Raw Max Error: "
            f"{result['raw_max_error']:.4f}°"
        )

        print(
            f"Filtered Max:  "
            f"{result['filtered_max_error']:.4f}°"
        )

from backend.mmx_kinematics.landmarks import Landmark3D
from backend.mmx_kinematics.joint_angles import (
    angle_between_vectors,
    calculate_knee_angle,
    calculate_elbow_angle
)


def check_angle(actual, expected, tolerance=1e-6):

    error = abs(actual - expected)

    print(
        f"Expected: {expected:6.2f}° | "
        f"Actual: {actual:10.6f}° | "
        f"Error: {error:.6f}°"
    )

    assert error < tolerance


def test_vector_angles():

    test_cases = [
        ([1, 0, 0], [1, 0, 0], 0),
        ([1, 0, 0], [0, 1, 0], 90),
        ([1, 0, 0], [-1, 0, 0], 180),
        ([1, 0, 0], [0.8660254, 0.5, 0], 30),
        ([1, 0, 0], [0.7071068, 0.7071068, 0], 45),
        ([1, 0, 0], [0.5, 0.8660254, 0], 60),
        ([1, 0, 0], [-0.5, 0.8660254, 0], 120),
        ([1, 0, 0], [-0.8660254, 0.5, 0], 150),
    ]

    for v1, v2, expected in test_cases:

        actual = angle_between_vectors(
            v1,
            v2
        )

        check_angle(
            actual,
            expected,
            tolerance=1e-4
        )


def test_knee_90_degrees():

    hip = Landmark3D(0, 1, 0)
    knee = Landmark3D(0, 0, 0)
    ankle = Landmark3D(1, 0, 0)

    angle = calculate_knee_angle(
        hip,
        knee,
        ankle
    )

    check_angle(angle, 90)


def test_knee_extended():

    hip = Landmark3D(0, 1, 0)
    knee = Landmark3D(0, 0, 0)
    ankle = Landmark3D(0, -1, 0)

    angle = calculate_knee_angle(
        hip,
        knee,
        ankle
    )

    check_angle(angle, 0)


def test_elbow_90_degrees():

    shoulder = Landmark3D(0, 1, 0)
    elbow = Landmark3D(0, 0, 0)
    wrist = Landmark3D(1, 0, 0)

    angle = calculate_elbow_angle(
        shoulder,
        elbow,
        wrist
    )

    check_angle(angle, 90)


if __name__ == "__main__":

    run_optimization()

    print("\nMMX KINEMATICS VALIDATION\n")
    print("=" * 55)

    test_vector_angles()

    print("\nKnee tests")
    print("-" * 55)

    test_knee_90_degrees()
    test_knee_extended()

    print("\nElbow tests")
    print("-" * 55)

    test_elbow_90_degrees()

    test_noise_reduction()

    print("\n" + "=" * 55)
    print("ALL MATHEMATICAL TESTS PASSED")
    print("=" * 55)

    