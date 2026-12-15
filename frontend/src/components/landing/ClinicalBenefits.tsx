import React from 'react';
import { UserCheck, Stethoscope, TrendingUp, Clock, ShieldCheck, HeartHandshake } from 'lucide-react';
import { Badge } from '../ui/Badge';

export const ClinicalBenefits: React.FC = () => {
  return (
    <section id="clinical" className="py-24 bg-slate-950/70 border-t border-slate-800/80 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-3xl mx-auto mb-16">
          <Badge variant="green" dot className="mb-3">
            Healthcare Impact
          </Badge>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            Designed for Clinical Outcomes & Patient Comfort
          </h2>
          <p className="mt-4 text-slate-300 text-base sm:text-lg">
            Bridging the gap between clinic visits and daily home rehabilitation with verifiable kinematic data.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* For Patients Card */}
          <div className="rounded-2xl bg-slate-900/50 border border-slate-800 p-8 flex flex-col justify-between">
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-12 h-12 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
                  <UserCheck className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-2xl font-bold text-white">For Patients</h3>
                  <p className="text-xs text-cyan-300/80">Empowering Safe Recovery at Home</p>
                </div>
              </div>

              <div className="space-y-4 text-sm text-slate-300">
                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <h4 className="font-semibold text-white mb-1 flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-cyan-400" />
                    Zero Chance of "Doing It Wrong"
                  </h4>
                  <p className="text-xs text-slate-400">
                    Real-time audio-visual posture alerts immediately flag compensatory movements before incorrect habits form.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <h4 className="font-semibold text-white mb-1 flex items-center gap-2">
                    <Clock className="w-4 h-4 text-cyan-400" />
                    No Travel or Clinic Scheduling Hassle
                  </h4>
                  <p className="text-xs text-slate-400">
                    Perform rehab sessions whenever convenient in your living room, using your existing smartphone or laptop.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <h4 className="font-semibold text-white mb-1 flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-cyan-400" />
                    Measurable Mobility Progress
                  </h4>
                  <p className="text-xs text-slate-400">
                    Clear visual proof of joint angle improvements week over week gives patients motivation and confidence.
                  </p>
                </div>
              </div>
            </div>

            <div className="mt-8 pt-4 border-t border-slate-800 text-xs text-slate-400 font-mono">
              PATIENT SATISFACTION: 94% reported greater confidence during exercises
            </div>
          </div>

          {/* For Physical Therapists Card */}
          <div className="rounded-2xl bg-slate-900/50 border border-slate-800 p-8 flex flex-col justify-between">
            <div>
              <div className="flex items-center gap-3 mb-6">
                <div className="w-12 h-12 rounded-xl bg-teal-500/10 border border-teal-500/30 flex items-center justify-center text-teal-400">
                  <Stethoscope className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="text-2xl font-bold text-white">For Physical Therapists</h3>
                  <p className="text-xs text-teal-300/80">Objective Telemetry & Scalable Oversight</p>
                </div>
              </div>

              <div className="space-y-4 text-sm text-slate-300">
                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <h4 className="font-semibold text-white mb-1 flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-teal-400" />
                    Objective Range-of-Motion (ROM) Curves
                  </h4>
                  <p className="text-xs text-slate-400">
                    Replace subjective patient self-reports with exact degree-by-degree trajectory curves and rep completion metrics.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <h4 className="font-semibold text-white mb-1 flex items-center gap-2">
                    <HeartHandshake className="w-4 h-4 text-teal-400" />
                    Targeted Protocol Customization
                  </h4>
                  <p className="text-xs text-slate-400">
                    Adjust target angle thresholds, repetition goals, and confirmation tolerances tailored to each patient's stage of recovery.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/80">
                  <h4 className="font-semibold text-white mb-1 flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4 text-teal-400" />
                    Audit-Ready Clinical Documentation
                  </h4>
                  <p className="text-xs text-slate-400">
                    Export session validation summaries and compliance reports directly for insurance reimbursement and electronic health records.
                  </p>
                </div>
              </div>
            </div>

            <div className="mt-8 pt-4 border-t border-slate-800 text-xs text-slate-400 font-mono">
              CLINICAL EFFICIENCY: Manage 3x active patients with automated telemetry
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};
