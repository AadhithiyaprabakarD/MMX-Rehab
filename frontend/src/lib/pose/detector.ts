/**
 * Browser-side MediaPipe Pose Landmarker Engine
 * Powered by @mediapipe/tasks-vision
 *
 * Characteristics:
 * - RunningMode: VIDEO (temporal context enabled across frames)
 * - Delegate: GPU (WebGL acceleration with graceful CPU fallback)
 * - Zero network round-trip for pose telemetry
 */

import { FilesetResolver, PoseLandmarker } from '@mediapipe/tasks-vision';
import type { LandmarkPoint, PoseFrameResult } from './types.ts';

export class BrowserPoseDetector {
  private landmarker: PoseLandmarker | null = null;
  private isInitializing = false;
  private lastVideoTimestamp = -1;
  private activeDelegate: 'GPU' | 'CPU' = 'GPU';

  async initialize(modelPreference: 'lite' | 'full' = 'lite'): Promise<void> {
    if (this.landmarker || this.isInitializing) return;
    this.isInitializing = true;

    try {
      // 1. Resolve WASM assets (try local /wasm first, fallback to CDN)
      let visionWasm;
      try {
        visionWasm = await FilesetResolver.forVisionTasks('/wasm');
      } catch (wasmErr) {
        console.warn('Local WASM loading failed, falling back to CDN:', wasmErr);
        visionWasm = await FilesetResolver.forVisionTasks(
          'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm'
        );
      }

      // 2. Select model path
      const modelPath =
        modelPreference === 'lite'
          ? '/models/pose_landmarker_lite.task'
          : '/models/pose_landmarker_full.task';

      // 3. Attempt GPU initialization first
      try {
        this.landmarker = await PoseLandmarker.createFromOptions(visionWasm, {
          baseOptions: {
            modelAssetPath: modelPath,
            delegate: 'GPU',
          },
          runningMode: 'VIDEO',
          numPoses: 1,
          minPoseDetectionConfidence: 0.40,
          minPosePresenceConfidence: 0.40,
          minTrackingConfidence: 0.40,
          outputSegmentationMasks: false,
        });
        this.activeDelegate = 'GPU';
        console.log(`[MMX Pose] Initialized with GPU delegate using ${modelPath}`);
      } catch (gpuErr) {
        console.warn('[MMX Pose] GPU delegate failed, falling back to CPU:', gpuErr);
        this.landmarker = await PoseLandmarker.createFromOptions(visionWasm, {
          baseOptions: {
            modelAssetPath: modelPath,
            delegate: 'CPU',
          },
          runningMode: 'VIDEO',
          numPoses: 1,
          minPoseDetectionConfidence: 0.40,
          minPosePresenceConfidence: 0.40,
          minTrackingConfidence: 0.40,
          outputSegmentationMasks: false,
        });
        this.activeDelegate = 'CPU';
        console.log(`[MMX Pose] Initialized with CPU delegate using ${modelPath}`);
      }
    } finally {
      this.isInitializing = false;
    }
  }

  getDelegate(): 'GPU' | 'CPU' {
    return this.activeDelegate;
  }

  isReady(): boolean {
    return this.landmarker !== null;
  }

  detectFrame(video: HTMLVideoElement, timestampMs: number): PoseFrameResult | null {
    if (!this.landmarker || video.readyState < 2) {
      return null;
    }

    // MediaPipe VIDEO mode requires strictly monotonically increasing timestamps
    const safeTimestamp = Math.max(timestampMs, this.lastVideoTimestamp + 1);
    this.lastVideoTimestamp = safeTimestamp;

    try {
      const result = this.landmarker.detectForVideo(video, safeTimestamp);

      if (!result.landmarks || result.landmarks.length === 0 || !result.worldLandmarks || result.worldLandmarks.length === 0) {
        return null;
      }

      const rawImage = result.landmarks[0];
      const rawWorld = result.worldLandmarks[0];

      const imageLandmarks: LandmarkPoint[] = rawImage.map((lm) => ({
        x: lm.x,
        y: lm.y,
        z: lm.z ?? 0,
        visibility: lm.visibility ?? 1.0,
        presence: lm.presence ?? 1.0,
      }));

      const worldLandmarks: LandmarkPoint[] = rawWorld.map((lm, idx) => ({
        x: lm.x,
        y: lm.y,
        z: lm.z,
        visibility: lm.visibility ?? rawImage[idx]?.visibility ?? 1.0,
        presence: lm.presence ?? rawImage[idx]?.presence ?? 1.0,
      }));

      return {
        imageLandmarks,
        worldLandmarks,
        timestamp: safeTimestamp,
      };
    } catch (detectErr) {
      console.warn('[MMX Pose] Frame detection error:', detectErr);
      return null;
    }
  }

  close(): void {
    if (this.landmarker) {
      try {
        this.landmarker.close();
      } catch (err) {
        console.warn('Error closing PoseLandmarker:', err);
      }
      this.landmarker = null;
    }
  }
}
