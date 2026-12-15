# MMX — Clinical UX, Patient Safety & Accessibility Review (Phases 5 & 8)

## 1. Clinical UX & Patient Safety Evaluation (Phase 5)

| Safeguard / Workflow | Current Implementation | Gap / Safety Risk | Required Remediation |
|---|---|---|---|
| **Pre-Session Camera & Posture Readiness** | `CameraViewport.tsx` starts webcam and displays a generic framing banner (`"Step back..."`) only *after* low confidence occurs. | No exercise-specific setup guide (e.g., *"Place camera 1.5–2m to your side so knee, ankle, and toes stay in frame"* for Ankle Dorsiflexion) or starting-posture lock before counting begins. | Add a brief pre-session readiness checklist (Framing OK + Neutral Start Posture Verified) before enabling rep counting. |
| **Separation of Tracking Quality, Movement Performance, and Completion** | `LiveSessionPage.tsx` mixes `formQuality` (algorithmic smoothness `98%`), `isTargetReached`, `reps`, and `confidence: 98.2%` (hardcoded in footer!). | Hardcoded `98.2%` / `98.4%` footer confidence misleads patients during poor tracking; `formQuality` lacks explicit distinction from tracking validity. | Separate UI badges into: (1) **Tracking Quality** (live landmark confidence / state machine), (2) **Movement Performance** (ROM & smoothness), (3) **Exercise Completion** (reps/sets). Remove hardcoded `98.2%` footer text. |
| **Pain / Discomfort Reporting & Safe Stop** | `PAUSE` and `END SESSION` buttons exist, but there is **no pain/discomfort check-in** or emergency `"Stop — Pain Felt"` flag. | Patients experiencing sharp joint pain have no structured way to halt and log pain level for their physiotherapist. | Add pre/post VAS pain check-in (0–10) and a quick `"Stop due to discomfort"` action that logs the reason safely. |
| **Demo Mode vs. Clinical Session Isolation** | If webcam is off, `LiveSessionPage` runs synthetic kinematics (`computeExercisePose`) and still enables `END SESSION` → `POST /reports`. | Demo/synthetic sessions can be saved into the patient's SQLite clinical record (observed during audit testing: `#4` saved synthetic `155.3°`). | Disable `POST /reports` persistence during synthetic demo mode (or mark `is_demo = true` and exclude from clinical dashboards). |
| **Target Limits & Prescription Authority** | `PhysioDashboardPage` sliders update local React state (`handleSaveProtocol` toast only); `SkeletonCanvas` lets anyone edit Shoulder Stage targets live. | Patient can alter clinical targets locally; physiotherapist changes do not persist to SQLite or lock patient targets. | Persist prescriptions in SQLite keyed to `patient_id` & `session_id` (preserving historical prescription snapshots per session). |
| **Invalid Measurement Warnings & Recovery** | `SkeletonCanvas` shows `LOW_CONF`/`EDGE_CLIP` for ankle, but `CameraViewport` footer still prints `98.2%` and `RepetitionTracker` accepts `0°`. | Conflicting visual signals during tracking loss. | Display clear non-diagnostic recovery banner (`"Move foot inside frame — counting paused"`) whenever state != `MEASUREMENT_VALID`. |

---

## 2. UI/UX & Accessibility Review (Phase 8)

### Strengths Observed Across All 7 Screens
- **Visual Identity & Hierarchy:** Consistent `Plus Jakarta Sans` + `JetBrains Mono` typography; `LiveSessionPage` retains its high-contrast dark clinical studio (`#0E1113`, `#C6F432`, `#FF6B5B`); all 6 non-live pages follow a cohesive **Ice Silver, Deep Aubergine, and Marigold** system with clean hairline dividers instead of generic card clutter.
- **Data Clarity:** `SessionSummaryPage`, `ProgressPage`, and `ExerciseLibraryPage` now surface live SQLite metrics without synthetic mock narratives, and explicitly note that algorithm-derived metrics support—not replace—clinical assessment.
- **Responsive Desktop & Mobile (`1440×900` & `390×844`):** Verified 0 console errors and 0 page-level horizontal overflow across inspected views, with `AppHeader` fitting all 7 tabs cleanly at `1440px`.

### Remaining UI/UX & Accessibility Gaps
1. **Mobile Top Navigation Clipping (`390px`):** The sticky `AppHeader` `<nav>` scrolls horizontally at `390px`, clipping tab labels (`DASHBO...`) next to the `LIGHT`/`DARK` toggle. A compact mobile menu/drawer or bottom tab bar is recommended.
2. **Mobile SVG Label Clipping (`ExerciseLibraryPage`):** On `390px`, `"ELBOW (13 / 14)"` clips slightly at the right edge of the SVG `viewBox="0 0 400 200"` (`x="322"`). Adjusting `textAnchor="end"` or `viewBox` padding will prevent clipping.
3. **Keyboard & Screen-Reader Accessibility (`IEC 62366-1`):**
   - `AppHeader` supports `1..7` shortcuts, but custom interactive elements (e.g., `RoleSelectModal` backdrop/focus trap, chart tooltips, and canvas live telemetry) lack `aria-live="polite"` announcements for rep counts and tracking loss.
   - `200%` browser zoom and high-contrast Windows mode have not been formally tested.
4. **Localhost Offline/Save Failure Feedback:** If FastAPI is unreachable on `END SESSION`, `handleCompleteAndSave` logs a console warning and navigates to `SessionSummaryPage` without alerting the user that the session was not saved to SQLite.
