# MMX — Mathematical Movement Experience

**A camera-based physical rehabilitation and biomechanics web application.**

MMX uses a standard webcam or smartphone camera to support movement tracking and rehabilitation workflows. It combines browser-side human pose estimation, joint-angle kinematics, signal filtering, repetition tracking, real-time movement feedback, and clinical progress reporting.

- **Live Web App:** https://mmx-rehab.vercel.app
- **GitHub Repository:** https://github.com/AadhithiyaPrabakarD/MMX-Rehab

---

## Table of Contents

- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Supported Exercises](#supported-exercises)
- [Application Screens](#application-screens)
- [Local Development](#local-development)
- [Deployment](#deployment)
- [Documentation](#documentation)
- [Validation and Limitations](#validation-and-limitations)

---

## System Architecture

The application is organized into three main areas: browser-side pose processing, authentication and access, and backend persistence/reporting.

```mermaid
flowchart TD
    subgraph Client["Browser Client (React + TypeScript + Vite)"]
        Cam["Device Webcam (640x480 @ 30fps)"] --> Detector["BrowserPoseDetector (MediaPipe Pose Landmarker Lite - GPU/CPU)"]
        Detector --> Landmarks["33 Image & World Landmarks"]
        Landmarks --> Filter3D["LandmarkStreamFilter (OneEuroFilter3D)"]
        Filter3D --> Angles["Joint Angle Engine (3D Vector / 2D Aspect-Corrected)"]
        Angles --> Gate["MeasurementQualityGate (4-State Validity Gate)"]
        Gate --> AngleFilter["JointAngleFilter (0.35° Deadband)"]
        AngleFilter --> RepTracker["RepetitionTracker / TwoStepShoulderTracker"]
        Filter3D --> Bio["ExerciseBiofeedbackAnalyzer (Form & Compensation)"]
        Filter3D --> Canvas["SkeletonCanvas (HTML5 2D Overlay + Angle Arc)"]
        RepTracker --> HUD["TelemetryHUD, ROMGauge & SignalChart"]
        Bio --> HUD
    end

    subgraph Auth["Authentication & Access"]
        RoleModal["RoleSelectModal (Guest Mode / Patient / Clinician)"] --> Supabase["Supabase Auth (6-Digit Email OTP + Profiles RLS)"]
    end

    subgraph Backend["FastAPI Backend & Persistence"]
        API["FastAPI REST API (Rate Limiter, Security Headers, CORS)"] --> DB["SQLite Database (mmx_sessions.db)"]
        HUD -->|"POST /reports (Live Webcam Only)"| API
        API -->|"GET /reports & /exercises"| Views["Dashboard, Summary, Progress, Clinician & Library"]
    end

    RoleModal --> Views
```

### Processing Pipeline

1. **Camera input:** Captures movement through a device webcam.
2. **Pose estimation:** MediaPipe Pose Landmarker detects 33 image and world landmarks in the browser.
3. **Landmark filtering:** `OneEuroFilter3D` smooths landmark streams.
4. **Kinematics:** The joint-angle engine uses 3D vector calculations or aspect-corrected 2D calculations, depending on the exercise implementation.
5. **Measurement quality:** `MeasurementQualityGate` applies a four-state validity gate before measurements are used downstream.
6. **Angle and repetition processing:** `JointAngleFilter` applies a `0.35°` deadband, followed by exercise-specific repetition tracking.
7. **Feedback and visualization:** The application renders the skeleton overlay, angle arc, repetition telemetry, ROM information, and form feedback.
8. **Persistence and reporting:** Session reports are sent to the FastAPI backend and made available to the application views.

---

## Technology Stack

| Layer | Technologies / Components |
|---|---|
| **Frontend** | React, TypeScript, Vite, Tailwind CSS, Recharts, HTML5 Canvas |
| **Pose Engine** | `@mediapipe/tasks-vision`, 33 landmarks, GPU WebGL with CPU fallback, adaptive pacing |
| **Signal Filtering** | `OneEuroFilter3D`, `JointAngleFilter` (`0.35°` deadband), four-state `MeasurementQualityGate` |
| **Authentication** | Supabase Auth, 6-digit email OTP verification, Guest Mode |
| **Backend** | Python, FastAPI, Uvicorn, SQLite, sliding-window rate limiting |

---

## Supported Exercises

1. **Knee Flexion** — Left / Right
2. **Squat** — Bilateral
3. **Hip Flexion** — Left / Right
4. **Shoulder Raise** — Left / Right, with two-stage progression
5. **Elbow Flexion** — Left / Right, with a `30°` interior target angle

> **Ankle Dorsiflexion:** Currently archived in [`backups/ankle_dorsiflexion_backup/`](backups/ankle_dorsiflexion_backup/ANKLE_DORSIFLEXION_RESTORE_GUIDE.md) pending side-camera foot/toe validation. It is not listed as an active supported exercise.

---

## Application Screens

The following showcase covers the primary application workflows.

### 1. Live Rehabilitation Session
Real-time kinematic skeleton overlay, joint-angle arc, repetition counter, set progression, voice cues, form feedback, and live ROM/signal telemetry.

![MMX Live Rehabilitation Session](docs/assets/screenshots/01_live_session.png)

### 2. Patient Dashboard
Personal rehabilitation workspace with prescribed routine, adherence tracking, weekly activity, and recent session records.

![MMX Patient Dashboard](docs/assets/screenshots/02_dashboard.png)

### 3. Session Summary
Session debrief with key performance indicators, repetition breakdown, and joint-angle trajectory chart.

![MMX Session Summary](docs/assets/screenshots/03_summary.png)

### 4. Progress and Joint Mobility Trends
Longitudinal range-of-motion progression across exercises and bilateral Left/Right comparison.

![MMX Progress and Analytics](docs/assets/screenshots/04_progress.png)

### 5. Exercise Library
Physiotherapy protocol catalogue with anatomical landmark blueprint, target angles, and compensatory checks.

![MMX Exercise Library](docs/assets/screenshots/05_library.png)

### 6. Product Overview
Product introduction with editorial hero, interactive kinematic preview, and supported rehabilitation protocols.

![MMX Product Overview](docs/assets/screenshots/06_overview.png)

### 7. Clinician Station
Physiotherapist-gated workspace (`PhysioDashboardPage`) for patient roster inspection, rehabilitation prescriptions, target thresholds, and session history review.

---

## Local Development

### Prerequisites

- Node.js and npm
- Python
- Git
- A Supabase project for authentication
- A webcam or camera-enabled device for live pose tracking

### 1. Frontend

From the project root, copy the frontend environment template:

```powershell
Copy-Item frontend/.env.example frontend/.env
```

Configure `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_SUPABASE_URL=https://your-project-ref.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=your-supabase-publishable-key
```

Install dependencies and start the development server:

```bash
cd frontend
npm install
npm run dev
```

Run frontend tests and create a production build:

```bash
npx vitest run
npm run build
```

### 2. Backend

Copy the backend environment template:

```powershell
Copy-Item backend/.env.example backend/.env
```

Configure `backend/.env`, including:

- `MMX_AUTH_SECRET`
- `MMX_ALLOWED_ORIGINS`
- Optional SMTP and Supabase variables, where required by your configuration

From the project root, start FastAPI:

```bash
uvicorn backend.api.main:app --host 0.0.0.0 --port 8000
```

On Windows, the provided startup script can also be used:

```powershell
.\backend\start_server.bat
```

Do not commit `.env` files or real credentials. Use the `.env.example` files as templates and supply environment-specific values locally or through the deployment platform.

---

## Deployment

### Frontend — Vercel
The frontend is deployed at https://mmx-rehab.vercel.app using [`frontend/vercel.json`](frontend/vercel.json).

Configure these environment variables in Vercel project settings:
- `VITE_API_BASE_URL` (pointing to your deployed FastAPI backend, not `localhost`)
- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_PUBLISHABLE_KEY`

### Backend — Docker
The repository includes a root-level [`Dockerfile`](Dockerfile) for backend deployment. Mount persistent storage at `/app/data` so the SQLite database persists beyond the container lifecycle.

See [`docs/MMX_DEPLOYMENT_GUIDE.md`](docs/MMX_DEPLOYMENT_GUIDE.md) for Supabase URL configuration and HTTPS headers.

---

## Documentation

- [`PROJECT_STATUS.md`](PROJECT_STATUS.md) — Current implementation and integration status
- [`FRONTEND_ARCHITECTURE.md`](FRONTEND_ARCHITECTURE.md) — Frontend layout and design system
- [`docs/MMX_TECHNICAL_AUDIT.md`](docs/MMX_TECHNICAL_AUDIT.md) — System architecture and engineering audit
- [`docs/MMX_BIOMECHANICAL_VALIDATION.md`](docs/MMX_BIOMECHANICAL_VALIDATION.md) — Joint-angle formulas and exercise validation
- [`docs/MMX_CROSS_DEVICE_MATRIX.md`](docs/MMX_CROSS_DEVICE_MATRIX.md) — Cross-device performance safeguards and test matrix
- [`docs/MMX_GONIOMETER_BENCHMARK_PROTOCOL.md`](docs/MMX_GONIOMETER_BENCHMARK_PROTOCOL.md) — Physical goniometer validation protocol
- [`docs/MMX_RECOMMENDED_ROADMAP.md`](docs/MMX_RECOMMENDED_ROADMAP.md) — Recommended development roadmap
- [`docs/MMX_DEPLOYMENT_GUIDE.md`](docs/MMX_DEPLOYMENT_GUIDE.md) — Deployment and configuration guidance

---

## Validation and Limitations

MMX is a camera-based rehabilitation and biomechanics development project. Pose-estimation output and calculated joint angles can be affected by camera placement, body visibility, occlusion, landmark confidence, perspective, and exercise-specific measurement geometry.

- The active exercise list excludes ankle dorsiflexion while its side-camera foot/toe measurement is being validated.
- Joint-angle estimates should not be treated as clinically validated measurements solely on the basis of software testing.
- Goniometer-based and physiotherapist-led validation is required before making clinical accuracy or treatment-effectiveness claims.
- MMX is a technical rehabilitation support prototype and is not a substitute for assessment, diagnosis, or treatment by a qualified healthcare professional.

---

## License

No license is specified in this repository. All rights reserved unless a license is added by the project owner.
