from backend.mmx_kinematics.anatomical_metrics import (
    calculate_anatomical_metric
)


def main():

    print("=" * 80)
    print("MMX ANATOMICAL METRICS TEST")
    print("=" * 80)

    # --------------------------------------------------------
    # KNEE
    # --------------------------------------------------------

    knee = calculate_anatomical_metric(
        "knee",
        155.22
    )

    print(
        "\nLEFT KNEE"
    )

    print(
        "-" * 60
    )

    print(
        f"Geometric angle : "
        f"155.22°"
    )

    print(
        f"Metric          : "
        f"{knee['metric']:.2f}°"
    )

    print(
        f"Metric type     : "
        f"{knee['metric_type']}"
    )

    assert abs(
        knee["metric"] - 24.78
    ) < 0.01

    # --------------------------------------------------------
    # ELBOW
    # --------------------------------------------------------

    elbow = calculate_anatomical_metric(
        "elbow",
        147.94
    )

    print(
        "\nLEFT ELBOW"
    )

    print(
        "-" * 60
    )

    print(
        "Geometric angle : 147.94°"
    )

    print(
        f"Metric          : "
        f"{elbow['metric']:.2f}°"
    )

    print(
        f"Metric type     : "
        f"{elbow['metric_type']}"
    )

    assert abs(
        elbow["metric"] - 32.06
    ) < 0.01

    # --------------------------------------------------------
    # HIP
    # --------------------------------------------------------

    hip = calculate_anatomical_metric(
        "hip",
        173.77
    )

    print(
        "\nLEFT HIP"
    )

    print(
        "-" * 60
    )

    print(
        "Geometric angle : 173.77°"
    )

    print(
        f"Metric          : "
        f"{hip['metric']:.2f}°"
    )

    print(
        f"Metric type     : "
        f"{hip['metric_type']}"
    )

    assert hip["metric"] == 173.77

    # --------------------------------------------------------
    # SHOULDER
    # --------------------------------------------------------

    shoulder = calculate_anatomical_metric(
        "shoulder",
        12.56
    )

    print(
        "\nLEFT SHOULDER"
    )

    print(
        "-" * 60
    )

    print(
        "Geometric angle : 12.56°"
    )

    print(
        f"Metric          : "
        f"{shoulder['metric']:.2f}°"
    )

    print(
        f"Metric type     : "
        f"{shoulder['metric_type']}"
    )

    assert shoulder["metric"] == 12.56

    # --------------------------------------------------------
    # ANKLE
    # --------------------------------------------------------

    ankle = calculate_anatomical_metric(
        "ankle",
        107.81
    )

    print(
        "\nLEFT ANKLE"
    )

    print(
        "-" * 60
    )

    print(
        "Geometric angle : 107.81°"
    )

    print(
        f"Metric          : "
        f"{ankle['metric']:.2f}°"
    )

    print(
        f"Metric type     : "
        f"{ankle['metric_type']}"
    )

    assert ankle["metric"] == 107.81

    # --------------------------------------------------------
    # COMPLETED
    # --------------------------------------------------------

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL ANATOMICAL METRIC TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()