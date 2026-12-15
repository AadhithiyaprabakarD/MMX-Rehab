"""
MMX Clinical Goniometer & Ground-Truth Benchmark Evaluator

Evaluates real paired measurements (goniometer_deg vs mmx_deg) from a CSV file
and computes MAE, RMSE, Pearson r, and Bland-Altman 95% Limits of Agreement.
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List


@dataclass
class BenchmarkMetrics:
    exercise: str
    n: int
    mae_deg: float
    rmse_deg: float
    pearson_r: float | None
    bias_deg: float
    sd_diff_deg: float
    loa_low_deg: float
    loa_high_deg: float
    gate_passed: bool
    gate_reasons: List[str]


def compute_metrics(exercise: str, pairs: List[tuple[float, float]]) -> BenchmarkMetrics:
    n = len(pairs)
    if n == 0:
        raise ValueError(f"No paired observations for {exercise}")

    diffs = [mmx - gonio for gonio, mmx in pairs]
    abs_diffs = [abs(d) for d in diffs]
    mae = sum(abs_diffs) / n
    rmse = math.sqrt(sum(d * d for d in diffs) / n)
    bias = sum(diffs) / n

    if n > 1:
        var_diff = sum((d - bias) ** 2 for d in diffs) / (n - 1)
        sd_diff = math.sqrt(var_diff)
    else:
        sd_diff = 0.0

    loa_low = bias - 1.96 * sd_diff
    loa_high = bias + 1.96 * sd_diff

    pearson_r: float | None = None
    if n >= 3:
        mean_g = sum(g for g, _ in pairs) / n
        mean_m = sum(m for _, m in pairs) / n
        num = sum((g - mean_g) * (m - mean_m) for g, m in pairs)
        den_g = math.sqrt(sum((g - mean_g) ** 2 for g, _ in pairs))
        den_m = math.sqrt(sum((m - mean_m) ** 2 for _, m in pairs))
        if den_g > 1e-9 and den_m > 1e-9:
            pearson_r = num / (den_g * den_m)

    reasons: List[str] = []
    if n < 30:
        reasons.append(f"n={n} < 30 minimum paired samples")
    if mae > 5.0:
        reasons.append(f"MAE={mae:.2f}° > 5.0° limit")
    if pearson_r is None or pearson_r < 0.90:
        r_str = "None" if pearson_r is None else f"{pearson_r:.3f}"
        reasons.append(f"r={r_str} < 0.90 threshold")
    if max(abs(loa_low), abs(loa_high)) > 10.0:
        reasons.append(f"95% LoA [{loa_low:.2f}°, {loa_high:.2f}°] exceeds ±10.0°")

    return BenchmarkMetrics(
        exercise=exercise,
        n=n,
        mae_deg=round(mae, 2),
        rmse_deg=round(rmse, 2),
        pearson_r=round(pearson_r, 4) if pearson_r is not None else None,
        bias_deg=round(bias, 2),
        sd_diff_deg=round(sd_diff, 2),
        loa_low_deg=round(loa_low, 2),
        loa_high_deg=round(loa_high, 2),
        gate_passed=len(reasons) == 0,
        gate_reasons=reasons,
    )


def evaluate_csv(csv_path: Path) -> Dict[str, BenchmarkMetrics]:
    grouped: Dict[str, List[tuple[float, float]]] = defaultdict(list)
    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ex = row["exercise"].strip()
            gonio = float(row["goniometer_deg"])
            mmx = float(row["mmx_deg"])
            grouped[ex].append((gonio, mmx))

    return {ex: compute_metrics(ex, pairs) for ex, pairs in sorted(grouped.items())}


def write_template(out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["exercise", "side", "subject_id", "goniometer_deg", "mmx_deg", "camera_view", "notes"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate MMX against real goniometer measurements.")
    parser.add_argument("--csv", type=Path, help="Path to paired goniometer_deg vs mmx_deg CSV file.")
    parser.add_argument("--template", type=Path, help="Write a blank benchmark CSV template and exit.")
    args = parser.parse_args()

    if args.template:
        write_template(args.template)
        print(f"Wrote blank goniometer benchmark template to: {args.template}")
        return

    if not args.csv:
        parser.error("Provide --csv <path> or --template <path>")

    results = evaluate_csv(args.csv)
    print("=" * 72)
    print("MMX GONIOMETER BENCHMARK REPORT (REAL PAIRED OBSERVATIONS)")
    print("=" * 72)
    for ex, m in results.items():
        verdict = "PASS" if m.gate_passed else "UNVALIDATED / FAIL"
        print(f"\nExercise: {ex} | N={m.n} | Verdict: {verdict}")
        print(f"  MAE={m.mae_deg}° | RMSE={m.rmse_deg}° | Pearson r={m.pearson_r}")
        print(f"  Bland-Altman Bias={m.bias_deg}° (SD={m.sd_diff_deg}°) | 95% LoA=[{m.loa_low_deg}°, {m.loa_high_deg}°]")
        if m.gate_reasons:
            print(f"  Gate Gaps: {', '.join(m.gate_reasons)}")


if __name__ == "__main__":
    main()
