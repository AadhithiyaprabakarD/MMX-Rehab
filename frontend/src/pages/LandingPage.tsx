import React from 'react';
import { ArrowRight, ArrowUpRight, Play, BookOpen, Stethoscope } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { LiveSkeletonSimulator } from '../components/landing/LiveSkeletonSimulator';
import { SIX_CORE_EXERCISES } from '../mock/exercises';

interface LandingPageProps {
  onStartSession?: (exerciseId: string) => void;
  onOpenLibrary?: () => void;
  onOpenClinician?: () => void;
}

const PIPELINE_STAGES = [
  {
    step: '01',
    title: 'Standard Webcam Capture',
    spec: '640×480 · 30+ FPS · Zero Wearables',
    detail:
      'Captures patient movement directly from any laptop or desktop camera via requestVideoFrameCallback without external sensors or calibration markers.',
  },
  {
    step: '02',
    title: '33-Landmark Pose Estimation',
    spec: 'MediaPipe Tasks Vision · GPU Delegate',
    detail:
      'Runs pose_landmarker_lite in-browser to extract 3D world coordinates (metres) with visibility gating and outlier jump rejection.',
  },
  {
    step: '03',
    title: 'Vector Kinematics & One Euro',
    spec: 'atan2(|v₁ × v₂|, v₁ · v₂) · OneEuroFilter3D',
    detail:
      'Filters each joint axis adaptively—suppressing static jitter while preserving fast movement responsiveness—before computing 3D joint angles.',
  },
  {
    step: '04',
    title: 'Live Guidance & Session Debrief',
    spec: 'Hysteresis Rep Counter · SQLite History',
    detail:
      'Drives real-time canvas biofeedback and voice cues at <80 ms latency, then persists completed ROM series and form telemetry to the clinical backend.',
  },
];

export const LandingPage: React.FC<LandingPageProps> = ({
  onStartSession,
  onOpenLibrary,
  onOpenClinician,
}) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';
  const exercises = Object.values(SIX_CORE_EXERCISES);

  const pageBg = isDark ? 'bg-[#0E1113] text-[#F0F2EE]' : 'bg-[#F8FAFC] text-[#0E1113]';
  const surfaceBg = isDark ? 'bg-[#14181B]' : 'bg-[#F8FAFC]';
  const subtleBg = isDark ? 'bg-[#1A1E21]' : 'bg-[#E2E8F0]';
  const borderCol = isDark ? 'border-white/15' : 'border-[#94A3B8]';
  const mutedText = isDark ? 'text-[#94A3B8]' : 'text-[#475569]';
  const labelText = isDark ? 'text-slate-300' : 'text-[#475569]';
  const marigoldText = isDark ? 'text-[#C6F432]' : 'text-[#4D7C0F]';

  return (
    <div className={`min-h-[calc(100vh-3.5rem)] font-body ${pageBg} transition-colors`}>
      {/* Editorial Hero Section */}
      <section className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 lg:py-16">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12 items-center">
            {/* Left Editorial Copy */}
            <div className="lg:col-span-7 space-y-6">
              <div className="flex items-center gap-3">
                <span className="inline-block w-2 h-2 rounded-full bg-[#C6F432]" />
                <span className={`font-mono text-[11px] uppercase tracking-[0.14em] ${labelText}`}>
                  Clinical Biomechanics · Browser-Native Pose Telemetry
                </span>
              </div>

              <h1 className="text-3xl sm:text-4xl lg:text-[44px] font-heading font-bold tracking-tight leading-[1.12]">
                Precision joint-angle tracking for physical rehabilitation, using only a standard webcam.
              </h1>

              <p className={`text-base sm:text-lg leading-relaxed max-w-2xl ${mutedText}`}>
                MMX combines client-side 3D pose estimation, adaptive One Euro filtering, and
                clinician-configured range-of-motion targets to guide patients through every repetition
                with measurable clinical telemetry.
              </p>

              {/* Primary & Secondary Actions */}
              <div className="flex flex-wrap items-center gap-3 pt-1">
                <button
                  type="button"
                  onClick={() => onStartSession?.('shoulder_raise')}
                  className="inline-flex items-center gap-2.5 px-5 py-3 text-sm font-semibold rounded bg-[#C6F432] hover:bg-[#A6D220] active:scale-[0.99] text-[#0E1113] transition-all cursor-pointer"
                >
                  <Play className="w-4 h-4 fill-current" />
                  Launch Live Session
                </button>

                <button
                  type="button"
                  onClick={() => onOpenLibrary?.()}
                  className={`inline-flex items-center gap-2 px-4 py-3 text-sm font-medium rounded-md border ${borderCol} hover:border-[#C6F432] transition-colors cursor-pointer`}
                >
                  <BookOpen className={`w-4 h-4 ${marigoldText}`} />
                  Exercise Catalogue
                </button>

                <button
                  type="button"
                  onClick={() => onOpenClinician?.()}
                  className={`inline-flex items-center gap-1.5 px-3 py-3 text-sm font-medium ${mutedText} hover:text-[#C6F432] transition-colors cursor-pointer`}
                >
                  <Stethoscope className="w-4 h-4" />
                  Clinician Workstation
                  <ArrowUpRight className="w-3.5 h-3.5" />
                </button>
              </div>

              {/* Integrated Specification Strip (No Cards) */}
              <div className={`grid grid-cols-2 sm:grid-cols-4 gap-6 pt-6 border-t ${borderCol}`}>
                <div>
                  <div className="font-mono text-2xl font-semibold tracking-tight">33</div>
                  <div className={`text-xs mt-0.5 ${labelText}`}>3D World Landmarks</div>
                </div>
                <div>
                  <div className="font-mono text-2xl font-semibold tracking-tight">&lt;80 ms</div>
                  <div className={`text-xs mt-0.5 ${labelText}`}>Capture-to-Overlay</div>
                </div>
                <div>
                  <div className="font-mono text-2xl font-semibold tracking-tight">±0.5°</div>
                  <div className={`text-xs mt-0.5 ${labelText}`}>Static Noise Floor</div>
                </div>
                <div>
                  <div className="font-mono text-2xl font-semibold tracking-tight">6</div>
                  <div className={`text-xs mt-0.5 ${labelText}`}>Validated Protocols</div>
                </div>
              </div>
            </div>

            {/* Right Interactive Telemetry Demonstration */}
            <div className="lg:col-span-5">
              <div className={`border ${borderCol} rounded-lg overflow-hidden bg-[#0E1113]`}>
                <div className="flex items-center justify-between px-4 py-2.5 border-b border-white/10 text-xs font-mono text-slate-300">
                  <span className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-[#C6F432]" />
                    LIVE KINEMATIC PREVIEW
                  </span>
                  <span className="text-slate-400">3D WORLD VECTOR</span>
                </div>
                <div className="p-2 sm:p-3">
                  <LiveSkeletonSimulator />
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Structured 4-Step Pipeline (Hairline-Divided, No Floating Cards) */}
      <section className={`border-b ${borderCol}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 lg:py-14">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 pb-8 border-b border-current/10">
            <div>
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${labelText}`}>
                Measurement Architecture
              </div>
              <h2 className="text-2xl font-heading font-bold tracking-tight mt-1">
                From raw webcam frames to clinical ROM telemetry
              </h2>
            </div>
            <p className={`text-sm max-w-md ${mutedText}`}>
              Real-time inference runs locally in the browser; only completed session metrics and
              angle series are persisted to the backend.
            </p>
          </div>

          <div className={`grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 divide-y md:divide-y-0 md:divide-x ${borderCol}`}>
            {PIPELINE_STAGES.map((stage, idx) => (
              <div
                key={stage.step}
                className={`py-6 ${idx === 0 ? 'lg:pr-6' : idx === 3 ? 'lg:pl-6' : 'lg:px-6'} md:px-5 first:md:pl-0 last:md:pr-0`}
              >
                <div className="flex items-baseline justify-between mb-3">
                  <span className={`font-mono text-xs font-semibold ${marigoldText}`}>
                    STEP {stage.step}
                  </span>
                </div>
                <h3 className="text-base font-semibold tracking-tight">{stage.title}</h3>
                <div className={`font-mono text-[11px] mt-1 mb-3 ${labelText}`}>{stage.spec}</div>
                <p className={`text-sm leading-relaxed ${mutedText}`}>{stage.detail}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Clinical Protocol Index Table */}
      <section className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 lg:py-14">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-6">
            <div>
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${labelText}`}>
                Supported Protocols
              </div>
              <h2 className="text-2xl font-heading font-bold tracking-tight mt-1">
                Six core rehabilitation movements
              </h2>
            </div>
            <button
              type="button"
              onClick={() => onOpenLibrary?.()}
              className={`inline-flex items-center gap-1.5 text-sm font-medium ${marigoldText} hover:underline cursor-pointer`}
            >
              Open full exercise catalogue
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>

          <div className={`border-t border-b ${borderCol}`}>
            {/* Mobile Compact Protocol Rows (< 640px) */}
            <div className={`sm:hidden divide-y ${borderCol}`}>
              {exercises.map((ex) => (
                <div key={ex.id} className="py-3.5 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <div className="font-semibold text-sm truncate">{ex.name}</div>
                    <div className={`text-xs ${labelText} truncate`}>
                      {ex.jointName} ({ex.side}) ·{' '}
                      <span className="font-mono">
                        {ex.startAngle}° → <span className={`${marigoldText} font-semibold`}>{ex.targetAngle}°</span>
                      </span>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => onStartSession?.(ex.id)}
                    className={`shrink-0 inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded border border-[#C6F432]/50 ${marigoldText} hover:bg-[#C6F432] hover:text-[#0E1113] transition-colors cursor-pointer`}
                  >
                    <Play className="w-3 h-3 fill-current" />
                    Start
                  </button>
                </div>
              ))}
            </div>

            {/* Desktop / Tablet Protocol Table */}
            <div className="hidden sm:block overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className={`border-b ${borderCol} font-mono text-[11px] uppercase tracking-wider ${labelText}`}>
                    <th className="py-3 pr-4 font-medium">Protocol</th>
                    <th className="py-3 px-4 font-medium">Joint &amp; Side</th>
                    <th className="py-3 px-4 font-medium hidden sm:table-cell">Plane</th>
                    <th className="py-3 px-4 font-medium">Start → Target</th>
                    <th className="py-3 px-4 font-medium hidden lg:table-cell">Clinical Focus</th>
                    <th className="py-3 pl-4 font-medium text-right">Action</th>
                  </tr>
                </thead>
                <tbody className={`divide-y ${borderCol} text-sm`}>
                  {exercises.map((ex) => (
                    <tr
                      key={ex.id}
                      className={`transition-colors ${isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-slate-50'}`}
                    >
                      <td className="py-3.5 pr-4">
                        <div className="font-semibold">{ex.name}</div>
                        <div className={`text-xs ${labelText}`}>{ex.clinicalName}</div>
                      </td>
                      <td className="py-3.5 px-4">
                        <span>{ex.jointName}</span>
                        <span className={`ml-2 font-mono text-[11px] uppercase ${labelText}`}>
                          ({ex.side})
                        </span>
                      </td>
                      <td className={`py-3.5 px-4 hidden sm:table-cell ${mutedText}`}>
                        {ex.primaryPlane}
                      </td>
                      <td className="py-3.5 px-4 font-mono text-xs whitespace-nowrap">
                        {ex.startAngle}° → <span className={`${marigoldText} font-semibold`}>{ex.targetAngle}°</span>
                      </td>
                      <td className={`py-3.5 px-4 hidden lg:table-cell max-w-xs truncate ${mutedText}`}>
                        {ex.description}
                      </td>
                      <td className="py-3.5 pl-4 text-right whitespace-nowrap">
                        <button
                          type="button"
                          onClick={() => onStartSession?.(ex.id)}
                          className={`inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-semibold rounded border border-[#C6F432]/50 ${marigoldText} hover:bg-[#C6F432] hover:text-[#0E1113] transition-colors cursor-pointer`}
                        >
                          <Play className="w-3 h-3 fill-current" />
                          Start
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      {/* Dual Workflow Section (Patient vs. Physiotherapist) */}
      <section className={`border-b ${borderCol}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className={`grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x ${borderCol}`}>
            <div className="pb-8 md:pb-0 md:pr-10 space-y-3">
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText}`}>
                Patient Workspace
              </div>
              <h3 className="text-xl font-semibold tracking-tight">
                Guided home sessions with instant form feedback
              </h3>
              <p className={`text-sm leading-relaxed ${mutedText}`}>
                Patients see only their prescribed protocol, live joint-angle arc, repetition
                progress, and post-session range-of-motion report without clinical clutter.
              </p>
              <button
                type="button"
                onClick={() => onStartSession?.('shoulder_raise')}
                className={`inline-flex items-center gap-1.5 text-sm font-medium ${marigoldText} hover:underline pt-1 cursor-pointer`}
              >
                Enter live rehabilitation session
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>

            <div className="pt-8 md:pt-0 md:pl-10 space-y-3">
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText}`}>
                Clinician Workstation
              </div>
              <h3 className="text-xl font-semibold tracking-tight">
                Longitudinal ROM review &amp; target prescription
              </h3>
              <p className={`text-sm leading-relaxed ${mutedText}`}>
                Physiotherapists review patient adherence, compare left/right joint symmetry,
                inspect angle-time series, and adjust target ranges per rehabilitation stage.
              </p>
              <button
                type="button"
                onClick={() => onOpenClinician?.()}
                className={`inline-flex items-center gap-1.5 text-sm font-medium ${marigoldText} hover:underline pt-1 cursor-pointer`}
              >
                Open clinician workstation
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Minimal Clinical Footer */}
      <footer className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 text-xs">
        <div className={`font-mono ${labelText}`}>
          MMX KINEMATICS LAB · REAL-TIME REHABILITATION TELEMETRY
        </div>
        <div className={labelText}>
          Algorithm-derived joint metrics support—not replace—clinical physiotherapy assessment.
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;
