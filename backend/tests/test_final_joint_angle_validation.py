"""Final synthetic validation of the MMX 3D joint-angle layer.

Checks all 10 configured bilateral joints through MMXEngine using
known 3D geometries. This validates both geometric angles and the
engine's anatomical metric conversion without relying on MediaPipe
pose-estimation output.
"""

import math
from types import SimpleNamespace

from backend.mmx_kinematics.engine import MMXEngine


def lm(x=0.0, y=0.0, z=0.0, visibility=1.0):
    return SimpleNamespace(x=x, y=y, z=z, visibility=visibility)


def make_landmarks(a_idx, b_idx, c_idx, angle_deg):
    """Create 33 landmarks with A-B-C forming angle_deg at B."""
    points = [lm() for _ in range(33)]

    # B at origin. BA points along +X.
    points[b_idx] = lm(0.0, 0.0, 0.0)
    points[a_idx] = lm(1.0, 0.0, 0.0)

    # BC forms the requested angle from BA.
    t = math.radians(angle_deg)
    points[c_idx] = lm(math.cos(t), math.sin(t), 0.0)
    return points


def check(result, joint, expected_geometric, expected_metric, tolerance=1e-6):
    assert joint in result["joints"], f"Missing joint: {joint}"
    item = result["joints"][joint]
    assert item["valid"], f"{joint} invalid: {item}"

    geometric = item["geometric_angle"]
    metric = item["metric_angle"]

    assert abs(geometric - expected_geometric) <= tolerance, (
        f"{joint} geometric mismatch: got {geometric}, "
        f"expected {expected_geometric}"
    )
    assert abs(metric - expected_metric) <= tolerance, (
        f"{joint} metric mismatch: got {metric}, "
        f"expected {expected_metric}"
    )

    return geometric, metric


def main():
    engine = MMXEngine(min_visibility=0.60)

    # Every test uses a 60-degree geometric angle.
    theta = 60.0

    tests = [
        # joint, A, B, C, expected geometric, expected metric
        ("left_knee", 23, 25, 27, theta, 180.0 - theta),
        ("right_knee", 24, 26, 28, theta, 180.0 - theta),
        ("left_hip", 11, 23, 25, theta, 180.0 - theta),
        ("right_hip", 12, 24, 26, theta, 180.0 - theta),
        ("left_elbow", 11, 13, 15, theta, 180.0 - theta),
        ("right_elbow", 12, 14, 16, theta, 180.0 - theta),
        ("left_shoulder", 23, 11, 13, 120.0, theta),
        ("right_shoulder", 24, 12, 14, 120.0, theta),
        ("left_ankle", 25, 27, 31, theta, theta),
        ("right_ankle", 26, 28, 32, theta, theta),
    ]

    print("MMX FINAL JOINT-ANGLE VALIDATION")
    print("=" * 48)
    print(f"Known geometric test angle: {theta:.1f} degrees")
    print()

    passed = 0
    for joint, a, b, c, expected_geometric ,expected_metric in tests:
        landmarks = make_landmarks(a, b, c, theta)
        result = engine.process_landmarks(landmarks)
        geometric, metric = check(
            result, joint, expected_geometric, expected_metric
        )
        print(
            f"PASS  {joint:16s} "
            f"geometric={geometric:7.3f}  metric={metric:7.3f}"
        )
        passed += 1

    # Boundary checks for the generic geometric angle.
    boundary_cases = [0.0, 45.0, 90.0, 135.0, 180.0]
    print()
    print("Boundary-angle checks")
    for theta2 in boundary_cases:
        landmarks = make_landmarks(23, 25, 27, theta2)
        result = engine.process_landmarks(landmarks)
        item = result["joints"]["left_knee"]
        assert item["valid"]
        assert abs(item["geometric_angle"] - theta2) <= 1e-6
        assert abs(item["metric_angle"] - (180.0 - theta2)) <= 1e-6
        print(
            f"PASS  knee geometric={item['geometric_angle']:7.3f} "
            f"metric={item['metric_angle']:7.3f}"
        )

    print()
    print(f"10/10 configured joints passed")
    print("5/5 knee boundary angles passed")
    print("MMX FINAL JOINT-ANGLE VALIDATION PASSED")


if __name__ == "__main__":
    main()
