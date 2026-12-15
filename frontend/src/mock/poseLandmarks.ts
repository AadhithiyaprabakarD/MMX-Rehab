/**
 * MediaPipe 33-Landmark Pose Definition & Kinematic Interpolator
 * Exactly corresponds to:
 * - MediaPipe BlazePose 33 3D Keypoint Topology
 * - MMX landmark index mapping (landmarks.py, mediapipe_adapter.py)
 */

export interface Landmark {
  id: number;
  name: string;
  x: number; // 0..1 normalized viewport width
  y: number; // 0..1 normalized viewport height
  z: number; // relative depth
  visibility: number; // 0..1 confidence
}

// MediaPipe 33 Landmark indices
export const POSE_LANDMARKS = {
  NOSE: 0,
  LEFT_EYE_INNER: 1,
  LEFT_EYE: 2,
  LEFT_EYE_OUTER: 3,
  RIGHT_EYE_INNER: 4,
  RIGHT_EYE: 5,
  RIGHT_EYE_OUTER: 6,
  LEFT_EAR: 7,
  RIGHT_EAR: 8,
  MOUTH_LEFT: 9,
  MOUTH_RIGHT: 10,
  LEFT_SHOULDER: 11,
  RIGHT_SHOULDER: 12,
  LEFT_ELBOW: 13,
  RIGHT_ELBOW: 14,
  LEFT_WRIST: 15,
  RIGHT_WRIST: 16,
  LEFT_PINKY: 17,
  RIGHT_PINKY: 18,
  LEFT_INDEX: 19,
  RIGHT_INDEX: 20,
  LEFT_THUMB: 21,
  RIGHT_THUMB: 22,
  LEFT_HIP: 23,
  RIGHT_HIP: 24,
  LEFT_KNEE: 25,
  RIGHT_KNEE: 26,
  LEFT_ANKLE: 27,
  RIGHT_ANKLE: 28,
  LEFT_HEEL: 29,
  RIGHT_HEEL: 30,
  LEFT_FOOT_INDEX: 31,
  RIGHT_FOOT_INDEX: 32,
} as const;

// 33-landmark anatomical connections
export const POSE_CONNECTIONS: [number, number][] = [
  // Face
  [0, 1], [1, 2], [2, 3], [3, 7],
  [0, 4], [4, 5], [5, 6], [6, 8],
  [9, 10],
  // Shoulders & Torso
  [11, 12],
  [11, 23], [12, 24],
  [23, 24],
  // Left Arm
  [11, 13], [13, 15],
  [15, 17], [15, 19], [15, 21], [17, 19],
  // Right Arm
  [12, 14], [14, 16],
  [16, 18], [16, 20], [16, 22], [18, 20],
  // Left Leg
  [23, 25], [25, 27],
  [27, 29], [27, 31], [29, 31],
  // Right Leg
  [24, 26], [26, 28],
  [28, 30], [28, 32], [30, 32],
];

/**
 * Base neutral standing pose normalized coordinates (x: 0.5 center, y: 0.5 center)
 */
export function getBasePose(): Landmark[] {
  return [
    { id: 0, name: 'NOSE', x: 0.50, y: 0.16, z: 0.0, visibility: 0.99 },
    { id: 1, name: 'LEFT_EYE_INNER', x: 0.49, y: 0.15, z: -0.02, visibility: 0.98 },
    { id: 2, name: 'LEFT_EYE', x: 0.485, y: 0.15, z: -0.02, visibility: 0.98 },
    { id: 3, name: 'LEFT_EYE_OUTER', x: 0.48, y: 0.15, z: -0.02, visibility: 0.98 },
    { id: 4, name: 'RIGHT_EYE_INNER', x: 0.51, y: 0.15, z: -0.02, visibility: 0.98 },
    { id: 5, name: 'RIGHT_EYE', x: 0.515, y: 0.15, z: -0.02, visibility: 0.98 },
    { id: 6, name: 'RIGHT_EYE_OUTER', x: 0.52, y: 0.15, z: -0.02, visibility: 0.98 },
    { id: 7, name: 'LEFT_EAR', x: 0.465, y: 0.16, z: 0.05, visibility: 0.97 },
    { id: 8, name: 'RIGHT_EAR', x: 0.535, y: 0.16, z: 0.05, visibility: 0.97 },
    { id: 9, name: 'MOUTH_LEFT', x: 0.488, y: 0.18, z: -0.01, visibility: 0.98 },
    { id: 10, name: 'MOUTH_RIGHT', x: 0.512, y: 0.18, z: -0.01, visibility: 0.98 },
    // Shoulders
    { id: 11, name: 'LEFT_SHOULDER', x: 0.43, y: 0.24, z: 0.0, visibility: 0.99 },
    { id: 12, name: 'RIGHT_SHOULDER', x: 0.57, y: 0.24, z: 0.0, visibility: 0.99 },
    // Elbows
    { id: 13, name: 'LEFT_ELBOW', x: 0.39, y: 0.36, z: 0.02, visibility: 0.98 },
    { id: 14, name: 'RIGHT_ELBOW', x: 0.61, y: 0.36, z: 0.02, visibility: 0.98 },
    // Wrists
    { id: 15, name: 'LEFT_WRIST', x: 0.37, y: 0.47, z: 0.03, visibility: 0.97 },
    { id: 16, name: 'RIGHT_WRIST', x: 0.63, y: 0.47, z: 0.03, visibility: 0.97 },
    // Hands
    { id: 17, name: 'LEFT_PINKY', x: 0.36, y: 0.49, z: 0.04, visibility: 0.95 },
    { id: 18, name: 'RIGHT_PINKY', x: 0.64, y: 0.49, z: 0.04, visibility: 0.95 },
    { id: 19, name: 'LEFT_INDEX', x: 0.365, y: 0.50, z: 0.03, visibility: 0.95 },
    { id: 20, name: 'RIGHT_INDEX', x: 0.635, y: 0.50, z: 0.03, visibility: 0.95 },
    { id: 21, name: 'LEFT_THUMB', x: 0.375, y: 0.48, z: 0.02, visibility: 0.95 },
    { id: 22, name: 'RIGHT_THUMB', x: 0.625, y: 0.48, z: 0.02, visibility: 0.95 },
    // Hips
    { id: 23, name: 'LEFT_HIP', x: 0.455, y: 0.49, z: 0.0, visibility: 0.99 },
    { id: 24, name: 'RIGHT_HIP', x: 0.545, y: 0.49, z: 0.0, visibility: 0.99 },
    // Knees
    { id: 25, name: 'LEFT_KNEE', x: 0.45, y: 0.69, z: 0.01, visibility: 0.99 },
    { id: 26, name: 'RIGHT_KNEE', x: 0.55, y: 0.69, z: 0.01, visibility: 0.99 },
    // Ankles
    { id: 27, name: 'LEFT_ANKLE', x: 0.445, y: 0.88, z: 0.02, visibility: 0.99 },
    { id: 28, name: 'RIGHT_ANKLE', x: 0.555, y: 0.88, z: 0.02, visibility: 0.99 },
    // Feet
    { id: 29, name: 'LEFT_HEEL', x: 0.44, y: 0.90, z: 0.04, visibility: 0.96 },
    { id: 30, name: 'RIGHT_HEEL', x: 0.56, y: 0.90, z: 0.04, visibility: 0.96 },
    { id: 31, name: 'LEFT_FOOT_INDEX', x: 0.42, y: 0.92, z: -0.02, visibility: 0.96 },
    { id: 32, name: 'RIGHT_FOOT_INDEX', x: 0.58, y: 0.92, z: -0.02, visibility: 0.96 },
  ];
}

/**
 * Generate animated pose landmarks for a specific exercise given a cycle progress (0..1)
 */
export function computeExercisePose(
  exerciseId: string,
  progress: number, // 0..1 (sine smoothed cycle)
  hasDeviation: boolean = false
): {
  landmarks: Landmark[];
  rawAngle: number;
  filteredAngle: number;
  activeJointId: number;
  proximalId: number;
  distalId: number;
  deviationDetected: boolean;
  deviationMessage?: string;
} {
  const landmarks = getBasePose();
  let rawAngle = 0;
  let activeJointId = 25; // default knee
  let proximalId = 23;
  let distalId = 27;
  let deviationDetected = hasDeviation;
  let deviationMessage: string | undefined;

  // Add micro pseudo-random sensor jitter matching camera noise
  const jitter = (Math.sin(Date.now() / 60) * 0.8 + Math.cos(Date.now() / 95) * 0.5);

  switch (exerciseId) {
    case 'knee_flexion': {
      activeJointId = POSE_LANDMARKS.LEFT_KNEE;
      proximalId = POSE_LANDMARKS.LEFT_HIP;
      distalId = POSE_LANDMARKS.LEFT_ANKLE;
      // Start 15°, Target 110°
      const targetDelta = 110.0 - 15.0;
      const nominalAngle = 15.0 + targetDelta * progress;
      rawAngle = Number((nominalAngle + jitter).toFixed(1));

      // Kinematic transformation of tibia & foot backward
      const rad = ((180 - rawAngle) * Math.PI) / 180;
      const tibiaLen = 0.19;
      // Knee landmark
      landmarks[25].x = 0.45 - progress * 0.035;
      landmarks[25].y = 0.69 - progress * 0.02;
      // Ankle rotates posteriorly with knee flexion
      landmarks[27].x = landmarks[25].x - Math.sin(rad * 0.85) * tibiaLen * 0.7;
      landmarks[27].y = landmarks[25].y + Math.cos(rad * 0.85) * tibiaLen;
      landmarks[29].x = landmarks[27].x - 0.01;
      landmarks[29].y = landmarks[27].y + 0.02;
      landmarks[31].x = landmarks[27].x - 0.03;
      landmarks[31].y = landmarks[27].y + 0.04;

      if (hasDeviation) {
        // Knee valgus inward collapse
        landmarks[25].x += 0.045;
        deviationMessage = 'KNEE VALGUS DETECTED: Keep knee aligned over 2nd toe';
      }
      break;
    }

    case 'squat': {
      activeJointId = POSE_LANDMARKS.LEFT_KNEE;
      proximalId = POSE_LANDMARKS.LEFT_HIP;
      distalId = POSE_LANDMARKS.LEFT_ANKLE;
      // Start 15°, Target 90°
      const nominalAngle = 15.0 + (90.0 - 15.0) * progress;
      rawAngle = Number((nominalAngle + jitter).toFixed(1));

      const dropY = progress * 0.13;
      // Hips drop
      landmarks[23].y += dropY;
      landmarks[24].y += dropY;
      // Torso slight forward incline
      landmarks[11].y += dropY * 0.8;
      landmarks[12].y += dropY * 0.8;
      landmarks[0].y += dropY * 0.8;
      // Knees flex outward/forward
      landmarks[25].y += dropY * 0.4;
      landmarks[26].y += dropY * 0.4;
      landmarks[25].x -= progress * 0.025;
      landmarks[26].x += progress * 0.025;

      if (hasDeviation) {
        // Asymmetric hip tilt
        landmarks[23].y += 0.035;
        deviationMessage = 'PELVIC TILT: Distribute bodyweight equally across both heels';
      }
      break;
    }

    case 'hip_flexion': {
      activeJointId = POSE_LANDMARKS.LEFT_HIP;
      proximalId = POSE_LANDMARKS.LEFT_SHOULDER;
      distalId = POSE_LANDMARKS.LEFT_KNEE;
      // Start 0°, Target 90°
      const nominalAngle = 0.0 + (90.0 - 0.0) * progress;
      rawAngle = Number((nominalAngle + jitter).toFixed(1));

      // Knee lifts upward toward chest
      const lift = progress * 0.18;
      landmarks[25].y -= lift;
      landmarks[25].x -= progress * 0.04;
      landmarks[27].y -= lift * 0.85;
      landmarks[27].x -= progress * 0.04;
      landmarks[29].y -= lift * 0.85;
      landmarks[31].y -= lift * 0.85;

      if (hasDeviation) {
        // Lumbar hyperextension / lean back
        landmarks[11].x += 0.03;
        landmarks[12].x += 0.03;
        deviationMessage = 'TRUNK LEAN: Maintain upright spine, avoid leaning backward';
      }
      break;
    }

    case 'ankle_dorsiflexion': {
      activeJointId = POSE_LANDMARKS.LEFT_ANKLE;
      proximalId = POSE_LANDMARKS.LEFT_KNEE;
      distalId = POSE_LANDMARKS.LEFT_FOOT_INDEX;
      // Start 105°, Target 75° (decreasing)
      const nominalAngle = 105.0 - (105.0 - 75.0) * progress;
      rawAngle = Number((nominalAngle + jitter).toFixed(1));

      // Foot index lifts upward toward shin
      const toeLift = progress * 0.055;
      landmarks[31].y -= toeLift;
      landmarks[31].x += toeLift * 0.4;

      if (hasDeviation) {
        landmarks[31].x += 0.04;
        deviationMessage = 'EXCESSIVE PRONATION: Keep foot in neutral sagittal alignment';
      }
      break;
    }

    case 'shoulder_raise': {
      activeJointId = POSE_LANDMARKS.RIGHT_SHOULDER;
      proximalId = POSE_LANDMARKS.RIGHT_HIP;
      distalId = POSE_LANDMARKS.RIGHT_ELBOW;
      // Start 20°, Target 90°
      const nominalAngle = 20.0 + (90.0 - 20.0) * progress;
      rawAngle = Number((nominalAngle + jitter).toFixed(1));

      // Abduction rotation of right arm
      const armRad = (rawAngle * Math.PI) / 180;
      const upperArmLen = 0.16;
      const forearmLen = 0.14;
      // Elbow abducts outward and upward
      landmarks[14].x = landmarks[12].x + Math.sin(armRad) * upperArmLen;
      landmarks[14].y = landmarks[12].y + Math.cos(armRad) * upperArmLen;
      // Wrist follows
      landmarks[16].x = landmarks[14].x + Math.sin(armRad) * forearmLen;
      landmarks[16].y = landmarks[14].y + Math.cos(armRad) * forearmLen;
      landmarks[18].x = landmarks[16].x + 0.01;
      landmarks[18].y = landmarks[16].y + 0.02;
      landmarks[20].x = landmarks[16].x + 0.01;
      landmarks[20].y = landmarks[16].y + 0.025;

      if (hasDeviation) {
        // Scapular shrugging (shoulder elevates)
        landmarks[12].y -= 0.03;
        deviationMessage = 'SCAPULAR SHRUG: Relax trapezius; do not hike your shoulder';
      }
      break;
    }

    case 'elbow_flexion': {
      activeJointId = POSE_LANDMARKS.RIGHT_ELBOW;
      proximalId = POSE_LANDMARKS.RIGHT_SHOULDER;
      distalId = POSE_LANDMARKS.RIGHT_WRIST;
      // Start 20°, Target 120°
      const nominalAngle = 20.0 + (120.0 - 20.0) * progress;
      rawAngle = Number((nominalAngle + jitter).toFixed(1));

      // Forearm curls toward shoulder
      const curlRad = ((180 - rawAngle) * Math.PI) / 180;
      const forearmLen = 0.15;
      landmarks[16].x = landmarks[14].x - Math.sin(curlRad * 0.9) * forearmLen * 0.7;
      landmarks[16].y = landmarks[14].y - Math.cos(curlRad * 0.9) * forearmLen;
      landmarks[18].x = landmarks[16].x - 0.01;
      landmarks[18].y = landmarks[16].y - 0.02;
      landmarks[20].x = landmarks[16].x - 0.015;
      landmarks[20].y = landmarks[16].y - 0.025;

      if (hasDeviation) {
        // Anterior humeral flare
        landmarks[14].x += 0.045;
        deviationMessage = 'ELBOW FLARING: Pin upper arm against your torso';
      }
      break;
    }
  }

  // Calculate simulated EMA filtered angle (smooth attenuation)
  const filteredAngle = Number(
    (rawAngle * 0.1 + (rawAngle - jitter * 0.8) * 0.9).toFixed(1)
  );

  return {
    landmarks,
    rawAngle,
    filteredAngle,
    activeJointId,
    proximalId,
    distalId,
    deviationDetected,
    deviationMessage,
  };
}
