# MMX — Comprehensive Technical, Architecture & Security Audit

**Audit Scope:** Full-stack inspection of MMX (`frontend/` + `backend/`)  
**Reference Frameworks:** IEC 62304, ISO 14971, IEC 62366-1, IEC 82304-1, IMDRF SaMD Clinical Evaluation  
**Compliance Statement:** These frameworks are used strictly as engineering reference benchmarks. MMX is **not** certified or compliant with any medical device or data-protection regulation.  
**Audit Rule:** Read-only audit. No production source code, formulas, thresholds, or UI were modified.

---

## 1. End-to-End Pipeline Trace (Phase 1)

| Stage | Actual File | Responsible Function / Class | Notes & Gaps |
|---|---|---|---|
| 1. Camera Acquisition | `frontend/src/components/kinematics/CameraViewport.tsx` | `getUserMedia` inside `CameraViewport` | Requests `1280×720`, ideal `60 fps` (min `30`), `facingMode: 'user' \| 'environment'`. No camera-disconnect/permission-revoked recovery UI beyond basic error state. |
| 2. MediaPipe Inference | `frontend/src/lib/pose/detector.ts` | `BrowserPoseDetector.initialize`, `detectFrame` | `@mediapipe/tasks-vision` `PoseLandmarker` (`pose_landmarker_lite.task` default, `runningMode: 'VIDEO'`, GPU delegate with CPU fallback). Enforces monotonic timestamps (`Math.max(ts, last + 1)`). `close()` is **never called** on `CameraViewport` unmount (WebGL/WASM leak risk). |
| 3. Loop Scheduling | `frontend/src/components/kinematics/CameraViewport.tsx` | `processVideoFrame` | Uses `requestVideoFrameCallback` (fallback `requestAnimationFrame`) guarded by `isDetectingRef`. |
| 4. Landmark Extraction & Confidence | `frontend/src/lib/pose/detector.ts`, `CameraViewport.tsx` | `detectFrame`, `requiredVis` check | `presence` is copied onto `LandmarkPoint` (`lm.presence ?? 1.0`) but **never thresholded**. `requiredVis` is `0.20` (ankle) / `0.35` (others). |
| 5. Filtering & Outlier Rejection | `frontend/src/lib/pose/oneEuroFilter.ts` | `OneEuroFilter3D`, `LandmarkStreamFilter`, `JointAngleFilter` | `minCutoff=1.2`, `beta=8.0`, `dCutoff=1.0`, `maxJump=0.65` (2D `hypot(dx, dy)` only; `z` ignored). Stale hold = `150 ms`. **Bug:** `consecutiveOutliers >= 1` resets 1D filters unconditionally on the next frame even when `dist <= maxJump`. |
| 6. Coordinate Transform & Angles | `frontend/src/lib/pose/angles.ts`, `CameraViewport.tsx` | `calculate3DJointAngle`, `calculate2DVectorAngle` | Knee, squat, hip, shoulder use 3D `worldLandmarks` (shoulder applies `z * 0.3` dampening + virtual hip fallback). Elbow & ankle use aspect-corrected 2D `imageLandmarks` (`* vW`, `* vH`). |
| 7. Repetition Counting | `frontend/src/lib/pose/angles.ts` | `RepetitionTracker`, `TwoStepShoulderTracker` | Hysteresis + `minPhaseDurationMs` (`250–300 ms`). **Critical Bug:** Feeding `0°` on no-pose (`CameraViewport.tsx:517`) or startup/low-vis (`lines 338–339, 469`) triggers false `target_reached` and inflates `peakRom` on all 5 `decreasing` exercises. |
| 8. Biofeedback | `frontend/src/lib/pose/biofeedback.ts` | `ExerciseBiofeedbackAnalyzer.analyze` | Runs on `imageLandmarks`. Uses `shoulderWidth` normalization (distorts in side profile) and bilateral knee x-span check (false-positives on single-leg `knee_flexion`). |
| 9. Canvas Rendering | `frontend/src/components/SkeletonCanvas.tsx` | `SkeletonCanvas.renderFrame`, `toPx` | Matches `object-contain` (ankle) / `object-cover` (others) with `isMirrored` horizontal flip and `dpr <= 2`. Debug HUD (`top: 14px, left: 14px`) overlaps `CameraViewport` status pills. Footer hardcodes `98.2%`/`98.4%` confidence and `ONE EURO 3D WORLD` even for 2D exercises. |
| 10. Live Session Management | `frontend/src/pages/LiveSessionPage.tsx` | `handleLiveTelemetry`, `handleCompleteAndSave`, `resetSessionMetrics` | Throttled telemetry (`110 ms`). Tracks `peakRomRef`, `formQualitySamplesRef`, `fullAngleSeriesRef` (cap 600 points), `sessionStartTimeRef`. Creates unused backend session via `POST /sessions` (`CameraViewport` never calls `/sessions/{id}/frame`). |
| 11. FastAPI Communication | `frontend/src/services/mmxApi.ts`, `backend/api/main.py` | `MMXApiClient`, FastAPI endpoints | `POST /reports`, `GET /reports`, `GET /health`, `GET /exercises`, `/sessions/*`. |
| 12. SQLite Persistence | `backend/mmx_kinematics/database.py` | `Database` (`save_session`, `get_sessions`, `get_session`) | Single `sessions` table in `data/mmx_sessions.db`. Manual `commit()`, no WAL mode, no `busy_timeout`, no migrations. |
| 13. Downstream Pages | `PatientDashboardPage.tsx`, `SessionSummaryPage.tsx`, `ProgressPage.tsx`, `PhysioDashboardPage.tsx`, `ExerciseLibraryPage.tsx` | `mmxApi.getReports()`, `getExercises()`, `checkHealth()` | All 5 pages sync with `/reports`. However, patient identity (`Sarah Chen`) and prescriptions are still mocked (`MOCK_PATIENTS`); SQLite `sessions` table has no `patient_id` or `prescription_id` foreign key. |

---

## 2. Pose Tracking, Filtering & Proposed Quality State Machine (Phase 3)

### Critical Tracking & Filtering Findings
1. **Silent Invalid-Frame Corruption (`0°` Injection):** When `poseResult === null` (`CameraViewport.tsx:517`) or `lastValidAngleRef.current === null` under low visibility (`lines 338–339, 469`), `0°` is passed into `RepetitionTracker`. For `decreasing` exercises (`knee_flexion`, `squat`, `hip_flexion`, `elbow_flexion`, `ankle_dorsiflexion`), holding `0°` for `250–300 ms` satisfies `angle <= enterThreshold`, sets `target_reached = true`, and inflates `peakRom` (e.g., `170°` for knee/hip).
2. **Stale Landmark Presentation:** `OneEuroFilter3D` holds `lastGoodPoint` for `150 ms` with decaying visibility (`-0.4` over `150 ms`), and `CameraViewport` holds `lastValidAngleRef` indefinitely on low visibility—without clearly distinguishing held/stale values from newly detected landmarks in the telemetry payload.
3. **Outlier Filter Recovery Bug:** `OneEuroFilter3D.filter` (`oneEuroFilter.ts:141–153`) checks `if (this.consecutiveOutliers >= 1)` *before* checking whether the current frame recovered within `maxJump`, resetting 1D filter state unnecessarily on normal recovery frames. Also `maxJump = 0.65` ignores `z` and has wildly different physical meanings in normalized `[0,1]` image space vs meter-scale world space.
4. **Ankle Edge-Clip Mismatch:** `CameraViewport.tsx:380` vs `429` omits `!isEdgeClipped` from the local `isReliable` gate, so clipped frames still feed `RepetitionTracker` and `JointAngleFilter` even though `ankleDiagnostic.isReliable` is `false`.

### Proposed Explicit Measurement-Quality State Machine
Replace implicit `0°`/held-value fallbacks with an explicit 4-state machine per frame:
1. **`TRACKING_UNAVAILABLE`**: `poseResult === null` or no active landmarks for `> 150 ms`. Freeze `RepetitionTracker`, `ROM`, and `Peak ROM` (never inject `0°`), clear/dim active angle readout, display `"Tracking Unavailable"`.
2. **`TRACKING_RECOVERING`**: Landmarks just reappeared after loss or outlier rejection (`< 3` consecutive valid frames or within `150 ms` hold window). Stabilize `OneEuroFilter3D` without advancing `RepetitionTracker` or updating `Peak ROM`.
3. **`MEASUREMENT_VALID`**: Required joint triplet passes visibility (`>= requiredVis`), anti-swap, and edge-clip checks for `>= 3` consecutive frames. Update filtered angle, `RepetitionTracker`, `Peak ROM`, and `Form Quality`.
4. **`MEASUREMENT_REJECTED`**: Pose present, but active landmarks fail confidence, jump/swap, or edge-clip checks. Hold visual skeleton up to `150 ms` flagged as `stale: true`, do **not** update `RepetitionTracker` or `Peak ROM`, and emit explicit rejection reason.

---

## 3. Session & Backend Integrity Audit (Phase 4)

| Scenario | Current Behavior | Risk / Gap |
|---|---|---|
| **Webcam permission denied / disconnected** | `CameraViewport` falls back to demo/error state; `LiveSessionPage` fallback simulation runs if `!isWebcamActive`. | Risk of synthetic demo readings being saved to SQLite as if they were real patient sessions. |
| **Browser refresh / closed mid-exercise** | All in-progress `reps`, `peakRom`, `duration`, and `angleSeries` are lost. | No local `sessionStorage`/IndexedDB checkpoint or draft autosave. |
| **API unavailable on `END SESSION`** | `mmxApi.saveReport` catches error and logs `console.warn`; UI still opens `SessionSummaryPage` without persisting to SQLite. | Silent data loss; no retry queue or explicit unsaved banner. |
| **Duplicate session submission** | Clicking `END SESSION` twice or retrying `POST /reports` inserts duplicate SQLite rows. | No client-generated `idempotency_key` / `UNIQUE` constraint. |
| **Multiple tabs / concurrent writes** | Each `/reports` request opens a new `sqlite3.connect()` and runs `CREATE TABLE IF NOT EXISTS` + `commit()` without WAL mode or `busy_timeout`. | Risk of `sqlite3.OperationalError: database is locked` under concurrent writes. |
| **Exercise switching / `RESET REPS`** | Now resets frontend counters cleanly; however `LiveSessionPage` does not recreate or sync `backendSessionId` on `selectedSide` change. | Backend `/sessions/{id}` state diverges from frontend (unused in client-side mode). |
| **600-point `angleSeries` limit** | At ~9 Hz telemetry (`110 ms` throttle), `600` points stores ~66 seconds of session data (`shift()` drops earlier points). | Sessions longer than ~1 minute lose early-set trajectory points; also `angleSeries` is **not persisted** to SQLite at all (only `rom`, `repetitions`, `duration_seconds`). |
| **SQLite migrations & backups** | `Database.initialize()` only runs `CREATE TABLE IF NOT EXISTS`. No `PRAGMA user_version`, no schema migration scripts, no automated backup/restore mechanism. | Schema evolution (e.g., adding `patient_id`, `prescription_id`, `angle_series_json`) requires manual migration. |

---

## 4. Security & Privacy Audit (Phase 6)

- **Authentication & Authorization:** **None.** All FastAPI endpoints (`/sessions`, `/reports`, `/exercises`, `/health`) are completely unauthenticated. Any network-reachable client can read, create, or delete sessions and read all patient reports.
- **Patient Record Isolation:** **None.** The `sessions` table has no `patient_id` column; all reports are returned globally in `GET /reports` and attributed to hardcoded `"Sarah Chen"` in the UI.
- **CORS Configuration:** `backend/api/main.py:54–60` sets `allow_origins=[..., "*"]` with `allow_credentials=True`—an insecure combination allowing any origin to make credentialed cross-origin requests.
- **Input Validation & DoS:** `POST /sessions/{id}/frame` (`await file.read()`) and `POST /sessions/{id}/video` write unbounded uploads to memory/disk with no size cap or MIME/magic-byte validation. `SessionCreate` lacks `Field` bounds (`measurement_mode` invalid string causes unhandled HTTP 500). `SessionReportCreate` lacks bounds on `rom`, `repetitions`, `duration_seconds`, and ISO timestamps.
- **Transport & Storage Security:** Localhost runs over plain HTTP (`http://localhost:5173`, `http://localhost:8000`); SQLite database (`data/mmx_sessions.db`) is unencrypted on disk; JSON report exports (`EXPORT JSON`) are unencrypted plaintext files containing patient name and clinical metrics.
- **Audit Logging & Consent:** No immutable audit trail for clinician prescription edits, report exports, or data access; no patient camera/biometric consent workflow recorded before webcam activation.
- **Data-Protection Context (India DPDP Act 2023 / Health Data):** Video frames, derived 33-landmark pose geometry, and rehabilitation ROM history constitute sensitive personal/health data. While client-side MediaPipe inference avoids transmitting raw webcam frames to the backend (a strong privacy advantage), persisting unauthenticated health reports without consent logging, access control, or retention controls is a pre-pilot blocker.

---

## 5. Performance & Device Compatibility Test Matrix (Phase 7)

| Device / Environment | Target Metric | Current Observed Evidence | Gap / Missing Evidence |
|---|---|---|---|
| **Windows Laptop (Chrome/Edge, GPU)** | `>= 30 FPS`, inference `<= 25 ms`, latency `< 80 ms` | Browser UI verified (`1440×900`), Vite build `1.40s`, 0 console errors. | **Missing:** Logged benchmark of actual `pose_landmarker_lite` FPS, inference ms, and dropped frames across 5-minute continuous sessions. |
| **Low-End Laptop (CPU fallback)** | `>= 20–30 FPS`, bounded thermal drift | **Not tested.** | No measurement of `pose_landmarker_lite` CPU delegate latency or main-thread UI jank. |
| **Android Smartphone (Chrome)** | Responsive layout, `>= 24 FPS`, thermal stability | **Not tested** on real hardware (only `390×844` desktop emulation). | Mobile camera aspect ratio, thermal throttling, and touch controls unverified on device. |
| **iPhone / iOS Safari** | WebGL/WASM MediaPipe compatibility, `requestVideoFrameCallback` fallback | **Not tested.** | iOS Safari WebGL delegate limits and `getUserMedia` orientation handling unverified. |
| **Browser Backgrounding** | Clean pause / no timestamp jump / no false reps | **Not tested.** | `visibilitychange` listener is absent; background throttling causes large `dt` spikes in `OneEuroFilter` and `RepetitionTracker`. |
