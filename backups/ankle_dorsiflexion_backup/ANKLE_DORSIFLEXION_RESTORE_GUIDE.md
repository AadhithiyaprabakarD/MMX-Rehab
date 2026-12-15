# Ankle Dorsiflexion Backup & Restore Guide

Created: 2026-12-13

All pre-removal snapshots of the `ankle_dorsiflexion` exercise, kinematics config, diagnostic overlay, tests, and UI entries are backed up in this directory (`C:\Academics\XR Project\MMX\backups\ankle_dorsiflexion_backup\`):

- `exercises.ts` -> `SIX_CORE_EXERCISES.ankle_dorsiflexion`
- `patients.ts` -> Sarah Chen's `ankle_dorsiflexion` prescription and `romProgress` entry
- `poseLandmarks.ts` -> `ankle_dorsiflexion` synthetic simulation case
- `angles.ts` -> `EXERCISE_CONFIGS.ankle_dorsiflexion`, `SIDE_TRIPLETS.ankle_dorsiflexion`, `AnkleBaselineCalibrator`, `AnkleExcursionRepTracker`
- `phase1Integrity.test.ts` -> `'ankle_dorsiflexion'` entry in the 6-exercise integrity matrix
- `CameraViewport.tsx` -> `ankle_dorsiflexion` 2D sagittal calculation, edge-clip & ID-swap guards, calibration, and `AnkleExcursionRepTracker` wiring
- `SkeletonCanvas.tsx` -> lower-leg visibility floor, foot sole highlight, and `AnkleDiagnosticData` canvas HUD
- `ExerciseShowcase.tsx` -> `Ankle Dorsiflexion` showcase entry
- `LiveSessionPage.tsx` -> `EXERCISE_JOINT_CONFIG.ankle_dorsiflexion` and `minConfRequired`
- `ExerciseLibraryPage.tsx` -> `EXERCISE_CADENCE.ankle_dorsiflexion` and `'lower'` filter inclusion
- `ProgressPage.tsx` -> `EXERCISE_SERIES_COLORS.ankle_dorsiflexion` and `symmetryData` key

To restore `ankle_dorsiflexion`, re-add the `ankle_dorsiflexion` entries from these backed-up files into `frontend/src/`.
