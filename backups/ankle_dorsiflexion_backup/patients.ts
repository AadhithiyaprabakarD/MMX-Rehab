/**
 * MMX Clinical Patient & Physiotherapist Mock Data
 * Realistic orthopedic rehabilitation caseload data
 */

export interface Patient {
  id: string;
  name: string;
  age: number;
  gender: string;
  diagnosis: string;
  postOpWeek: number;
  attendingPhysio: string;
  prescribedExercises: PrescribedExercise[];
  status: 'on_track' | 'needs_attention' | 'completed';
  statusReason?: string;
  adherenceRate: number; // percentage
  currentStreakDays: number;
  lastSessionDate: string;
  romHistory: {
    exerciseId: string;
    baseline: number;
    current: number;
    target: number;
    unit: string;
  }[];
}

export interface PrescribedExercise {
  exerciseId: string;
  exerciseName: string;
  side: 'left' | 'right' | 'bilateral';
  targetAngle: number;
  targetReps: number;
  sets: number;
  tempoSeconds: number; // seconds per repetition
  tolerance: number; // ± degrees
  frequencyPerWeek: number;
  completedThisWeek: number;
}

export const MOCK_PATIENTS: Patient[] = [
  {
    id: 'pt-001',
    name: 'Sarah Chen',
    age: 28,
    gender: 'Female',
    diagnosis: 'Left Anterior Cruciate Ligament (ACL) Reconstruction (Hamstring Autograft)',
    postOpWeek: 6,
    attendingPhysio: 'Dr. Aris Thorne, PT, DPT',
    status: 'on_track',
    adherenceRate: 94,
    currentStreakDays: 5,
    lastSessionDate: 'Today, 09:15 AM',
    prescribedExercises: [
      {
        exerciseId: 'knee_flexion',
        exerciseName: 'Knee Flexion (Left)',
        side: 'left',
        targetAngle: 110.0,
        targetReps: 10,
        sets: 3,
        tempoSeconds: 4,
        tolerance: 5.0,
        frequencyPerWeek: 5,
        completedThisWeek: 4,
      },
      {
        exerciseId: 'squat',
        exerciseName: 'Bilateral Squat',
        side: 'bilateral',
        targetAngle: 90.0,
        targetReps: 12,
        sets: 3,
        tempoSeconds: 5,
        tolerance: 5.0,
        frequencyPerWeek: 4,
        completedThisWeek: 3,
      },
      {
        exerciseId: 'ankle_dorsiflexion',
        exerciseName: 'Ankle Dorsiflexion (Left)',
        side: 'left',
        targetAngle: 120.0,
        targetReps: 15,
        sets: 2,
        tempoSeconds: 3,
        tolerance: 5.0,
        frequencyPerWeek: 5,
        completedThisWeek: 5,
      },
    ],
    romHistory: [
      { exerciseId: 'knee_flexion', baseline: 45.0, current: 98.5, target: 110.0, unit: 'deg' },
      { exerciseId: 'squat', baseline: 30.0, current: 82.0, target: 90.0, unit: 'deg' },
      { exerciseId: 'ankle_dorsiflexion', baseline: 145.0, current: 124.0, target: 120.0, unit: 'deg' },
    ],
  },
  {
    id: 'pt-002',
    name: 'Marcus Vance',
    age: 54,
    gender: 'Male',
    diagnosis: 'Right Total Hip Arthroplasty (Direct Anterior Approach)',
    postOpWeek: 4,
    attendingPhysio: 'Dr. Aris Thorne, PT, DPT',
    status: 'needs_attention',
    statusReason: 'Trunk compensation during hip flexion; plateau at 78°',
    adherenceRate: 72,
    currentStreakDays: 2,
    lastSessionDate: 'Yesterday, 04:30 PM',
    prescribedExercises: [
      {
        exerciseId: 'hip_flexion',
        exerciseName: 'Hip Flexion (Right)',
        side: 'right',
        targetAngle: 90.0,
        targetReps: 10,
        sets: 3,
        tempoSeconds: 4,
        tolerance: 5.0,
        frequencyPerWeek: 4,
        completedThisWeek: 2,
      },
      {
        exerciseId: 'squat',
        exerciseName: 'Box Squat',
        side: 'bilateral',
        targetAngle: 85.0,
        targetReps: 10,
        sets: 3,
        tempoSeconds: 5,
        tolerance: 5.0,
        frequencyPerWeek: 3,
        completedThisWeek: 1,
      },
    ],
    romHistory: [
      { exerciseId: 'hip_flexion', baseline: 35.0, current: 78.0, target: 90.0, unit: 'deg' },
      { exerciseId: 'squat', baseline: 40.0, current: 74.0, target: 85.0, unit: 'deg' },
    ],
  },
  {
    id: 'pt-003',
    name: 'Elena Rostova',
    age: 36,
    gender: 'Female',
    diagnosis: 'Right Supraspinatus Tendon Repair (Subacromial Decompression)',
    postOpWeek: 8,
    attendingPhysio: 'Dr. Clara Morales, PT',
    status: 'on_track',
    adherenceRate: 98,
    currentStreakDays: 9,
    lastSessionDate: 'Today, 08:00 AM',
    prescribedExercises: [
      {
        exerciseId: 'shoulder_raise',
        exerciseName: 'Scapular Shoulder Raise (Right)',
        side: 'right',
        targetAngle: 90.0,
        targetReps: 12,
        sets: 3,
        tempoSeconds: 4,
        tolerance: 5.0,
        frequencyPerWeek: 5,
        completedThisWeek: 5,
      },
      {
        exerciseId: 'elbow_flexion',
        exerciseName: 'Elbow Flexion (Right)',
        side: 'right',
        targetAngle: 120.0,
        targetReps: 12,
        sets: 3,
        tempoSeconds: 3,
        tolerance: 5.0,
        frequencyPerWeek: 5,
        completedThisWeek: 5,
      },
    ],
    romHistory: [
      { exerciseId: 'shoulder_raise', baseline: 30.0, current: 88.0, target: 90.0, unit: 'deg' },
      { exerciseId: 'elbow_flexion', baseline: 65.0, current: 118.0, target: 120.0, unit: 'deg' },
    ],
  },
];
