from backend.mmx_kinematics.rom_analyzer import (
    ROMAnalyzer
)


def main():

    print("=" * 80)
    print("MMX ROM ANALYZER TEST")
    print("=" * 80)

    analyzer = ROMAnalyzer()

    # --------------------------------------------------------
    # SIMULATED KNEE MOVEMENT
    # --------------------------------------------------------

    angles = [
        175.0,
        165.0,
        150.0,
        130.0,
        110.0,
        95.0,
        110.0,
        135.0,
        160.0,
        172.0
    ]

    print(
        "\nANGLE SEQUENCE"
    )

    print(
        "-" * 70
    )

    for angle in angles:

        rom = analyzer.update(
            angle
        )

        print(
            f"Angle : "
            f"{angle:7.2f}° | "
            f"Current ROM : "
            f"{rom:7.2f}°"
        )

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    summary = (
        analyzer.get_summary()
    )

    print(
        "\n" + "=" * 80
    )

    print(
        "ROM SUMMARY"
    )

    print(
        "=" * 80
    )

    print(
        f"\nMinimum angle : "
        f"{summary['minimum']:.2f}°"
    )

    print(
        f"Maximum angle : "
        f"{summary['maximum']:.2f}°"
    )

    print(
        f"Range of motion : "
        f"{summary['rom']:.2f}°"
    )

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    assert (
        summary["minimum"]
        == 95.0
    )

    assert (
        summary["maximum"]
        == 175.0
    )

    assert (
        summary["rom"]
        == 80.0
    )

    # --------------------------------------------------------
    # INVALID MEASUREMENTS
    # --------------------------------------------------------

    analyzer.update(None)

    assert (
        analyzer.get_rom()
        == 80.0
    )

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    analyzer.reset()

    assert (
        analyzer.get_minimum()
        is None
    )

    assert (
        analyzer.get_maximum()
        is None
    )

    assert (
        analyzer.get_rom()
        == 0.0
    )

    # --------------------------------------------------------
    # COMPLETE
    # --------------------------------------------------------

    print(
        "\n" + "=" * 80
    )

    print(
        "ALL ROM ANALYZER TESTS PASSED"
    )

    print(
        "=" * 80
    )


if __name__ == "__main__":
    main()