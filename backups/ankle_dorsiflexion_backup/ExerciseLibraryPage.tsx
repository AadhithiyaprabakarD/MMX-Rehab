import React, { useEffect, useMemo, useState } from 'react';
import { Play, ShieldAlert, ArrowRight, CheckCircle2 } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { SIX_CORE_EXERCISES } from '../mock/exercises';
import { mmxApi, type SavedSessionReport } from '../services/mmxApi';

interface ExerciseLibraryPageProps {
  onSelectExercise: (exerciseId: string) => void;
}

const STAGE_BY_EXERCISE: Record<string, string> = {
  knee_flexion: 'Early–Mid Mobility',
  squat: 'Functional Strength',
  hip_flexion: 'Mobility & Control',
  ankle_dorsiflexion: 'Seated Excursion',
  shoulder_raise: 'Two-Step Elevation',
  elbow_flexion: 'Upper Limb ROM',
};

export const ExerciseLibraryPage: React.FC<ExerciseLibraryPageProps> = ({
  onSelectExercise,
}) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  const [selectedCategory, setSelectedCategory] = useState<'all' | 'lower' | 'upper' | 'multi'>('all');
  const [activePreviewId, setActivePreviewId] = useState<string>('knee_flexion');
  const [savedReports, setSavedReports] = useState<SavedSessionReport[]>([]);
  const [backendSupportedCount, setBackendSupportedCount] = useState<number>(0);

  useEffect(() => {
    mmxApi
      .getReports()
      .then((res) => setSavedReports(res.reports || []))
      .catch(() => {});
    mmxApi
      .getExercises()
      .then((res) => setBackendSupportedCount((res.single_joint?.length || 0) + (res.multi_joint?.length || 0)))
      .catch(() => {});
  }, []);

  const exercises = Object.values(SIX_CORE_EXERCISES);

  const filtered = exercises.filter((ex) => {
    if (selectedCategory === 'lower' && !['knee_flexion', 'hip_flexion', 'ankle_dorsiflexion'].includes(ex.id)) return false;
    if (selectedCategory === 'upper' && !['shoulder_raise', 'elbow_flexion'].includes(ex.id)) return false;
    if (selectedCategory === 'multi' && ex.id !== 'squat') return false;
    return true;
  });

  const activeExercise = SIX_CORE_EXERCISES[activePreviewId] || filtered[0] || exercises[0];
  const activeReports = useMemo(
    () => savedReports.filter((r) => r.exercise === activeExercise.id),
    [savedReports, activeExercise.id]
  );
  const activeBestRom =
    activeReports.length > 0 ? Math.max(...activeReports.map((r) => r.rom)) : null;

  // Ice Silver, Deep Aubergine & Marigold Palette
  const pageBg = isDark ? 'bg-[#0E1113] text-[#F0F2EE]' : 'bg-[#F8FAFC] text-[#0E1113]';
  const surfaceBg = isDark ? 'bg-[#14181B]' : 'bg-[#F8FAFC]';
  const subtleBg = isDark ? 'bg-[#1A1E21]' : 'bg-[#E2E8F0]';
  const borderCol = isDark ? 'border-white/15' : 'border-[#94A3B8]';
  const headingText = isDark ? 'text-[#F0F2EE]' : 'text-[#0E1113]';
  const mutedText = isDark ? 'text-[#94A3B8]' : 'text-[#475569]';
  const labelText = isDark ? 'text-slate-300' : 'text-[#475569]';
  const marigoldText = isDark ? 'text-[#C6F432]' : 'text-[#4D7C0F]';

  const categories: { id: 'all' | 'lower' | 'upper' | 'multi'; label: string }[] = [
    { id: 'all', label: 'All Protocols' },
    { id: 'lower', label: 'Lower Limb' },
    { id: 'upper', label: 'Upper Limb' },
    { id: 'multi', label: 'Multi-Joint' },
  ];

  return (
    <div className={`min-h-[calc(100vh-3.5rem)] font-body ${pageBg} transition-colors`}>
      {/* Catalogue Header Band */}
      <header className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4 pb-6">
            <div className="space-y-1">
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                Reference Catalogue · MMX Kinematics Engine v1.0
                {backendSupportedCount > 0 ? ` · ${backendSupportedCount} Backend Models` : ''}
              </div>
              <h1 className={`text-2xl sm:text-3xl font-heading font-bold tracking-tight ${headingText}`}>
                Physiotherapy Exercise Catalogue
              </h1>
              <p className={`text-sm ${mutedText}`}>
                Anatomical landmark chains, target range-of-motion thresholds, and compensatory guards.
              </p>
            </div>

            <div className={`font-mono text-xs ${labelText}`}>
              Showing <span className={`font-semibold ${headingText}`}>{filtered.length}</span> of{' '}
              {exercises.length} protocols
            </div>
          </div>

          {/* Underline Category Filter Tabs (No Pill Chips) */}
          <nav className="flex items-center gap-6 overflow-x-auto" aria-label="Exercise categories">
            {categories.map((cat) => {
              const isActive = selectedCategory === cat.id;
              return (
                <button
                  key={cat.id}
                  type="button"
                  onClick={() => setSelectedCategory(cat.id)}
                  className={`pb-3 font-mono text-xs uppercase tracking-wider whitespace-nowrap border-b-2 transition-colors cursor-pointer ${
                    isActive
                      ? `border-[#C6F432] ${marigoldText} font-semibold`
                      : `border-transparent ${labelText} hover:text-current`
                  }`}
                >
                  {cat.label}
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      {/* Main Catalogue Split */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10 items-start">
          {/* Left Rail (4 cols): Hairline-Divided Protocol Index */}
          <aside className={`lg:col-span-4 border-t border-b ${borderCol}`}>
            <div className={`divide-y ${borderCol}`}>
              {filtered.map((ex, idx) => {
                const isSelected = ex.id === activeExercise.id;
                const matching = savedReports.filter((r) => r.exercise === ex.id);
                const bestRom = matching.length > 0 ? Math.max(...matching.map((r) => r.rom)) : null;

                return (
                  <button
                    key={ex.id}
                    type="button"
                    onClick={() => setActivePreviewId(ex.id)}
                    className={`w-full text-left py-4 px-4 transition-colors cursor-pointer border-l-2 ${
                      isSelected
                        ? `border-l-[#C6F432] ${surfaceBg}`
                        : `border-l-transparent ${isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-[#F8FAFC]/70'}`
                    }`}
                  >
                    <div className="flex items-baseline justify-between gap-2">
                      <div className="flex items-baseline gap-2 min-w-0">
                        <span className={`font-mono text-xs font-semibold ${isSelected ? marigoldText : labelText}`}>
                          0{idx + 1}
                        </span>
                        <span className={`font-heading font-semibold text-base truncate ${headingText}`}>
                          {ex.name}
                        </span>
                      </div>
                      <span className={`font-mono text-xs font-semibold whitespace-nowrap ${marigoldText}`}>
                        {ex.startAngle}° → {ex.targetAngle}°
                      </span>
                    </div>

                    <div className={`flex items-center justify-between gap-2 mt-1 pl-6 font-mono text-[11px] ${labelText}`}>
                      <span>
                        {ex.jointName} · {ex.side.toUpperCase()}
                      </span>
                      <span>
                        {bestRom !== null
                          ? `SQLite: ${matching.length}s · ${bestRom.toFixed(1)}°`
                          : STAGE_BY_EXERCISE[ex.id] || ex.primaryPlane}
                      </span>
                    </div>
                  </button>
                );
              })}
            </div>
          </aside>

          {/* Right Panel (8 cols): Open Clinical Protocol Sheet (No Box Wrapper) */}
          <section className={`lg:col-span-8 lg:border-l ${borderCol} lg:pl-8`}>
            {/* Protocol Sheet Header */}
            <div className={`pb-6 border-b ${borderCol} flex flex-col sm:flex-row sm:items-center justify-between gap-4`}>
              <div>
                <div className="flex flex-wrap items-center gap-2 font-mono text-[11px] uppercase tracking-wider">
                  <span className={marigoldText}>{activeExercise.clinicalName}</span>
                  <span className={labelText}>·</span>
                  <span className={labelText}>{STAGE_BY_EXERCISE[activeExercise.id] || 'Clinical Protocol'}</span>
                </div>
                <h2 className={`text-2xl font-heading font-bold tracking-tight ${headingText} mt-1`}>
                  {activeExercise.name}
                </h2>
              </div>

              <button
                type="button"
                onClick={() => onSelectExercise(activeExercise.id)}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-md bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase transition-colors cursor-pointer shrink-0"
              >
                <Play className="w-3.5 h-3.5 fill-current" />
                <span>Launch Session</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>

            {/* Anatomical Vector Blueprint (SVG) */}
            <div className={`py-6 border-b ${borderCol}`}>
              <div className="flex items-center justify-between mb-3 font-mono text-[11px] uppercase">
                <span className={labelText}>3D World Vector Geometry</span>
                <span className={marigoldText}>
                  {activeExercise.proximalLandmark} → {activeExercise.jointLandmark} → {activeExercise.distalLandmark}
                </span>
              </div>

              <div className="w-full h-[210px] rounded bg-[#0E1113] border border-white/10 p-4 relative overflow-hidden flex items-center justify-center select-none">
                <svg viewBox="0 0 400 200" className="w-full h-full">
                  {/* Reference grid lines */}
                  <line x1="20" y1="120" x2="380" y2="120" stroke="rgba(237,242,247,0.08)" strokeDasharray="4 4" />
                  <line x1="200" y1="20" x2="200" y2="180" stroke="rgba(237,242,247,0.08)" strokeDasharray="4 4" />

                  {/* Proximal Ray */}
                  <line x1="115" y1="42" x2="200" y2="120" stroke="#94A3B8" strokeWidth="2.5" />
                  {/* Distal Ray */}
                  <line x1="200" y1="120" x2="315" y2="158" stroke="#C6F432" strokeWidth="3" />

                  {/* Angle Arc */}
                  <path
                    d="M 164 87 A 48 48 0 0 1 245 135"
                    fill="none"
                    stroke="#C6F432"
                    strokeWidth="2"
                    strokeDasharray="3 2"
                  />

                  {/* Proximal Landmark */}
                  <circle cx="115" cy="42" r="5" fill="#94A3B8" stroke="#0E1113" strokeWidth="1.5" />
                  <text x="105" y="30" fill="#94A3B8" fontSize="10" fontFamily="JetBrains Mono" textAnchor="end">
                    {activeExercise.proximalLandmark}
                  </text>

                  {/* Active Joint Landmark Reticle */}
                  <circle cx="200" cy="120" r="7" fill="#C6F432" stroke="#0E1113" strokeWidth="2" />
                  <circle cx="200" cy="120" r="16" fill="none" stroke="#C6F432" strokeWidth="1" strokeDasharray="2 2" opacity="0.65" />
                  <text x="200" y="156" fill="#C6F432" fontSize="11" fontFamily="JetBrains Mono" fontWeight="bold" textAnchor="middle">
                    θ JOINT: {activeExercise.jointLandmark}
                  </text>

                  {/* Distal Landmark */}
                  <circle cx="315" cy="158" r="5" fill="#F0F2EE" stroke="#0E1113" strokeWidth="1.5" />
                  <text x="385" y="176" fill="#F0F2EE" fontSize="10" fontFamily="JetBrains Mono" textAnchor="end">
                    {activeExercise.distalLandmark}
                  </text>

                  {/* Calculated Angle Overlay */}
                  <text x="215" y="88" fill="#F0F2EE" fontSize="14" fontFamily="JetBrains Mono" fontWeight="bold">
                    Target θ = {activeExercise.targetAngle}°
                  </text>
                </svg>
              </div>
            </div>

            {/* Integrated 4-Column Specification Strip (No Nested Cards) */}
            <div className={`grid grid-cols-2 sm:grid-cols-4 divide-y sm:divide-y-0 sm:divide-x ${borderCol} border-b ${borderCol}`}>
              <div className="p-4">
                <div className={`font-mono text-[10px] uppercase ${labelText}`}>Start Position</div>
                <div className={`font-mono text-base font-semibold ${headingText} mt-1`}>
                  {activeExercise.startAngle}° Neutral
                </div>
              </div>
              <div className="p-4">
                <div className={`font-mono text-[10px] uppercase ${labelText}`}>Target Range</div>
                <div className={`font-mono text-base font-semibold ${marigoldText} mt-1`}>
                  {activeExercise.targetAngle}° (±{activeExercise.tolerance}°)
                </div>
              </div>
              <div className="p-4">
                <div className={`font-mono text-[10px] uppercase ${labelText}`}>Anatomical Plane</div>
                <div className={`font-mono text-base font-semibold ${headingText} mt-1`}>
                  {activeExercise.primaryPlane}
                </div>
              </div>
              <div className="p-4">
                <div className={`font-mono text-[10px] uppercase ${labelText}`}>Direction</div>
                <div className={`font-mono text-base font-semibold uppercase ${headingText} mt-1`}>
                  {activeExercise.direction}
                </div>
              </div>
            </div>

            {/* Clinical Instructions & Compensatory Guards */}
            <div className={`grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x ${borderCol}`}>
              <div className="py-6 md:pr-6 space-y-2">
                <div className={`font-mono text-[11px] uppercase tracking-wider ${marigoldText} font-semibold`}>
                  Movement Instructions &amp; Indications
                </div>
                <p className={`text-sm leading-relaxed ${mutedText}`}>
                  {activeExercise.description}
                </p>
                <div className={`pt-2 font-mono text-xs ${labelText}`}>
                  Hysteresis confirmation: {activeExercise.confirmationFrames} frames · Target zone [{activeExercise.targetZone[0]}°–{activeExercise.targetZone[1]}°]
                </div>
              </div>

              <div className="py-6 md:pl-6 space-y-2">
                <div className={`flex items-center gap-1.5 font-mono text-[11px] uppercase tracking-wider ${marigoldText} font-semibold`}>
                  <ShieldAlert className="w-3.5 h-3.5" />
                  <span>Compensatory Movement Guards</span>
                </div>
                <ul className={`space-y-1.5 text-sm ${mutedText}`}>
                  {activeExercise.compensatoryChecks.map((check, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <span className={`font-mono text-xs ${marigoldText} mt-0.5`}>•</span>
                      <span>{check}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            {/* Live SQLite History Strip for Selected Exercise */}
            <div className={`py-4 border-t border-b ${borderCol} flex flex-wrap items-center justify-between gap-2 font-mono text-xs`}>
              <span className={`inline-flex items-center gap-1.5 ${mutedText}`}>
                <CheckCircle2 className={`w-3.5 h-3.5 ${marigoldText}`} />
                {activeReports.length > 0
                  ? `${activeReports.length} recorded SQLite session(s) · Best Peak ROM: ${activeBestRom?.toFixed(1)}°`
                  : 'No live sessions recorded for this protocol yet'}
              </span>
              <button
                type="button"
                onClick={() => onSelectExercise(activeExercise.id)}
                className={`font-semibold ${marigoldText} hover:underline cursor-pointer`}
              >
                Start {activeExercise.name} →
              </button>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
};
