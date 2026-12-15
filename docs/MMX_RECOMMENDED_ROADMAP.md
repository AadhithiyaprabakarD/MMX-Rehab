# MMX — Prioritized Remediation Roadmap & Pre-Pilot Gate

## P0 — Critical Measurement & Patient Safety Issues (Must Fix Immediately)

1. **Implement Explicit 4-State Measurement-Quality Gate (`CameraViewport.tsx` + `angles.ts`):**
   - Never feed `0°` into `RepetitionTracker` on `poseResult === null`, startup (`lastValidAngleRef === null`), or low visibility.
   - Freeze `RepetitionTracker`, `ROM`, and `Peak ROM` in `TRACKING_UNAVAILABLE`, `TRACKING_RECOVERING`, and `MEASUREMENT_REJECTED` states.
   - Include `!isEdgeClipped` in ankle `isReliable` so clipped foot frames do not update filters or counters.
2. **Prevent Synthetic Demo Sessions from Polluting Clinical SQLite Records:**
   - Block `POST /reports` when `isWebcamActive === false` (or tag `is_demo = true` and exclude from clinical dashboards/analytics).
3. **Resolve Ankle Dorsiflexion Measurement Validity:**
   - Do not use fixed `105°→80°` thresholds in clinical workflows while neutral baseline sits at `144.9°–163.4°` (`SD 18.77°`).
   - Complete goniometer-referenced validation of side-camera framing, excursion-relative thresholds (`AnkleBaselineCalibrator`), and shank-stabilization instructions.
4. **Remove Hardcoded Footer Confidence (`98.2%` / `98.4%`) & Separate Telemetry Concepts:**
   - Display real live landmark confidence, measurement-quality state, and `2D` vs `3D` mode accurately in `CameraViewport.tsx`.
5. **Fix `OneEuroFilter3D` Outlier Recovery & `JointAngleFilter` `0°` Deadband:**
   - Fix `consecutiveOutliers >= 1` unconditional reset (`oneEuroFilter.ts:141–153`), add 3D `z` jump scaling, and fix `displayedAngle === 0` deadband bypass.

---

## P1 — Reliability, Data Integrity & Security (Required Before Clinical Pilot)

1. **Authentication, Authorization & Patient Isolation (`backend/api/main.py` + `database.py`):**
   - Add user authentication (JWT/session), RBAC (`patient` vs `physiotherapist`), strict CORS origin allowlist (remove `"*"` with `allow_credentials=True`), and `patient_id` foreign-key scoping on all `/reports` and `/prescriptions`.
2. **Backend SQLite Hardening & Idempotency:**
   - Enable SQLite `WAL` mode and `busy_timeout`, wrap writes in transactions, add `idempotency_key` (`UNIQUE`) on `/reports`, add `PRAGMA user_version` migrations, and persist `prescriptions` + sampled `angle_series` + `prescription_snapshot` with each session.
   - Fix `LEFT_SQUAT` / `RIGHT_SQUAT` double-prefix bug (`"left_left_knee"`) in `exercise_definitions.py`, and add FastAPI `TestClient` API/concurrency/upload-size tests.
3. **Harmonize Frontend & Backend Angle Conventions:**
   - Standardize canonical anatomical angle convention and exercise IDs (`ankle_dorsiflexion` vs `ankle_movement`) across `angles.ts`, `mock/poseLandmarks.ts`, and `backend/mmx_kinematics`.
4. **Bilateral Squat & Shoulder Step-1 Ceiling:**
   - Track both left `[23, 25, 27]` and right `[24, 26, 28]` knees in bilateral `squat`; enforce/warn Step 1 ceiling overshoot in `TwoStepShoulderTracker` and bind `SkeletonCanvas` labels to `ShoulderStageConfig`.
5. **Clinical Safety Safeguards:**
   - Add pre-session camera/posture readiness check, pre/post pain check-in (0–10), `"Stop — Pain Felt"` trigger, and explicit save-failure/retry banner on `END SESSION`.

---

## P2 — Usability, Accessibility & Performance

1. **Browser Backgrounding & Resource Cleanup:**
   - Call `BrowserPoseDetector.close()` on `CameraViewport` unmount; pause inference and reset `OneEuroFilter` on `visibilitychange`.
2. **Fix Minor UI Overlaps & Mobile Polish:**
   - Move `SkeletonCanvas` debug HUD below `CameraViewport` top-left badges; fix `ExerciseLibraryPage` SVG `"ELBOW (13 / 14)"` right-edge clipping on `390px`; add mobile drawer/menu for `AppHeader` at `< 640px`.
3. **Biofeedback Calibration:**
   - Restrict bilateral `KNEE VALGUS` check to bilateral exercises (`squat`), and guard side-profile `shoulderWidth` normalization.
4. **Convert `posePipeline.test.ts` to Native Vitest (`describe/it`) & Repair `.venv`:**
   - Ensure `npm test` and `pytest` run cleanly in CI.

---

## P3 — Future Enhancements

- Full Web Worker offloading for MediaPipe inference on low-end mobile devices.
- Automated SQLite encrypted backups and HL7 FHIR / clinical PDF export.
- Multi-camera / sagittal + frontal dual-view calibration.

---

## Pre-Clinical Pilot Test Gate (Mandatory Before Any Patient Pilot)

1. **Goniometer Benchmark Study:** Reference comparison across all 6 exercises on >= 10 subjects (including seated vs. standing knee, front vs. side elbow, and seated ankle dorsiflexion).
2. **Hardware Matrix Benchmarks:** Logged 5-minute stability runs (`FPS`, `inference ms`, `dropped frames`, `memory`) on Windows GPU, low-end CPU laptop, Android Chrome, and iOS Safari.
3. **Automated CI Test Suite:** Vitest unit/state-machine tests + FastAPI `TestClient` security/concurrency/SQLite tests + Playwright E2E tests all passing.
4. **Clinical Usability Dry Run:** >= 5 patients and >= 2 physiotherapists completing positioning, session, pain reporting, prescription sync, and report review without critical confusion.
