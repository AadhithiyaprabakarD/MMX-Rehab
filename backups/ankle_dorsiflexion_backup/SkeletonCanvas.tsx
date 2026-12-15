/**
 * High-Performance HTML5 Skeleton & Kinematics Canvas Overlay
 *
 * Replaces heavy per-frame React SVG re-renders with a direct 60 FPS HTML5 Canvas.
 * Features:
 * - Proper facial anatomical structure (nose, eyes, brow, mouth, ears)
 * - Tracked limb chain prominently rendered in neon lime (#C6F432), non-tracked dimmed
 * - Perspective-correct angle arc and protractor reticle drawn directly on active joint
 * - Real-time HUD telemetry overlay: Camera FPS, Inference ms, Filter+Angle ms, E2E Latency ms
 * - Live One Euro filter parameter tuning panel
 */

import React, { useRef, useEffect, useState, useImperativeHandle, forwardRef } from 'react';
import type {
  LandmarkPoint,
  ExerciseDefinitionConfig,
  PosePipelineTelemetry,
  OneEuroParams,
  ShoulderStageConfig,
} from '../lib/pose/types';

export interface SkeletonCanvasRef {
  renderFrame: (
    imageLandmarks: LandmarkPoint[],
    telemetry: PosePipelineTelemetry,
    config: ExerciseDefinitionConfig
  ) => void;
  clear: () => void;
}

interface SkeletonCanvasProps {
  width: number;
  height: number;
  videoWidth?: number;
  videoHeight?: number;
  useContain?: boolean;
  isMirrored?: boolean;
  filterParams: OneEuroParams;
  onFilterParamsChange?: (params: OneEuroParams) => void;
  showDebugHud?: boolean;
  isAnkleDiagnostic?: boolean;
  onRecalibrateAnkle?: () => void;
  isShoulderExercise?: boolean;
  shoulderStageConfig?: ShoulderStageConfig;
  onShoulderStageConfigChange?: (cfg: ShoulderStageConfig) => void;
}

// Full Anatomical Skeleton Topology
const FACE_CONNECTIONS: [number, number][] = [
  // Eye brow & eyes
  [3, 2], [2, 1], [1, 4], [4, 5], [5, 6],
  // Eyes to nose
  [1, 0], [4, 0],
  // Nose to shoulders
  [0, 11], [0, 12],
  // Mouth
  [9, 10],
  // Ears to temples
  [3, 7], [6, 8],
];

const BODY_CONNECTIONS: [number, number][] = [
  // Shoulders & Torso
  [11, 12], [11, 23], [12, 24], [23, 24],
  // Left arm & hand
  [11, 13], [13, 15], [15, 17], [15, 19], [15, 21], [17, 19],
  // Right arm & hand
  [12, 14], [14, 16], [16, 18], [16, 20], [16, 22], [18, 20],
  // Left leg & foot
  [23, 25], [25, 27], [27, 29], [29, 31], [27, 31],
  // Right leg & foot
  [24, 26], [26, 28], [28, 30], [30, 32], [28, 32],
];

export const SkeletonCanvas = forwardRef<SkeletonCanvasRef, SkeletonCanvasProps>(
  ({ width, height, videoWidth = 1280, videoHeight = 720, useContain = false, isMirrored = true, filterParams, onFilterParamsChange, showDebugHud = true, isAnkleDiagnostic = false, onRecalibrateAnkle, isShoulderExercise = false, shoulderStageConfig, onShoulderStageConfigChange }, ref) => {
    const canvasRef = useRef<HTMLCanvasElement | null>(null);
    const [showSliders, setShowSliders] = useState(false);
    const [showStageConfig, setShowStageConfig] = useState(false);

    // Convert normalized landmark (0..1) to pixel space matching CSS object-contain (ankle) or object-cover
    const toPx = (lm: LandmarkPoint) => {
      const vW = videoWidth > 0 ? videoWidth : width;
      const vH = videoHeight > 0 ? videoHeight : height;
      const scale = useContain ? Math.min(width / vW, height / vH) : Math.max(width / vW, height / vH);
      const renderedW = vW * scale;
      const renderedH = vH * scale;
      const offsetX = (width - renderedW) / 2;
      const offsetY = (height - renderedH) / 2;
      return {
        x: offsetX + (isMirrored ? 1.0 - lm.x : lm.x) * renderedW,
        y: offsetY + lm.y * renderedH,
      };
    };

    useImperativeHandle(ref, () => ({
      clear: () => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d');
        if (ctx) ctx.clearRect(0, 0, width, height);
      },
      renderFrame: (imageLandmarks, telemetry, config) => {
        const canvas = canvasRef.current;
        if (!canvas || !imageLandmarks || imageLandmarks.length < 33) return;
        const ctx = canvas.getContext('2d');
        if (!ctx) return;

        // Support HiDPI crispness without changing logical CSS coordinates
        const dpr = typeof window !== 'undefined' ? Math.min(2, window.devicePixelRatio || 1) : 1;
        const targetW = Math.round(width * dpr);
        const targetH = Math.round(height * dpr);
        if (canvas.width !== targetW || canvas.height !== targetH) {
          canvas.width = targetW;
          canvas.height = targetH;
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        // Clear previous frame
        ctx.clearRect(0, 0, width, height);

        const trackedSet = new Set(config.trackedLandmarks);
        const [proximalId, centerId, distalId] = config.jointTriplet;

        // 1. Draw Face Connections (Subtle, elegant clinical facial mesh)
        ctx.lineWidth = 1.2;
        ctx.strokeStyle = 'rgba(255, 255, 255, 0.40)';
        for (const [i1, i2] of FACE_CONNECTIONS) {
          const p1 = imageLandmarks[i1];
          const p2 = imageLandmarks[i2];
          if (!p1 || !p2 || (p1.visibility ?? 1) < 0.45 || (p2.visibility ?? 1) < 0.45) continue;

          const pt1 = toPx(p1);
          const pt2 = toPx(p2);
          ctx.beginPath();
          ctx.moveTo(pt1.x, pt1.y);
          ctx.lineTo(pt2.x, pt2.y);
          ctx.stroke();
        }

        // 2. Draw Body Bone Connections
        for (const [i1, i2] of BODY_CONNECTIONS) {
          const p1 = imageLandmarks[i1];
          const p2 = imageLandmarks[i2];
          const minVisReq = config.id === 'ankle_dorsiflexion' && (i1 >= 25 || i2 >= 25) ? 0.12 : 0.35;
          if (!p1 || !p2 || (p1.visibility ?? 1) < minVisReq || (p2.visibility ?? 1) < minVisReq) continue;

          const pt1 = toPx(p1);
          const pt2 = toPx(p2);

          // Check if active kinematic chain for this exercise (include heel-to-toe sole for ankle_dorsiflexion)
          const heelId = config.side === 'left' ? 29 : 30;
          const isAnkleSoleEdge =
            config.id === 'ankle_dorsiflexion' &&
            ((i1 === centerId && i2 === heelId) ||
              (i1 === heelId && i2 === centerId) ||
              (i1 === heelId && i2 === distalId) ||
              (i1 === distalId && i2 === heelId));

          const isActiveChain =
            (i1 === proximalId && i2 === centerId) ||
            (i1 === centerId && i2 === proximalId) ||
            (i1 === centerId && i2 === distalId) ||
            (i1 === distalId && i2 === centerId) ||
            isAnkleSoleEdge;

          ctx.beginPath();
          ctx.moveTo(pt1.x, pt1.y);
          ctx.lineTo(pt2.x, pt2.y);

          if (isActiveChain) {
            ctx.lineWidth = 3.5;
            ctx.strokeStyle = telemetry.deviationDetected
              ? '#FF6B5B'
              : telemetry.isTargetReached
              ? '#C6F432'
              : '#C6F432';
            ctx.shadowColor = '#C6F432';
            ctx.shadowBlur = 8;
          } else {
            ctx.lineWidth = 2.0;
            const isTrackedSide = trackedSet.has(i1) && trackedSet.has(i2);
            ctx.strokeStyle = isTrackedSide
              ? 'rgba(255, 255, 255, 0.85)'
              : 'rgba(255, 255, 255, 0.25)'; // Dim non-tracked limbs
            ctx.shadowBlur = 0;
          }
          ctx.stroke();
          ctx.shadowBlur = 0;
        }

        // 3. Draw Landmark Nodes
        imageLandmarks.forEach((lm, idx) => {
          const minNodeVis = config.id === 'ankle_dorsiflexion' && idx >= 25 ? 0.12 : 0.35;
          if ((lm.visibility ?? 1) < minNodeVis) return;
          const pt = toPx(lm);
          const isCenter = idx === centerId;
          const isProxOrDist = idx === proximalId || idx === distalId;
          const isTracked = trackedSet.has(idx);

          if (isCenter) {
            // Render active center reticle
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 8, 0, Math.PI * 2);
            ctx.fillStyle = '#0E1113';
            ctx.fill();
            ctx.lineWidth = 2.5;
            ctx.strokeStyle = '#C6F432';
            ctx.stroke();

            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 4, 0, Math.PI * 2);
            ctx.fillStyle = '#C6F432';
            ctx.fill();
            return;
          }

          if (isProxOrDist) {
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 6, 0, Math.PI * 2);
            ctx.fillStyle = '#0E1113';
            ctx.fill();
            ctx.lineWidth = 2.0;
            ctx.strokeStyle = '#C6F432';
            ctx.stroke();

            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 3, 0, Math.PI * 2);
            ctx.fillStyle = '#C6F432';
            ctx.fill();
            return;
          }

          // Face landmarks: smaller subtle nodes
          if (idx <= 10) {
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, 2.0, 0, Math.PI * 2);
            ctx.fillStyle = 'rgba(255, 255, 255, 0.70)';
            ctx.fill();
            return;
          }

          // Other body landmarks
          ctx.beginPath();
          ctx.arc(pt.x, pt.y, 3.5, 0, Math.PI * 2);
          ctx.fillStyle = isTracked ? '#FFFFFF' : 'rgba(255, 255, 255, 0.40)';
          ctx.fill();
          ctx.lineWidth = 1.0;
          ctx.strokeStyle = '#0E1113';
          ctx.stroke();
        });

        // 4. Draw Angle Arc & Numeric Callout Badge on Center Joint
        const centerLm = imageLandmarks[centerId];
        const proxLm = imageLandmarks[proximalId];
        const distLm = imageLandmarks[distalId];

        const centerVisible = (centerLm?.visibility ?? 0) >= (config.id === 'ankle_dorsiflexion' ? 0.12 : 0.35);
        const distVisible = (distLm?.visibility ?? 0) >= (config.id === 'ankle_dorsiflexion' ? 0.12 : 0.35);
        const proxVisible = (proxLm?.visibility ?? 0) >= (config.id === 'ankle_dorsiflexion' ? 0.12 : 0.35);

        if (centerVisible && distVisible && (proxVisible || config.id === 'shoulder_raise')) {
          const centerPt = toPx(centerLm);
          const distPt = toPx(distLm);
          const proxPt = proxVisible
            ? toPx(proxLm)
            : { x: centerPt.x, y: centerPt.y + 90 };

          // If using virtual vertical hip reference for seated shoulder_raise, draw dashed torso guide
          if (!proxVisible && config.id === 'shoulder_raise') {
            ctx.save();
            ctx.setLineDash([4, 4]);
            ctx.strokeStyle = 'rgba(198, 244, 50, 0.55)';
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(centerPt.x, centerPt.y);
            ctx.lineTo(proxPt.x, proxPt.y);
            ctx.stroke();
            ctx.restore();
          }

          const angleProx = Math.atan2(proxPt.y - centerPt.y, proxPt.x - centerPt.x);
          const angleDist = Math.atan2(distPt.y - centerPt.y, distPt.x - centerPt.x);

          // Find shortest acute interior arc
          let delta = angleDist - angleProx;
          while (delta > Math.PI) delta -= 2 * Math.PI;
          while (delta < -Math.PI) delta += 2 * Math.PI;

          const radius = 42;
          const startAngle = angleProx;
          const endAngle = angleProx + delta;

          // Shaded interior wedge
          ctx.beginPath();
          ctx.moveTo(centerPt.x, centerPt.y);
          ctx.arc(centerPt.x, centerPt.y, radius, startAngle, endAngle, delta < 0);
          ctx.closePath();
          ctx.fillStyle = telemetry.isTargetReached ? 'rgba(198, 244, 50, 0.20)' : 'rgba(198, 244, 50, 0.12)';
          ctx.fill();

          // Acute boundary arc line
          ctx.beginPath();
          ctx.arc(centerPt.x, centerPt.y, radius, startAngle, endAngle, delta < 0);
          ctx.lineWidth = 2.5;
          ctx.strokeStyle = telemetry.isTargetReached ? '#C6F432' : '#C6F432';
          ctx.stroke();

          // Protractor ticks
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.35)';
          ctx.lineWidth = 1;
          for (let step = 0; step <= 6; step++) {
            const tickAngle = startAngle + (delta * (step / 6));
            const tx1 = centerPt.x + Math.cos(tickAngle) * (radius - 4);
            const ty1 = centerPt.y + Math.sin(tickAngle) * (radius - 4);
            const tx2 = centerPt.x + Math.cos(tickAngle) * (radius + 4);
            const ty2 = centerPt.y + Math.sin(tickAngle) * (radius + 4);
            ctx.beginPath();
            ctx.moveTo(tx1, ty1);
            ctx.lineTo(tx2, ty2);
            ctx.stroke();
          }

          // Angle Text Badge
          const midAngle = startAngle + delta / 2;
          const badgeX = centerPt.x + Math.cos(midAngle) * (radius + 36);
          const badgeY = centerPt.y + Math.sin(midAngle) * (radius + 36);

          const text = telemetry.isMeasurementValid
            ? `${telemetry.currentAngle.toFixed(1)}°`
            : telemetry.isAngleStale
            ? `STALE ${telemetry.currentAngle.toFixed(1)}°`
            : 'NO TRACK';
          ctx.font = 'bold 13px ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace';
          const textMetrics = ctx.measureText(text);
          const padX = 7;
          const padY = 4;
          const badgeW = textMetrics.width + padX * 2;
          const badgeH = 22;

          ctx.fillStyle = '#0E1113';
          ctx.strokeStyle = telemetry.isTargetReached ? '#C6F432' : 'rgba(255, 255, 255, 0.40)';
          ctx.lineWidth = 1.2;

          ctx.beginPath();
          ctx.roundRect(badgeX - badgeW / 2, badgeY - badgeH / 2, badgeW, badgeH, 3);
          ctx.fill();
          ctx.stroke();

          ctx.fillStyle = telemetry.isTargetReached ? '#C6F432' : '#FFFFFF';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText(text, badgeX, badgeY);
        }

        // 5. Draw Precision HUD Telemetry Box in Top Corner
        if (showDebugHud) {
          const hudX = 14;
          const hudY = 50;
          const hudW = 220;
          const hudH = 88;

          ctx.fillStyle = 'rgba(14, 17, 19, 0.85)';
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.12)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.roundRect(hudX, hudY, hudW, hudH, 4);
          ctx.fill();
          ctx.stroke();

          ctx.font = '10px ui-monospace, monospace';
          ctx.textAlign = 'left';
          ctx.textBaseline = 'top';

          // Header
          ctx.fillStyle = '#C6F432';
          ctx.fillText('MMX IN-BROWSER KINEMATICS', hudX + 10, hudY + 8);

          // Metrics
          ctx.fillStyle = '#94A3B8';
          ctx.fillText('CAMERA FPS:', hudX + 10, hudY + 26);
          ctx.fillStyle = telemetry.cameraFps >= 28 ? '#C6F432' : '#F59E0B';
          ctx.fillText(`${telemetry.cameraFps.toFixed(1)} FPS`, hudX + 130, hudY + 26);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('INFERENCE:', hudX + 10, hudY + 41);
          ctx.fillStyle = telemetry.inferenceMs <= 25 ? '#C6F432' : '#F59E0B';
          ctx.fillText(`${telemetry.inferenceMs.toFixed(1)} ms`, hudX + 130, hudY + 41);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('FILTER + ANGLE:', hudX + 10, hudY + 56);
          ctx.fillStyle = '#FFFFFF';
          ctx.fillText(`${telemetry.filterAngleMs.toFixed(2)} ms`, hudX + 130, hudY + 56);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('E2E LATENCY:', hudX + 10, hudY + 71);
          ctx.fillStyle = telemetry.totalLatencyMs < 80 ? '#C6F432' : '#FF6B5B';
          ctx.fillText(`${telemetry.totalLatencyMs.toFixed(1)} ms`, hudX + 130, hudY + 71);
        }

        // 6. Ankle Dorsiflexion Diagnostic Overlay (4 landmarks, 2 vectors, Method A vs B, Baseline & Excursion)
        if (config.id === 'ankle_dorsiflexion' && telemetry.ankleDiagnostic) {
          const diag = telemetry.ankleDiagnostic;
          const heelIdx = config.side === 'left' ? 29 : 30;
          const lmK = imageLandmarks[proximalId];
          const lmA = imageLandmarks[centerId];
          const lmH = imageLandmarks[heelIdx];
          const lmT = imageLandmarks[distalId];

          if (lmK && lmA && lmH && lmT && diag.isReliable) {
            const pK = toPx(lmK);
            const pA = toPx(lmA);
            const pH = toPx(lmH);
            const pT = toPx(lmT);

            // Highlight Shank Vector (Ankle -> Knee) in Neon Lime
            ctx.save();
            ctx.strokeStyle = '#C6F432';
            ctx.lineWidth = 3.5;
            ctx.beginPath();
            ctx.moveTo(pA.x, pA.y);
            ctx.lineTo(pK.x, pK.y);
            ctx.stroke();

            // Highlight Foot Vector (Heel -> Foot Index) in Cyan
            ctx.strokeStyle = '#38BDF8';
            ctx.lineWidth = 3.5;
            ctx.beginPath();
            ctx.moveTo(pH.x, pH.y);
            ctx.lineTo(pT.x, pT.y);
            ctx.stroke();

            // Label all 4 landmarks (K, A, H, T)
            const labels: Array<{ pt: { x: number; y: number }; txt: string; col: string }> = [
              { pt: pK, txt: 'K', col: '#C6F432' },
              { pt: pA, txt: 'A', col: '#C6F432' },
              { pt: pH, txt: 'H', col: '#38BDF8' },
              { pt: pT, txt: 'T', col: '#38BDF8' },
            ];
            ctx.font = 'bold 10px ui-monospace, monospace';
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            for (const item of labels) {
              ctx.fillStyle = '#0E1113';
              ctx.beginPath();
              ctx.arc(item.pt.x, item.pt.y - 14, 8, 0, Math.PI * 2);
              ctx.fill();
              ctx.strokeStyle = item.col;
              ctx.lineWidth = 1.2;
              ctx.stroke();
              ctx.fillStyle = item.col;
              ctx.fillText(item.txt, item.pt.x, item.pt.y - 14);
            }
            ctx.restore();
          }

          // Diagnostic Readout Box (bottom-left above telemetry bar)
          const dx = 14;
          const dy = 110;
          const dw = 256;
          const dh = 118;
          ctx.fillStyle = 'rgba(14, 17, 19, 0.88)';
          ctx.strokeStyle = diag.isReliable ? 'rgba(56, 189, 248, 0.45)' : 'rgba(255, 107, 91, 0.65)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.roundRect(dx, dy, dw, dh, 4);
          ctx.fill();
          ctx.stroke();

          ctx.font = '10px ui-monospace, monospace';
          ctx.textAlign = 'left';
          ctx.textBaseline = 'top';

          ctx.fillStyle = '#38BDF8';
          ctx.fillText(`ANKLE DIAGNOSTIC (${config.side.toUpperCase()})`, dx + 10, dy + 8);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('NEUTRAL BASELINE:', dx + 10, dy + 25);
          ctx.fillStyle = diag.neutralBaseline !== null ? '#C6F432' : '#F59E0B';
          ctx.fillText(
            diag.neutralBaseline !== null
              ? `${diag.neutralBaseline.toFixed(1)}°`
              : `CALIBRATING ${(diag.calibrationProgress * 100).toFixed(0)}%`,
            dx + 140,
            dy + 25
          );

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('METHOD A (FLT/RAW):', dx + 10, dy + 41);
          ctx.fillStyle = '#FFFFFF';
          ctx.fillText(`${diag.angleA.toFixed(1)}° / ${diag.rawAngleA.toFixed(1)}°`, dx + 140, dy + 41);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('METHOD B (H-T):', dx + 10, dy + 57);
          ctx.fillStyle = '#94A3B8';
          ctx.fillText(`${diag.angleB.toFixed(1)}°`, dx + 140, dy + 57);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('EXCURSION:', dx + 10, dy + 73);
          ctx.fillStyle = diag.excursion !== null && diag.excursion >= 10 ? '#C6F432' : '#FFFFFF';
          ctx.fillText(
            diag.excursion !== null ? `${diag.excursion >= 0 ? '+' : ''}${diag.excursion.toFixed(1)}°` : '—',
            dx + 140,
            dy + 73
          );

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('STATUS (K/A/H/T):', dx + 10, dy + 89);
          ctx.fillStyle = diag.isReliable ? '#C6F432' : '#FF6B5B';
          ctx.fillText(
            `${(diag.minConfidence * 100).toFixed(0)}% ${diag.trackingStatus}`,
            dx + 140,
            dy + 89
          );
        }

        // 7. Two-Step Progressive Shoulder Raise HUD
        if (config.id === 'shoulder_raise' && telemetry.shoulderProgression) {
          const sp = telemetry.shoulderProgression;
          const sx = 14;
          const sy = 110;
          const sw = 285;
          const sh = 104;

          ctx.fillStyle = 'rgba(14, 17, 19, 0.88)';
          ctx.strokeStyle = sp.stepTargetReached ? '#C6F432' : 'rgba(255, 255, 255, 0.18)';
          ctx.lineWidth = 1.2;
          ctx.beginPath();
          ctx.roundRect(sx, sy, sw, sh, 4);
          ctx.fill();
          ctx.stroke();

          ctx.font = '10px ui-monospace, monospace';
          ctx.textAlign = 'left';
          ctx.textBaseline = 'top';

          ctx.fillStyle = '#C6F432';
          ctx.fillText(
            `SHOULDER STEP ${sp.activeStep} OF 2 · TARGET ${sp.targetRangeLabel}`,
            sx + 10,
            sy + 8
          );

          ctx.fillStyle = '#E2E8F0';
          const shortInstr =
            sp.activeStep === 1
              ? `Parallel to floor (${sp.config.step1Min}°–${sp.config.step1Max}°)`
              : `Vertically overhead (${sp.config.step2Min}°–${sp.config.step2Max}°)`;
          ctx.fillText(shortInstr, sx + 10, sy + 25);

          ctx.fillStyle = sp.step1Completed ? '#C6F432' : '#94A3B8';
          ctx.fillText(`STEP 1 (${sp.config.step1Min}–${sp.config.step1Max}°):`, sx + 10, sy + 44);
          ctx.fillStyle = '#FFFFFF';
          ctx.fillText(`${sp.step1Reps} / ${sp.step1RepsGoal} reps ${sp.step1Completed ? '✓' : ''}`, sx + 145, sy + 44);

          ctx.fillStyle = sp.activeStep === 2 ? '#C6F432' : '#64748B';
          ctx.fillText(`STEP 2 (${sp.config.step2Min}–${sp.config.step2Max}°):`, sx + 10, sy + 61);
          ctx.fillStyle = sp.activeStep === 2 ? '#FFFFFF' : '#64748B';
          ctx.fillText(`${sp.step2Reps} / ${sp.step2RepsGoal} reps ${sp.step2Completed ? '✓' : ''}`, sx + 145, sy + 61);

          ctx.fillStyle = '#94A3B8';
          ctx.fillText('STATUS:', sx + 10, sy + 80);
          ctx.fillStyle = sp.stepTargetReached ? '#C6F432' : '#F59E0B';
          ctx.fillText(
            sp.step2Completed
              ? 'BOTH STAGES COMPLETE ✓'
              : sp.stepTargetReached
              ? 'TARGET REACHED · RETURN DOWN'
              : `IN PROGRESS (${telemetry.currentAngle.toFixed(1)}°)`,
            sx + 70,
            sy + 80
          );
        }
      },
    }));

    return (
      <div className="absolute inset-0 w-full h-full pointer-events-none select-none z-10">
        <canvas
          ref={canvasRef}
          width={width}
          height={height}
          className="absolute inset-0 w-full h-full"
        />

        {/* Live One Euro Filter Tuning & Ankle Calibration Controls */}
        <div className="absolute bottom-10 right-3 pointer-events-auto flex flex-col items-end gap-2 z-20">
          <div className="flex items-center gap-2">
            {isAnkleDiagnostic && onRecalibrateAnkle && (
              <button
                onClick={onRecalibrateAnkle}
                className="px-2.5 py-1 text-[11px] font-mono uppercase tracking-wider rounded bg-[#0E1113]/85 border border-[#38BDF8]/40 text-[#38BDF8] hover:bg-[#38BDF8]/15 transition-colors cursor-pointer"
                title="Capture new seated/standing neutral ankle baseline"
              >
                ↺ Recalibrate Neutral
              </button>
            )}
            {isShoulderExercise && shoulderStageConfig && onShoulderStageConfigChange && (
              <button
                onClick={() => setShowStageConfig(!showStageConfig)}
                className="px-2.5 py-1 text-[11px] font-mono uppercase tracking-wider rounded bg-[#0E1113]/85 border border-[#C6F432]/40 text-[#C6F432] hover:bg-[#C6F432]/15 transition-colors cursor-pointer"
                title="Configure Step 1 & Step 2 target angle ranges"
              >
                {showStageConfig ? '✕ Close Stage Config' : '⚙ Stage Targets'}
              </button>
            )}
            <button
              onClick={() => setShowSliders(!showSliders)}
              className="px-2.5 py-1 text-[11px] font-mono uppercase tracking-wider rounded bg-[#0E1113]/80 border border-white/15 text-[#7E858B] hover:text-[#C6F432] hover:border-[#C6F432]/40 transition-colors cursor-pointer"
            >
              {showSliders ? '✕ Close Filter Panel' : '⚙ Filter Tuning'}
            </button>
          </div>

          {showStageConfig && isShoulderExercise && shoulderStageConfig && onShoulderStageConfigChange && (
            <div className="p-3 rounded bg-[#0E1113]/95 border border-[#C6F432]/30 text-white font-mono text-xs flex flex-col gap-2 w-72 shadow-2xl backdrop-blur-md">
              <div className="text-[#C6F432] font-semibold text-[11px] tracking-wider uppercase border-b border-white/10 pb-1">
                Physio Shoulder Stage Config
              </div>
              <div className="grid grid-cols-3 gap-1.5 items-center text-[10px] text-[#94A3B8]">
                <span>STEP 1 (°):</span>
                <input
                  type="number"
                  value={shoulderStageConfig.step1Min}
                  onChange={(e) => onShoulderStageConfigChange({ ...shoulderStageConfig, step1Min: Number(e.target.value) || 87 })}
                  className="bg-black/60 border border-white/15 rounded px-1.5 py-0.5 text-white text-center"
                />
                <input
                  type="number"
                  value={shoulderStageConfig.step1Max}
                  onChange={(e) => onShoulderStageConfigChange({ ...shoulderStageConfig, step1Max: Number(e.target.value) || 90 })}
                  className="bg-black/60 border border-white/15 rounded px-1.5 py-0.5 text-white text-center"
                />
              </div>
              <div className="grid grid-cols-3 gap-1.5 items-center text-[10px] text-[#94A3B8]">
                <span>STEP 2 (°):</span>
                <input
                  type="number"
                  value={shoulderStageConfig.step2Min}
                  onChange={(e) => onShoulderStageConfigChange({ ...shoulderStageConfig, step2Min: Number(e.target.value) || 170 })}
                  className="bg-black/60 border border-white/15 rounded px-1.5 py-0.5 text-white text-center"
                />
                <input
                  type="number"
                  value={shoulderStageConfig.step2Max}
                  onChange={(e) => onShoulderStageConfigChange({ ...shoulderStageConfig, step2Max: Number(e.target.value) || 180 })}
                  className="bg-black/60 border border-white/15 rounded px-1.5 py-0.5 text-white text-center"
                />
              </div>
              <div className="grid grid-cols-3 gap-1.5 items-center text-[10px] text-[#94A3B8]">
                <span>REPS (S1/S2):</span>
                <input
                  type="number"
                  min={1}
                  max={15}
                  value={shoulderStageConfig.step1RepsGoal}
                  onChange={(e) => onShoulderStageConfigChange({ ...shoulderStageConfig, step1RepsGoal: Math.max(1, Number(e.target.value) || 1) })}
                  className="bg-black/60 border border-white/15 rounded px-1.5 py-0.5 text-white text-center"
                />
                <input
                  type="number"
                  min={1}
                  max={15}
                  value={shoulderStageConfig.step2RepsGoal}
                  onChange={(e) => onShoulderStageConfigChange({ ...shoulderStageConfig, step2RepsGoal: Math.max(1, Number(e.target.value) || 1) })}
                  className="bg-black/60 border border-white/15 rounded px-1.5 py-0.5 text-white text-center"
                />
              </div>
            </div>
          )}

          {showSliders && (
            <div className="p-3 rounded bg-[#0E1113]/95 border border-white/15 text-white font-mono text-xs flex flex-col gap-2.5 w-64 shadow-2xl backdrop-blur-md">
              <div className="text-[#C6F432] font-semibold text-[11px] tracking-wider uppercase border-b border-white/10 pb-1">
                One Euro Filter Live Tuning
              </div>
              <div className="flex flex-col gap-1">
                <div className="flex justify-between text-[11px] text-[#94A3B8]">
                  <span>minCutoff (Still smoothing):</span>
                  <span className="text-[#C6F432]">{filterParams.minCutoff.toFixed(2)} Hz</span>
                </div>
                <input
                  type="range"
                  min="0.1"
                  max="4.0"
                  step="0.05"
                  value={filterParams.minCutoff}
                  onChange={(e) =>
                    onFilterParamsChange?.({ ...filterParams, minCutoff: parseFloat(e.target.value) })
                  }
                  className="w-full accent-[#C6F432] h-1.5 bg-white/20 rounded cursor-pointer"
                />
              </div>

              <div className="flex flex-col gap-1">
                <div className="flex justify-between text-[11px] text-[#94A3B8]">
                  <span>beta (Motion speed):</span>
                  <span className="text-[#C6F432]">{filterParams.beta.toFixed(3)}</span>
                </div>
                <input
                  type="range"
                  min="0.1"
                  max="12.0"
                  step="0.2"
                  value={filterParams.beta}
                  onChange={(e) =>
                    onFilterParamsChange?.({ ...filterParams, beta: parseFloat(e.target.value) })
                  }
                  className="w-full accent-[#C6F432] h-1.5 bg-white/20 rounded cursor-pointer"
                />
              </div>

              <div className="flex flex-col gap-1">
                <div className="flex justify-between text-[11px] text-[#94A3B8]">
                  <span>dCutoff (Derivative):</span>
                  <span className="text-[#C6F432]">{filterParams.dCutoff.toFixed(2)} Hz</span>
                </div>
                <input
                  type="range"
                  min="0.1"
                  max="3.0"
                  step="0.1"
                  value={filterParams.dCutoff}
                  onChange={(e) =>
                    onFilterParamsChange?.({ ...filterParams, dCutoff: parseFloat(e.target.value) })
                  }
                  className="w-full accent-[#C6F432] h-1.5 bg-white/20 rounded cursor-pointer"
                />
              </div>
            </div>
          )}
        </div>
      </div>
    );
  }
);

SkeletonCanvas.displayName = 'SkeletonCanvas';
