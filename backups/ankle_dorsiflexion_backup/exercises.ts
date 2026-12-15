/**
 * MMX Kinematics Exercises
 * Exactly matched to MMX Python backend:
 * backend/mmx_kinematics/exercise_definitions.py
 * backend/mmx_kinematics/multi_joint_exercise.py
 */

export interface ExerciseDefinition {
  id: string;
  name: string;
  clinicalName: string;
  jointName: string;
  side: 'left' | 'right' | 'bilateral';
  proximalLandmark: string;
  jointLandmark: string;
  distalLandmark: string;
  startAngle: number;
  targetAngle: number;
  direction: 'increasing' | 'decreasing';
  tolerance: number; // ± degrees
  confirmationFrames: number;
  emaAlpha: number;
  targetZone: [number, number]; // [min, max]
  description: string;
  primaryPlane: 'Sagittal' | 'Frontal' | 'Transverse';
  compensatoryChecks: string[];
}

export const SIX_CORE_EXERCISES: Record<string, ExerciseDefinition> = {
  knee_flexion: {
    id: 'knee_flexion',
    name: 'Knee Flexion',
    clinicalName: 'Genu Flexio',
    jointName: 'Knee',
    side: 'right',
    proximalLandmark: 'HIP (23 / 24)',
    jointLandmark: 'KNEE (25 / 26)',
    distalLandmark: 'ANKLE (27 / 28)',
    startAngle: 170.0,
    targetAngle: 90.0,
    direction: 'decreasing',
    tolerance: 10.0,
    confirmationFrames: 2,
    emaAlpha: 0.65,
    targetZone: [80.0, 100.0],
    description: 'Active knee bend from terminal extension (~170°) toward 90° controlled flexion.',
    primaryPlane: 'Sagittal',
    compensatoryChecks: ['Trunk lateral lean', 'Pelvic tilt', 'Excessive hip abduction'],
  },
  squat: {
    id: 'squat',
    name: 'Squat',
    clinicalName: 'Bilateral Squat Kinematics',
    jointName: 'Bilateral Knees & Hips',
    side: 'bilateral',
    proximalLandmark: 'LEFT_HIP / RIGHT_HIP (23, 24)',
    jointLandmark: 'LEFT_KNEE / RIGHT_KNEE (25, 26)',
    distalLandmark: 'LEFT_ANKLE / RIGHT_ANKLE (27, 28)',
    startAngle: 170.0,
    targetAngle: 90.0,
    direction: 'decreasing',
    tolerance: 10.0,
    confirmationFrames: 2,
    emaAlpha: 0.65,
    targetZone: [80.0, 100.0],
    description: 'Multi-joint lower extremity descent from standing (~170°) to 90° knee flexion.',
    primaryPlane: 'Sagittal',
    compensatoryChecks: ['Knee valgus collapse', 'Asymmetric weight shift', 'Heel lift'],
  },
  hip_flexion: {
    id: 'hip_flexion',
    name: 'Hip Flexion',
    clinicalName: 'Coxae Flexio',
    jointName: 'Hip',
    side: 'right',
    proximalLandmark: 'SHOULDER (11 / 12)',
    jointLandmark: 'HIP (23 / 24)',
    distalLandmark: 'KNEE (25 / 26)',
    startAngle: 170.0,
    targetAngle: 90.0,
    direction: 'decreasing',
    tolerance: 10.0,
    confirmationFrames: 2,
    emaAlpha: 0.65,
    targetZone: [80.0, 100.0],
    description: 'Standing elevation of the femur from neutral (~170°) toward 90° hip flexion.',
    primaryPlane: 'Sagittal',
    compensatoryChecks: ['Lumbar hyperextension', 'Posterior pelvic tilt', 'Contralateral knee flexion'],
  },
  ankle_dorsiflexion: {
    id: 'ankle_dorsiflexion',
    name: 'Ankle Dorsiflexion',
    clinicalName: 'Talocrural Dorsiflexio',
    jointName: 'Ankle',
    side: 'right',
    proximalLandmark: 'KNEE (25 / 26)',
    jointLandmark: 'ANKLE (27 / 28)',
    distalLandmark: 'FOOT_INDEX (31 / 32)',
    startAngle: 105.0,
    targetAngle: 80.0,
    direction: 'decreasing',
    tolerance: 8.0,
    confirmationFrames: 2,
    emaAlpha: 0.65,
    targetZone: [72.0, 88.0],
    description: 'Dorsal excursion of the foot relative to the tibial axis (~105° neutral to 75°).',
    primaryPlane: 'Sagittal',
    compensatoryChecks: ['Foot eversion / pronation', 'Midfoot collapse', 'Knee hyperextension'],
  },
  shoulder_raise: {
    id: 'shoulder_raise',
    name: 'Shoulder Raise',
    clinicalName: 'Glenohumeral Abductio',
    jointName: 'Shoulder',
    side: 'right',
    proximalLandmark: 'HIP (23 / 24)',
    jointLandmark: 'SHOULDER (11 / 12)',
    distalLandmark: 'ELBOW (13 / 14)',
    startAngle: 20.0,
    targetAngle: 90.0,
    direction: 'increasing',
    tolerance: 10.0,
    confirmationFrames: 2,
    emaAlpha: 0.65,
    targetZone: [80.0, 100.0],
    description: 'Coronal or scapular plane elevation of the arm to shoulder height.',
    primaryPlane: 'Frontal',
    compensatoryChecks: ['Scapular elevation / shrugging', 'Trunk lateral flexion', 'Elbow flexion compensation'],
  },
  elbow_flexion: {
    id: 'elbow_flexion',
    name: 'Elbow Flexion',
    clinicalName: 'Cubiti Flexio',
    jointName: 'Elbow',
    side: 'right',
    proximalLandmark: 'SHOULDER (11 / 12)',
    jointLandmark: 'ELBOW (13 / 14)',
    distalLandmark: 'WRIST (15 / 16)',
    startAngle: 165.0,
    targetAngle: 60.0,
    direction: 'decreasing',
    tolerance: 10.0,
    confirmationFrames: 2,
    emaAlpha: 0.65,
    targetZone: [50.0, 70.0],
    description: 'Forearm flexion from full extension (~165°) toward 60° interior angle (120° clinical flexion).',
    primaryPlane: 'Sagittal',
    compensatoryChecks: ['Shoulder anterior flexion', 'Wrist hyperflexion', 'Humeral abduction'],
  },
};
