# MMX — Clinical Goniometer & Reality Benchmark Protocol

## Purpose
MMX cannot be claimed as clinically verified based on synthetic unit tests or single-video logs alone. This protocol defines how to benchmark MMX against a **physical universal goniometer or calibrated digital inclinometer** on real human subjects.

---

## 1. Equipment & Setup
- Standard webcam (`1280×720`, `>= 30 FPS`) at `1.5–2.0 m` distance.
- Physical universal goniometer (1° increments) or calibrated digital inclinometer.
- Record **paired measurements**: at each static checkpoint or peak repetition hold, simultaneously record the goniometer reading (`goniometer_deg`) and MMX's live displayed angle (`mmx_deg`).

## 2. Per-Exercise Checkpoints (Minimum `N >= 30` pairs per exercise across `>= 10` subjects)
1. **Knee Flexion (`knee_flexion`)**: Seated/standing sagittal view; checkpoints at `170°` (extended), `135°`, `110°`, `90°`.
2. **Squat (`squat`)**: Frontal + oblique view; checkpoints at `170°`, `130°`, `110°`, `90°` (record both left and right knees).
3. **Hip Flexion (`hip_flexion`)**: Standing sagittal/oblique view; checkpoints at `170°`, `135°`, `110°`, `90°`.
4. **Ankle Dorsiflexion (`ankle_dorsiflexion`)**: Seated, side-facing camera (`object-contain`), heel supported on floor; calibrate 25-frame neutral baseline first, then record baseline + `5°`, `10°`, `15°`, `20°` dorsiflexion excursion.
5. **Shoulder Raise (`shoulder_raise`)**: Frontal view; checkpoints at `20°` (rest), `45°`, `90°` (Step 1), `135°`, `175°` (Step 2).
6. **Elbow Flexion (`elbow_flexion`)**: Sagittal/side-facing view (to avoid 2D foreshortening); checkpoints at `165°`, `120°`, `90°`, `60°`.

## 3. Generate Template & Run Statistical Evaluation
1. Generate a blank paired CSV template:
   ```powershell
   python -m backend.tests.goniometer_benchmark --template data/goniometer_benchmark.csv
   ```
2. Populate real `(goniometer_deg, mmx_deg)` rows from live testing.
3. Run the Bland–Altman & correlation evaluator:
   ```powershell
   python -m backend.tests.goniometer_benchmark --csv data/goniometer_benchmark.csv
   ```

## 4. Clinical Pass Criteria
An exercise is marked **VERIFIED (`PASS`)** only if **all** of the following hold on real paired data:
- `N >= 30` paired observations
- **MAE** `<= 5.0°`
- **Pearson `r`** `>= 0.90`
- **Bland–Altman 95% Limits of Agreement** within `±10.0°`
