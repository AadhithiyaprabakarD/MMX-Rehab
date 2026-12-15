import React from 'react';
import { Binary, Sliders, Shield, Zap } from 'lucide-react';
import { Badge } from '../ui/Badge';

export const KinematicsEngine: React.FC = () => {
  return (
    <section id="kinematics" className="py-24 bg-slate-950/80 border-t border-slate-800/80 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          {/* Left Column: Theoretical Foundation */}
          <div className="lg:col-span-5 flex flex-col gap-6">
            <Badge variant="cyan" dot>
              Rigorous Mathematical Core
            </Badge>
            <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight leading-tight">
              MMX: Mathematical Foundation for Joint Angle & Posture Correction
            </h2>
            <p className="text-slate-300 text-base leading-relaxed">
              Consumer fitness apps guess repetitions with naive heuristics. MMX uses analytical geometry and spatial biomechanics to calculate true anatomical joint angles across 3D coordinates.
            </p>

            <div className="space-y-4 pt-2">
              <div className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center shrink-0 mt-1">
                  <Binary className="w-4 h-4 text-cyan-400" />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-white">3D Spatial Vector Analysis</h4>
                  <p className="text-xs text-slate-300 mt-0.5">
                    Calculates interior joint angles from 3D world landmark vectors, decoupling patient movement from camera perspective skew.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-lg bg-teal-500/10 border border-teal-500/30 flex items-center justify-center shrink-0 mt-1">
                  <Sliders className="w-4 h-4 text-teal-400" />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-white">Exponential Moving Average (EMA)</h4>
                  <p className="text-xs text-slate-300 mt-0.5">
                    Temporal filtering with α=0.10 suppresses optical noise and sensor flicker without introducing perceptible delay.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-3">
                <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center shrink-0 mt-1">
                  <Shield className="w-4 h-4 text-emerald-400" />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-white">Hysteresis State Machine</h4>
                  <p className="text-xs text-slate-300 mt-0.5">
                    Two-phase confirmation frames ensure reps are only registered when true anatomical inflection points are achieved.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column: Code & Mathematics Interactive Preview */}
          <div className="lg:col-span-7">
            <div className="rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl p-6 sm:p-8 font-mono text-xs">
              {/* Terminal header */}
              <div className="flex items-center justify-between pb-4 border-b border-slate-800 text-slate-400">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full bg-red-500/80 inline-block" />
                  <span className="w-3 h-3 rounded-full bg-yellow-500/80 inline-block" />
                  <span className="w-3 h-3 rounded-full bg-emerald-500/80 inline-block" />
                  <span className="ml-2 font-semibold text-slate-200">mmx_kinematics_pipeline.py</span>
                </div>
                <span className="text-cyan-400 font-bold">STATUS: RUNNING</span>
              </div>

              {/* Code / Math Visualization */}
              <div className="py-4 space-y-4 text-slate-300 overflow-x-auto">
                <div className="text-slate-500">// 1. Spatial angle between proximal, joint, and distal vectors</div>
                <div className="bg-slate-950/80 p-3.5 rounded-lg border border-slate-800 text-cyan-300">
                  <span className="text-teal-400">v_proximal</span> = p_joint - p_proximal<br />
                  <span className="text-teal-400">v_distal</span> = p_distal - p_joint<br />
                  <span className="text-emerald-400">raw_angle</span> = arccos(dot(v_proximal, v_distal) / (norm(v_p) * norm(v_d))) * (180 / π)
                </div>

                <div className="text-slate-500">// 2. Dynamic EMA smoothing (α = 0.10)</div>
                <div className="bg-slate-950/80 p-3.5 rounded-lg border border-slate-800 text-slate-200">
                  <span className="text-cyan-400">filtered_angle</span> = (alpha * raw_angle) + ((1.0 - alpha) * prev_filtered_angle)<br />
                  <span className="text-slate-500">// Threshold cap: max frame-to-frame change ≤ 45.0°</span>
                </div>

                <div className="text-slate-500">// 3. Repetition detector hysteresis verification</div>
                <div className="bg-slate-950/80 p-3.5 rounded-lg border border-slate-800 text-emerald-300">
                  <span className="text-purple-400">if</span> filtered_angle &gt;= (target_angle - tolerance) <span className="text-purple-400">and</span> confirmation_frames &gt;= 2:<br />
                  &nbsp;&nbsp;state = <span className="text-amber-300">STATE_INFLECTION_CONFIRMED</span><br />
                  &nbsp;&nbsp;repetitions += 1<br />
                  &nbsp;&nbsp;feedback = <span className="text-emerald-400">"Good range of motion. Target movement reached."</span>
                </div>
              </div>

              {/* Live Status readout footer */}
              <div className="pt-4 border-t border-slate-800 flex flex-wrap items-center justify-between gap-3 text-[11px] text-slate-400">
                <div className="flex items-center gap-2">
                  <Zap className="w-3.5 h-3.5 text-cyan-400" />
                  <span>Validated vs Clinical Goniometer: <strong className="text-white">r = 0.96</strong></span>
                </div>
                <div className="text-emerald-400 font-semibold">
                  Zero Drift • Neutral Calibrated
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
