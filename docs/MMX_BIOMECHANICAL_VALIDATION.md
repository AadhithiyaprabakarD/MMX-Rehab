# MMX — Biomechanical Validation Audit (All 6 Exercises)

**Audit Scope:** Client-side (`frontend/src/lib/pose/angles.ts`, `CameraViewport.tsx`, `biofeedback.ts`, `mock/exercises.ts`) and Backend (`backend/mmx_kinematics/exercise_definitions.py`, `multi_joint_exercise.py`, `engine.py`, `processor.py`)  
**Rule:** No existing formulas, target angles, or thresholds were modified. No clinical accuracy is claimed without reference goniometer validation.

---

## 1. Systemic Frontend vs. Backend Convention Mismatch

A critical architectural discrepancy exists between the frontend real-time pipeline and the Python backend:
- **Backend (`MMXEngine`):** Converts knee, elbow, hip, and shoulder to **anatomical flexion/elevation** (`180° - geometric_angle`), so neutral rest = `0°–20°`, target = `90°–120°`, `direction = "increasing"`.
- **Frontend (`angles.ts` & `CameraViewport.tsx`):** Computes **raw geometric interior angles** (`atan2(|v1 × v2|, v1 · v2)`), so neutral rest = `165°–170°`, target = `60°–90°`, `direction = "decreasing"` for knee, elbow, hip, and squat.
- **Frontend Demo Simulator (`mock/poseLandmarks.ts`):** Uses `increasing` anatomical angles (`15°→110°` knee, `20°→120°` elbow), contradicting `angles.ts` and `mock/exercises.ts`.
- **Backend `squat` Bug (`exercise_definitions.py:286–310`):** `LEFT_SQUAT` and `RIGHT_SQUAT` pass `joint="left_knee"` into `create_exercise(side="left", ...)`, double-prefixing to `"left_left_knee"`.

---

## 2. Individual Exercise Audits

### Exercise 1: Knee Flexion / Extension (`knee_flexion`)
- **Landmarks (`SIDE_TRIPLETS`):** Right `[24, 26, 28]` (Hip–Knee–Ankle); Left `[23, 25, 27]`.
- **Formula & Space:** 3D `worldLandmarks`, `atan2(|v1 × v2|, v1 · v2)`.
- **Plane & Convention:** Sagittal plane; geometric interior angle (`170°` extended → `90°` flexed, `decreasing`, tolerance `±10°`).
- **Repetition & Hysteresis:** Enter `<= 100°`, Exit `>= 155°`, `minPhaseDurationMs = 250 ms`.
- **Filtering & Confidence:** `OneEuroFilter3D` (`minCutoff=1.2, beta=8.0, dCutoff=1.0`), `requiredVis = 0.35`, `JointAngleFilter(deadband=0.35°)`.
- **Specific Risks & Limitations:**
  - *Hip/Ankle Occlusion & `0°` Bug:* Seated/chair exercises frequently occlude hip or ankle; if visibility `< 0.35` at startup or `poseResult === null`, `0°` enters `RepetitionTracker` and falsely triggers `target_reached` (`<= 100°`).
  - *Knee Rotation & Plane:* 3D world vector captures combined flexion + axial/valgus projection if user faces camera obliquely.
  - *Biofeedback False Positive:* `biofeedback.ts` runs the bilateral `KNEE VALGUS` (`kneeSpan < ankleSpan * 0.72`) check on single-leg `knee_flexion`, triggering false warnings in side profile.
- **Validation Status:** **Partially Validated (Synthetic Only).** Unit-tested for 3D vector math (`90°`, `180°`, `0°`); **unvalidated** against a physical goniometer for seated vs. standing clinical accuracy.

---

### Exercise 2: Squat (`squat`)
- **Landmarks:** Default `bilateral`, resolves `worldTriplet` to Right `[24, 26, 28]` only; `trackedLandmarks` highlights `[23, 24, 25, 26, 27, 28]`.
- **Formula & Space:** 3D `worldLandmarks`, `atan2(|v1 × v2|, v1 · v2)`.
- **Plane & Convention:** Sagittal; geometric interior knee angle (`170°` standing → `90°` squat, `decreasing`, tolerance `±10°`).
- **Repetition & Hysteresis:** Enter `<= 100°`, Exit `>= 155°`, `minPhaseDurationMs = 300 ms`.
- **Specific Risks & Limitations:**
  - *Unilateral Blindness:* Despite being labeled `bilateral`, `CameraViewport` only measures the **right knee** (`[24, 26, 28]`). Left-leg asymmetry, weight shift, or left-knee collapse is completely unmeasured.
  - *Trunk & Pelvic Compensation:* Hip flexion angle is not tracked in the frontend `squat` config; deep trunk lean can mask shallow knee flexion or vice versa.
  - *Foot Visibility:* Bottom-of-frame cropping during deep squat drops ankle visibility below `0.35`.
- **Validation Status:** **Unvalidated for Bilateral Clinical Use.**

---

### Exercise 3: Hip Flexion (`hip_flexion`)
- **Landmarks:** Right `[12, 24, 26]` (Shoulder–Hip–Knee); Left `[11, 23, 25]`.
- **Formula & Space:** 3D `worldLandmarks`, `atan2(|v1 × v2|, v1 · v2)`.
- **Plane & Convention:** Sagittal; geometric torso–thigh angle (`170°` standing → `90°` flexed, `decreasing`, tolerance `±10°`).
- **Repetition & Hysteresis:** Enter `<= 100°`, Exit `>= 155°`, `minPhaseDurationMs = 250 ms`.
- **Specific Risks & Limitations:**
  - *Torso Reference Instability:* Uses ipsilateral Shoulder (`12`/`11`) as proximal torso reference rather than pelvis/mid-shoulder; forward trunk leaning reduces the measured angle without true femoroacetabular flexion.
  - *Pelvic Tilt & Knee Bending:* Posterior pelvic tilt and compensatory knee flexion are not isolated or measured.
- **Validation Status:** **Unvalidated against Clinical Goniometry.**

---

### Exercise 4: Ankle Dorsiflexion (`ankle_dorsiflexion`) — **PRIORITY INVESTIGATION**
- **Landmarks:** Knee (`26`/`25`), Ankle (`28`/`27`), Heel (`30`/`29`), Foot Index/Toe (`32`/`31`), plus opposite Ankle (`27`/`28`) for anti-swap.
- **Current Production Formula (Method A):** Aspect-corrected 2D `imageLandmarks` (`* vW`, `* vH`) in `calculate2DVectorAngle`: Shank `(Knee - Ankle)` vs Foot `(Toe - Ankle)`.
- **Comparison Formula (Method B):** Shank `(Knee - Ankle)` vs `(Toe - Heel)`. Computed raw (`angleB = rawAngleB`), **not** filtered through `JointAngleFilter`.
- **Plane & Convention:** Sagittal (side-facing seated camera, `object-contain`); `105°` neutral → `80°` dorsiflexed (`decreasing`, tolerance `±8°`).
- **Repetition & Hysteresis:** Enter `<= 85°`, Exit `>= 98°`, `minPhaseDurationMs = 250 ms` (still fixed-angle, despite diagnostic `AnkleBaselineCalibrator` computing 25-frame median `neutralBaseline` and `excursion`).
- **Confidence & Diagnostic Thresholds:** `requiredVis = 0.20`, `coreAnkleConf = min(visKnee, visAnkle, visToe) >= 0.30`, `visHeel >= 0.25`, `ID_SWAP_HELD` (`jump > 0.12 && oppDist < 0.06`), `EDGE_CLIP` (`x < 0.04 || x > 0.96 || y > 0.92`).
- **Previously Observed Diagnostic Findings:**
  - Method A neutral upper-quartile baseline: `163.4°`, median `144.9°`, **SD `18.77°`**.
  - Method B neutral upper-quartile baseline: `154.0°`, **SD `23.32°`**.
  - Low mean visibility: Knee `0.64`, Ankle `0.45`, Heel `0.42`, Foot Index `0.44`.
- **Root-Cause Findings:**
  1. **Scale mismatch vs. fixed thresholds:** Actual seated side-camera Method A neutral baseline (`144.9°–163.4°`) does **not** match the production `startAngle: 105°` / `enterThreshold: 85°` / `exitThreshold: 98°`. As a result, repetition counting either never triggers or triggers erratically on noise.
  2. **High noise floor (`18.77°–23.32°` SD):** Short pixel distance between Ankle (`28`) and Heel (`30`)/Foot Index (`32`) amplifies 2–5 px MediaPipe jitter into `15°–25°` angular swings. Method B (`Heel -> FootIndex`) suffers even higher variance (`23.32°` SD) because Heel visibility (`0.42`) is lower than Ankle (`0.45`).
  3. **Edge-clipping bypass (`CameraViewport.tsx:380` vs `429`):** Local `isReliable` omits `!isEdgeClipped`, allowing edge-clipped foot landmarks to corrupt `JointAngleFilter` and `RepetitionTracker`.
  4. **Knee-movement coupling:** Moving the knee forward/back changes `(Knee - Ankle)` shank inclination, altering both Method A and Method B even when the ankle joint is stationary.
- **Validation Status:** **UNVALIDATED & UNSUITABLE FOR CLINICAL USE IN CURRENT STATE.**

---

### Exercise 5: Shoulder Raise (`shoulder_raise`)
- **Landmarks:** Right `[24, 12, 14]` (Hip–Shoulder–Elbow); Left `[23, 11, 13]`.
- **Formula & Space:** 3D `worldLandmarks` with `z * 0.3` dampening; if hip vis `< 0.45` and shoulder vis `>= 0.45`, synthesizes virtual vertical hip `(B.x, B.y + 0.5, B.z)`.
- **Plane & Convention:** Frontal/coronal elevation; `0°–20°` arm beside body → `90°` shoulder height → `180°` overhead (`increasing`).
- **Two-Stage Progression (`TwoStepShoulderTracker`):**
  - Step 1: `step1Min = 87°`, `step1Max = 90°`, goal `3` reps, exit `<= 35°`, `minPhaseDurationMs = 250 ms`.
  - Step 2: `step2Min = 170°`, `step2Max = 180°`, goal `3` reps, exit `<= 35°`, `minPhaseDurationMs = 250 ms`.
- **Specific Risks & Limitations:**
  - *`step1Max` / `step2Max` Ignored:* Overshooting Step 1 (e.g., `150°`) still counts as Step 1 (`angle >= step1Min` only).
  - *Hardcoded Canvas Labels:* `SkeletonCanvas.tsx:532–546` hardcodes `87–90°` and `170–180°` instead of reading configured `ShoulderStageConfig`.
  - *Virtual Hip Assumption:* Assumes upright torso in seated fallback; trunk lateral lean goes unmeasured when hips are occluded.
- **Validation Status:** **Unit-Tested for State Machine Logic; Unvalidated against Goniometry.**

---

### Exercise 6: Elbow Flexion (`elbow_flexion`)
- **Landmarks:** Right `[12, 14, 16]` (Shoulder–Elbow–Wrist); Left `[11, 13, 15]`.
- **Formula & Space:** Aspect-corrected 2D `imageLandmarks` (`* vW`, `* vH`), `calculate2DVectorAngle`.
- **Plane & Convention:** Sagittal; `165°` extended → `60°` flexed (`decreasing`, tolerance `±10°`).
- **Repetition & Hysteresis:** Enter `<= 70°`, Exit `>= 140°`, `minPhaseDurationMs = 250 ms`.
- **Specific Risks & Limitations:**
  - *2D Foreshortening:* Because `elbow_flexion` uses 2D image coordinates (`Z = 0`), flexing the forearm directly toward/away from a front-facing webcam foreshortens the forearm and distorts the measured angle.
  - *Wrist/Elbow Occlusion & `0°` Bug:* Susceptible to the same `0°` `RepetitionTracker` corruption on low visibility.
- **Validation Status:** **Unvalidated against Clinical Goniometry (2D foreshortening sensitivity).**
