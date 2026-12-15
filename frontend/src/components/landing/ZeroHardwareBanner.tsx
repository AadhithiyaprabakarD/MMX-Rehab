import React from 'react';
import { Smartphone, Check, X, Glasses } from 'lucide-react';
import { Badge } from '../ui/Badge';

export const ZeroHardwareBanner: React.FC = () => {
  return (
    <section id="hardware-freedom" className="py-20 bg-slate-950/60 border-y border-slate-800/80 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="text-center max-w-3xl mx-auto mb-14">
          <Badge variant="teal" dot className="mb-3">
            Core Innovation: Universal Access
          </Badge>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            XR Rehabilitation Without the $1,500 Gear.
          </h2>
          <p className="mt-4 text-slate-300 text-base sm:text-lg leading-relaxed">
            Traditional telerehabilitation forces patients to buy bulky VR headsets or wearable IMU sensors. MMX replaces all dedicated hardware with computer vision running directly on the device you already own.
          </p>
        </div>

        {/* Side-by-side Comparative Analysis */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-stretch">
          {/* Legacy Expensive Equipment Card */}
          <div className="rounded-2xl bg-slate-900/40 border border-red-500/20 p-8 flex flex-col justify-between relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-red-500/5 rounded-bl-full pointer-events-none" />
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="p-2.5 rounded-xl bg-red-500/10 text-red-400 border border-red-500/20">
                    <Glasses className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white">Traditional XR / Sensor Setups</h3>
                    <p className="text-xs text-slate-400">High barrier to clinical adoption</p>
                  </div>
                </div>
                <span className="text-xs font-mono font-bold text-red-400 px-2.5 py-1 bg-red-500/10 rounded-full border border-red-500/30">
                  $1,200 – $3,500+
                </span>
              </div>

              <ul className="space-y-4 text-sm text-slate-300">
                <li className="flex items-start gap-3">
                  <X className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
                  <span><strong>Dedicated VR Headsets:</strong> Heavy, causes motion sickness, isolates patient from physical room surroundings.</span>
                </li>
                <li className="flex items-start gap-3">
                  <X className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
                  <span><strong>Wearable IMU Sensors & Straps:</strong> Frequent Bluetooth sync failures, sensor drift, tedious strapping before each session.</span>
                </li>
                <li className="flex items-start gap-3">
                  <X className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
                  <span><strong>External Depth Cameras:</strong> Requires USB 3.0 hubs, tripod stands, and complex desktop setups.</span>
                </li>
                <li className="flex items-start gap-3">
                  <X className="w-5 h-5 text-red-400 shrink-0 mt-0.5" />
                  <span><strong>High Abandonment Rate:</strong> 64% of patients abandon home rehabilitation due to cumbersome equipment.</span>
                </li>
              </ul>
            </div>

            <div className="mt-8 pt-4 border-t border-slate-800 text-xs text-slate-400 font-mono">
              STATUS: Prohibitive for elderly & rural patients
            </div>
          </div>

          {/* MMX Camera-Only Innovation Card */}
          <div className="rounded-2xl bg-gradient-to-b from-slate-900 to-slate-900/90 border border-cyan-500/40 p-8 flex flex-col justify-between relative shadow-xl shadow-cyan-950/20">
            <div className="absolute top-0 right-0 w-36 h-36 bg-cyan-500/10 rounded-bl-full pointer-events-none blur-xl" />
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="p-2.5 rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-md shadow-cyan-500/20">
                    <Smartphone className="w-6 h-6" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white flex items-center gap-2">
                      MMX Platform
                      <span className="text-[10px] font-mono font-bold bg-cyan-500 text-slate-950 px-2 py-0.5 rounded-full">
                        INNOVATION
                      </span>
                    </h3>
                    <p className="text-xs text-cyan-300/80">Everyday Camera • Clinical Precision</p>
                  </div>
                </div>
                <span className="text-xs font-mono font-bold text-emerald-400 px-2.5 py-1 bg-emerald-500/10 rounded-full border border-emerald-500/30">
                  $0 Added Equipment
                </span>
              </div>

              <ul className="space-y-4 text-sm text-slate-200">
                <li className="flex items-start gap-3">
                  <Check className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
                  <span><strong>Standard Smartphone & Laptop Cameras:</strong> Works through any modern browser using front or rear cameras.</span>
                </li>
                <li className="flex items-start gap-3">
                  <Check className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
                  <span><strong>Augmented Camera Mirroring:</strong> Patients see their real body with digital skeleton, joint degrees, and guidance lines overlaid.</span>
                </li>
                <li className="flex items-start gap-3">
                  <Check className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
                  <span><strong>Zero Friction Onboarding:</strong> Open URL, grant camera permission, stand in frame, and start exercises immediately.</span>
                </li>
                <li className="flex items-start gap-3">
                  <Check className="w-5 h-5 text-cyan-400 shrink-0 mt-0.5" />
                  <span><strong>Mathematically Rigorous Kinematics:</strong> 3D landmark vectors with EMA smoothing yield clinical goniometer accuracy.</span>
                </li>
              </ul>
            </div>

            <div className="mt-8 pt-4 border-t border-slate-800 text-xs text-cyan-400 font-mono flex items-center justify-between">
              <span>STATUS: Universal Patient Accessibility</span>
              <span className="text-slate-400">WebRTC • WebGL • Canvas</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
