# MMX — Cross-Device Performance & Compatibility Matrix

## 1. Runtime Safeguards Implemented
- **Capture Resolution:** `640×480 @ 30fps` ideal (`CameraViewport.tsx`) to minimize per-frame pixel upload and MediaPipe texture resize overhead.
- **Adaptive Inference Pacing:** Automatically enforces a `45ms` minimum interval (~22 FPS ceiling) when running on the `CPU` WASM fallback delegate or when `inferenceMs > 45ms`, preventing UI lockups and thermal throttling on low-end laptops and mobile devices.
- **Frame Loop Compatibility:** Uses `requestVideoFrameCallback` where supported (Chrome/Edge/Desktop) with automatic `requestAnimationFrame` fallback (iOS Safari / older browsers).
- **Tab Backgrounding:** Resets `OneEuroFilter` state and `MeasurementQualityGate` on `visibilitychange` when hidden to prevent `dt` spikes.
- **Canvas Rendering:** Hardware-friendly 2D Canvas strokes without `shadowBlur` Gaussian passes.

## 2. Device & Browser Verification Matrix

| Target Environment | Pose Delegate | Frame Loop | Target Inference | Target FPS | Status |
|---|---|---|---|---|---|
| Windows Laptop (Chrome/Edge) | WebGL GPU | `requestVideoFrameCallback` | `< 25 ms` | `28–30 FPS` | Primary Dev Verified |
| Low-End CPU Laptop (Chrome/Edge) | WASM CPU (Adaptive 45ms pacing) | `requestVideoFrameCallback` | `< 45 ms` | `18–22 FPS` | Ready for Field Log |
| Android Smartphone (Chrome) | WebGL GPU / CPU fallback | `requestVideoFrameCallback` | `< 40 ms` | `20–30 FPS` | Ready for Field Log |
| iPhone / iPad (iOS Safari) | WebGL GPU / CPU fallback | `requestAnimationFrame` fallback | `< 45 ms` | `18–25 FPS` | Ready for Field Log |

## 3. 5-Minute Stability Test Procedure
For each target device above, run a 5-minute live webcam session and record from the Live Session bottom bar and Canvas debug HUD:
1. **Inference Latency (`ms`):** Verify steady-state average stays below the target ceiling.
2. **Camera FPS:** Verify no progressive drop over 5 minutes (thermal throttling check).
3. **Orientation / Lens Switch:** Toggle front (`user`) vs rear (`environment`) camera and verify mirrored skeleton alignment.
4. **Background / Resume:** Switch browser tabs for 10 seconds, return, and verify angle tracking resumes cleanly without false repetition spikes.
