# MMX Frontend Architecture

## Stack
| Concern | Technology |
|---------|-----------|
| Framework | React 18 + Vite + TypeScript |
| Styling | Tailwind CSS |
| Icons | Lucide React |
| Routing | React Router v6 |
| Global State | Zustand |
| Analytics Charts | Recharts |
| 3D / Shader Effects | Three.js (Phase 5 XR only) |
| Skeleton Overlay | HTML Canvas API |
| Camera | MediaDevices API (`getUserMedia`) |
| HTTP Client | Axios (REST to FastAPI) |

---

## Directory Layout

```
frontend/
├── public/
│   └── favicon.svg
├── src/
│   ├── api/                    # API service layer (Phase 8)
│   │   ├── client.ts           # Axios instance + base URL
│   │   ├── sessions.ts         # /sessions CRUD
│   │   ├── exercises.ts        # /exercises list
│   │   └── health.ts           # /health check
│   ├── components/
│   │   ├── ui/                 # Primitives: Button, Card, Badge, Input…
│   │   ├── layout/             # Sidebar, TopBar, PageWrapper
│   │   ├── camera/             # CameraPreview, CameraSelector, PermissionGate
│   │   ├── skeleton/           # SkeletonCanvas, JointLabel, AngleArc
│   │   ├── feedback/           # FeedbackBanner, VoiceGuide, PoseQualityBadge
│   │   └── charts/             # ROMChart, RepCounter, ProgressLine
│   ├── pages/
│   │   ├── LandingPage.tsx
│   │   ├── auth/
│   │   │   ├── LoginPage.tsx
│   │   │   └── RegisterPage.tsx
│   │   ├── patient/
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── ExerciseLibraryPage.tsx
│   │   │   ├── ExerciseDetailPage.tsx
│   │   │   ├── CameraSetupPage.tsx
│   │   │   ├── LiveRehabPage.tsx
│   │   │   ├── SessionReportPage.tsx
│   │   │   └── ProgressPage.tsx
│   │   ├── therapist/
│   │   │   ├── TherapistDashboard.tsx
│   │   │   ├── PatientListPage.tsx
│   │   │   └── SessionReviewPage.tsx
│   │   └── ProfilePage.tsx
│   ├── stores/
│   │   ├── authStore.ts
│   │   ├── sessionStore.ts
│   │   └── cameraStore.ts
│   ├── hooks/
│   │   ├── useCamera.ts
│   │   ├── useSkeletonCanvas.ts
│   │   └── useMMXSession.ts
│   ├── types/
│   │   ├── backend.ts          # Typed API response shapes
│   │   ├── exercise.ts
│   │   └── session.ts
│   ├── data/
│   │   └── mockData.ts         # Realistic mock data for pre-integration phases
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css               # Tailwind directives + CSS variables
├── index.html
├── vite.config.ts
├── tailwind.config.ts
├── tsconfig.json
└── package.json
```

---

## Page Hierarchy & Routes

```
/                       → LandingPage
/login                  → LoginPage
/register               → RegisterPage

/dashboard              → PatientDashboardPage
/exercises              → ExerciseLibraryPage
/exercises/:id          → ExerciseDetailPage
/exercises/:id/setup    → CameraSetupPage
/exercises/:id/live     → LiveRehabPage
/sessions/:id/report    → SessionReportPage
/progress               → ProgressPage
/profile                → ProfilePage

/therapist              → TherapistDashboardPage
/therapist/patients     → PatientListPage
/therapist/patients/:id → PatientDetailPage
/therapist/sessions/:id → SessionReviewPage
```

---

## Backend API Map

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Backend health check |
| `/exercises` | GET | List all exercise IDs (single + multi-joint) |
| `/sessions` | POST | Create a new exercise session |
| `/sessions/{id}` | GET | Get session status (reps, ROM, feedback) |
| `/sessions/{id}/frame` | POST | Submit one JPEG frame, receive exercise result |
| `/sessions/{id}/video` | POST | Submit full video file for batch processing |
| `/sessions/{id}/reset` | POST | Reset session counters |
| `/sessions/{id}` | DELETE | End and discard session |

### Frame Response Shape (`POST /sessions/{id}/frame`)
```ts
{
  valid: boolean,
  reason?: string,       // when valid === false
  exercise: string,
  repetitions: number,
  current_angle: number,
  min_angle: number,
  max_angle: number,
  rom: number,
  target_reached: boolean,
  feedback: string,
  mmx_valid: boolean,
  // landmark positions (image-space) for skeleton overlay:
  image_landmarks?: Array<{ x: number; y: number; z: number; visibility: number }>
}
```

---

## Available Exercises (from backend)

### Single-joint
| ID | Name | Joint | Side | Start → Target |
|----|------|-------|------|----------------|
| `left_knee_flexion` | Knee Flexion | Knee | Left | 15° → 110° |
| `right_knee_flexion` | Knee Flexion | Knee | Right | 15° → 110° |
| `left_elbow_flexion` | Elbow Flexion | Elbow | Left | 20° → 120° |
| `right_elbow_flexion` | Elbow Flexion | Elbow | Right | 20° → 120° |
| `left_shoulder_raise` | Shoulder Raise | Shoulder | Left | 20° → 90° |
| `right_shoulder_raise` | Shoulder Raise | Shoulder | Right | 20° → 90° |
| `left_hip_flexion` | Hip Flexion | Hip | Left | 0° → 90° |
| `right_hip_flexion` | Hip Flexion | Hip | Right | 0° → 90° |
| `left_ankle_movement` | Ankle Movement | Ankle | Left | 170° → 120° |
| `right_ankle_movement` | Ankle Movement | Ankle | Right | 170° → 120° |

### Multi-joint
| ID | Name | Primary Joint |
|----|------|--------------|
| `left_squat` | Squat | Left Knee |
| `right_squat` | Squat | Right Knee |

---

## Design System Tokens

```
Colors:
  --bg-deep:       #0a0f1e   (page background)
  --bg-panel:      #111827   (cards, sidebar)
  --bg-surface:    #1e2a3a   (inputs, hover)
  --accent-cyan:   #06b6d4   (tracking, AI elements)
  --accent-teal:   #0d9488   (secondary accent)
  --success:       #22c55e   (rep complete, good ROM)
  --warning:       #f59e0b   (posture correction)
  --error:         #ef4444   (permission denied, error)
  --text-primary:  #f1f5f9
  --text-muted:    #94a3b8

Fonts:
  --font-display:  'Inter', system-ui (headings)
  --font-mono:     'JetBrains Mono' (angle values)

Spacing: Tailwind 4-unit scale (4px base)
Border radius: 8px cards, 4px inputs, full pills
```

---

## XR Camera + Skeleton Architecture

```
<LiveRehabPage>
  ├── <video> (live camera feed, hidden)
  ├── <canvas> (skeleton overlay, same dimensions, absolute positioned)
  │     ├── Joint circles (MediaPipe landmark positions)
  │     ├── Bone lines (landmark connections)
  │     ├── Angle arcs (joint angle visualizations)
  │     └── Angle labels (numeric °, monospace font)
  └── <HUD overlay> (reps, timer, feedback banner)

Frame loop:
  1. requestAnimationFrame draws video frame to offscreen canvas
  2. Canvas.toBlob() → JPEG → POST /sessions/{id}/frame
  3. Response → update skeleton canvas + HUD state
  4. Repeat
```

---

## State Management (Zustand)

```ts
authStore     → { user, role, token, login(), logout() }
sessionStore  → { sessionId, exercise, reps, angle, rom, feedback, status }
cameraStore   → { stream, deviceId, facingMode, devices[], permission }
```


---

## Implemented Page & Backend Integration Architecture (Current)
- **Active Pages (`frontend/src/pages/`)**:
  - `LiveSessionPage.tsx`: Client-side `@mediapipe/tasks-vision` + `OneEuroFilter3D` + 3D world-vector kinematics (`src/lib/pose/*`), recording peak ROM, reps, duration, `start_time`, form quality, and angle series to FastAPI `POST /reports`.
  - `PatientDashboardPage.tsx`: Syncs with `/health` and `/reports` for live session counts, ROM telemetry, and weekly activity.
  - `ExerciseLibraryPage.tsx`: Syncs with `/exercises` and `/reports` for backend model coverage and per-protocol SQLite records.
  - `SessionSummaryPage.tsx`: Displays live `CompletedSessionReport` or selected SQLite `/reports` records with dynamic movement observations and JSON export.
  - `ProgressPage.tsx`: Plots chronological SQLite `/reports` ROM trajectories and Left vs Right bilateral comparisons.
  - `PhysioDashboardPage.tsx`: Combines patient roster, prescribed protocols, live SQLite session log, and threshold controls.
  - `LandingPage.tsx`: Editorial overview with `LiveSkeletonSimulator` and direct route launchers.
- **API Client (`frontend/src/services/mmxApi.ts`)**: Connects to FastAPI (`http://localhost:8000`) for `/health`, `/exercises`, `/sessions`, and `/reports`.
