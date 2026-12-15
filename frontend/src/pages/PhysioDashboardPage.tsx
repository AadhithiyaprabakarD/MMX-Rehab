import React, { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, Save, Search, RefreshCw, Play, ArrowUpRight } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { MOCK_PATIENTS } from '../mock/patients';
import { SIX_CORE_EXERCISES } from '../mock/exercises';
import { mmxApi, type SavedPrescription, type SavedSessionReport } from '../services/mmxApi';

interface PhysioDashboardPageProps {
  onLaunchLiveSession: (exerciseId: string) => void;
  onViewProgress: () => void;
}

export const PhysioDashboardPage: React.FC<PhysioDashboardPageProps> = ({
  onLaunchLiveSession,
  onViewProgress,
}) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  const [selectedPatientId, setSelectedPatientId] = useState<string>('pt-001');
  const [activeTab, setActiveTab] = useState<'all' | 'needs_attention' | 'on_track'>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [savedReports, setSavedReports] = useState<SavedSessionReport[]>([]);
  const [savedPrescriptions, setSavedPrescriptions] = useState<SavedPrescription[]>([]);
  const [backendLive, setBackendLive] = useState<boolean>(false);

  const syncBackend = useCallback(async () => {
    try {
      const [health, reportsRes, rxRes] = await Promise.all([
        mmxApi.checkHealth().catch(() => null),
        mmxApi.getReports(),
        mmxApi.getPrescriptions(selectedPatientId).catch(() => ({ count: 0, prescriptions: [] })),
      ]);
      setBackendLive(health?.status === 'ok');
      setSavedReports(reportsRes.reports || []);
      setSavedPrescriptions(rxRes.prescriptions || []);
    } catch {
      setBackendLive(false);
    }
  }, [selectedPatientId]);

  useEffect(() => {
    syncBackend();
  }, [syncBackend]);

  const patient = MOCK_PATIENTS.find((p) => p.id === selectedPatientId) || MOCK_PATIENTS[0];

  const [protocolSettings, setProtocolSettings] = useState({
    exerciseId: 'knee_flexion',
    targetAngle: 110.0,
    targetReps: 10,
    sets: 3,
    tempoSeconds: 4,
    tolerance: 5.0,
    frequencyPerWeek: 5,
  });

  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const handleSaveProtocol = async () => {
    try {
      await mmxApi.savePrescription(
        {
          patient_id: patient.id,
          exercise_id: protocolSettings.exerciseId,
          target_angle: protocolSettings.targetAngle,
          target_reps: protocolSettings.targetReps,
          sets: protocolSettings.sets,
          tempo_seconds: protocolSettings.tempoSeconds,
          tolerance: protocolSettings.tolerance,
        },
        'physiotherapist'
      );
      setToastMessage(
        `Saved to SQLite for ${patient.name}: Target ${protocolSettings.targetAngle}°, ${protocolSettings.sets} sets × ${protocolSettings.targetReps} reps.`
      );
      syncBackend();
    } catch {
      setToastMessage(
        `Offline fallback: ${patient.name} target ${protocolSettings.targetAngle}° updated locally.`
      );
    }
    setTimeout(() => setToastMessage(null), 4000);
  };

  const filteredPatients = MOCK_PATIENTS.filter((p) => {
    if (activeTab === 'needs_attention' && p.status !== 'needs_attention') return false;
    if (activeTab === 'on_track' && p.status !== 'on_track') return false;
    if (searchQuery && !p.name.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    return true;
  });

  // Ice Silver, Deep Aubergine & Marigold Palette
  const pageBg = isDark ? 'bg-[#0E1113] text-[#F0F2EE]' : 'bg-[#F8FAFC] text-[#0E1113]';
  const surfaceBg = isDark ? 'bg-[#14181B]' : 'bg-[#F8FAFC]';
  const subtleBg = isDark ? 'bg-[#1A1E21]' : 'bg-[#E2E8F0]';
  const borderCol = isDark ? 'border-white/15' : 'border-[#94A3B8]';
  const headingText = isDark ? 'text-[#F0F2EE]' : 'text-[#0E1113]';
  const mutedText = isDark ? 'text-[#94A3B8]' : 'text-[#475569]';
  const labelText = isDark ? 'text-slate-300' : 'text-[#475569]';
  const marigoldText = isDark ? 'text-[#C6F432]' : 'text-[#4D7C0F]';

  return (
    <div className={`min-h-[calc(100vh-3.5rem)] font-body ${pageBg} transition-colors`}>
      {toastMessage && (
        <div className={`fixed top-16 right-6 z-50 px-4 py-3 rounded-md border border-[#C6F432] ${surfaceBg} ${headingText} font-mono text-xs flex items-center gap-2 shadow-lg`}>
          <CheckCircle2 className={`w-4 h-4 ${marigoldText}`} />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Workstation Header Band */}
      <header className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-7">
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
            <div className="space-y-1">
              <div className={`flex flex-wrap items-center gap-2 font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                <span>Clinician Workstation · Dr. Aris Thorne, PT, DPT</span>
                <span className={labelText}>·</span>
                <span className={labelText}>
                  {backendLive ? `SQLite Connected (${savedReports.length} Sessions)` : 'Standalone'}
                </span>
              </div>
              <h1 className={`text-2xl sm:text-3xl font-heading font-bold tracking-tight ${headingText}`}>
                Patient Caseload &amp; Protocol Studio
              </h1>
            </div>

            <div className={`flex items-center gap-6 font-mono text-xs`}>
              <div>
                <div className={`text-[10px] uppercase ${labelText}`}>Active Caseload</div>
                <div className={`text-lg font-bold ${headingText}`}>{MOCK_PATIENTS.length} Patients</div>
              </div>
              <div className={`pl-6 border-l ${borderCol}`}>
                <div className={`text-[10px] uppercase ${labelText}`}>Attention Required</div>
                <div className={`text-lg font-bold ${marigoldText}`}>
                  {MOCK_PATIENTS.filter((p) => p.status === 'needs_attention').length} Flagged
                </div>
              </div>
              <button
                type="button"
                onClick={syncBackend}
                className={`inline-flex items-center gap-1.5 px-3 py-2 rounded border ${borderCol} hover:border-[#C6F432] ${headingText} font-semibold transition-colors cursor-pointer`}
              >
                <RefreshCw className={`w-3.5 h-3.5 ${marigoldText}`} />
                <span>SYNC</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Workstation Split */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Left Rail (4 cols): Structured Patient Roster */}
          <aside className={`lg:col-span-4 border-t border-b ${borderCol} overflow-hidden`}>
            <div className={`py-4 border-b ${borderCol} space-y-3`}>
              <div className="relative">
                <Search className={`w-3.5 h-3.5 ${labelText} absolute left-3 top-2.5`} />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Filter patient roster..."
                  className={`w-full pl-8 pr-3 py-1.5 rounded border ${borderCol} ${subtleBg} ${headingText} text-xs font-mono focus:outline-none focus:border-[#C6F432]`}
                />
              </div>

              <div className={`flex items-center gap-4 border-b ${borderCol} font-mono text-[11px] uppercase`}>
                {(
                  [
                    { id: 'all', label: 'All' },
                    { id: 'needs_attention', label: 'Flagged' },
                    { id: 'on_track', label: 'On Track' },
                  ] as const
                ).map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => setActiveTab(tab.id)}
                    className={`pb-2 border-b-2 transition-colors cursor-pointer ${
                      activeTab === tab.id
                        ? `border-[#C6F432] ${marigoldText} font-semibold`
                        : `border-transparent ${labelText} hover:text-current`
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
            </div>

            <div className={`divide-y ${borderCol}`}>
              {filteredPatients.map((p) => {
                const isSelected = p.id === selectedPatientId;
                return (
                  <button
                    key={p.id}
                    type="button"
                    onClick={() => setSelectedPatientId(p.id)}
                    className={`w-full text-left p-4 transition-colors cursor-pointer border-l-2 ${
                      isSelected
                        ? `border-l-[#C6F432] ${subtleBg}`
                        : `border-l-transparent ${isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-[#E2E8F0]/50'}`
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className={`font-heading font-semibold text-sm ${headingText}`}>{p.name}</span>
                      <span
                        className={`font-mono text-[10px] uppercase font-semibold ${
                          p.status === 'needs_attention' ? marigoldText : 'text-emerald-500'
                        }`}
                      >
                        {p.status === 'needs_attention' ? 'Review' : 'On Track'}
                      </span>
                    </div>
                    <div className={`text-xs ${mutedText} truncate mt-0.5`}>{p.diagnosis}</div>
                    <div className={`flex items-center justify-between font-mono text-[11px] ${labelText} mt-2`}>
                      <span>Week {p.postOpWeek}</span>
                      <span>Adherence {p.adherenceRate}%</span>
                    </div>
                  </button>
                );
              })}
            </div>
          </aside>

          {/* Right Workstation (8 cols): Patient Profile, Prescribed Table, Live SQLite Log & Controls */}
          <section className={`lg:col-span-8 lg:border-l ${borderCol} lg:pl-8 space-y-10`}>
            {/* Selected Patient Overview */}
            <div className={`border-b ${borderCol} pb-6`}>
              <div className={`pb-5 border-b ${borderCol} flex flex-col sm:flex-row sm:items-center justify-between gap-4`}>
                <div>
                  <div className={`font-mono text-[11px] uppercase tracking-wider ${marigoldText} font-semibold`}>
                    Patient Record · {patient.id.toUpperCase()}
                  </div>
                  <h2 className={`text-2xl font-heading font-bold ${headingText} mt-0.5`}>
                    {patient.name}
                  </h2>
                  <p className={`text-sm ${mutedText} mt-0.5`}>
                    {patient.diagnosis} · Post-Op Week {patient.postOpWeek}
                  </p>
                </div>

                <div className="flex items-center gap-3 font-mono text-xs">
                  <button
                    type="button"
                    onClick={onViewProgress}
                    className={`inline-flex items-center gap-1 px-3.5 py-2 rounded border ${borderCol} hover:border-[#C6F432] ${headingText} font-semibold cursor-pointer`}
                  >
                    <span>ROM Trends</span>
                    <ArrowUpRight className="w-3.5 h-3.5" />
                  </button>
                  <button
                    type="button"
                    onClick={() => onLaunchLiveSession(patient.prescribedExercises[0]?.exerciseId || 'knee_flexion')}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-bold uppercase cursor-pointer"
                  >
                    <Play className="w-3.5 h-3.5 fill-current" />
                    <span>Launch Live</span>
                  </button>
                </div>
              </div>

              {/* Prescribed Exercises Table */}
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse text-sm">
                  <thead>
                    <tr className={`border-b ${borderCol} ${subtleBg} font-mono text-[11px] uppercase ${mutedText}`}>
                      <th className="py-2.5 px-4 font-medium">Prescribed Exercise</th>
                      <th className="py-2.5 px-4 font-medium">Target ROM</th>
                      <th className="py-2.5 px-4 font-medium">Dosage</th>
                      <th className="py-2.5 px-4 font-medium">SQLite Telemetry</th>
                      <th className="py-2.5 px-4 font-medium text-right">Test</th>
                    </tr>
                  </thead>
                  <tbody className={`divide-y ${borderCol}`}>
                    {patient.prescribedExercises.map((pex) => {
                      const matching =
                        patient.id === 'pt-001'
                          ? savedReports.filter((r) => r.exercise === pex.exerciseId)
                          : [];
                      const bestRom = matching.length > 0 ? Math.max(...matching.map((r) => r.rom)) : null;

                      return (
                        <tr key={pex.exerciseId} className={isDark ? 'hover:bg-white/[0.02]' : 'hover:bg-[#E2E8F0]/40'}>
                          <td className={`py-3 px-4 font-medium ${headingText}`}>
                            {pex.exerciseName}
                            <span className={`ml-2 font-mono text-[10px] uppercase ${labelText}`}>({pex.side})</span>
                          </td>
                          <td className={`py-3 px-4 font-mono text-xs font-semibold ${marigoldText}`}>
                            {pex.targetAngle}°
                          </td>
                          <td className={`py-3 px-4 font-mono text-xs ${mutedText}`}>
                            {pex.sets} × {pex.targetReps} ({pex.tempoSeconds}s)
                          </td>
                          <td className={`py-3 px-4 font-mono text-xs ${labelText}`}>
                            {bestRom !== null
                              ? `${matching.length} sess · Peak ${bestRom.toFixed(1)}°`
                              : `${pex.completedThisWeek}/${pex.frequencyPerWeek} wk`}
                          </td>
                          <td className="py-3 px-4 text-right">
                            <button
                              type="button"
                              onClick={() => onLaunchLiveSession(pex.exerciseId)}
                              className={`font-mono text-xs font-semibold ${marigoldText} hover:underline cursor-pointer`}
                            >
                              Run →
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Live SQLite Session History for Sarah Chen */}
            {patient.id === 'pt-001' && savedReports.length > 0 && (
              <div className={`border-b ${borderCol} pb-6 overflow-hidden`}>
                <div className={`pb-3 border-b ${borderCol} flex items-center justify-between`}>
                  <div className={`font-mono text-xs uppercase tracking-wider ${marigoldText} font-semibold`}>
                    Live SQLite Sessions ({savedReports.length})
                  </div>
                  <span className={`font-mono text-[11px] ${labelText}`}>
                    {backendLive ? 'BACKEND LIVE' : 'CACHED'}
                  </span>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse text-sm">
                    <thead>
                      <tr className={`border-b ${borderCol} ${subtleBg} font-mono text-[11px] uppercase ${mutedText}`}>
                        <th className="py-2 px-4 font-medium">ID</th>
                        <th className="py-2 px-4 font-medium">Exercise</th>
                        <th className="py-2 px-4 font-medium">Peak ROM</th>
                        <th className="py-2 px-4 font-medium">Reps</th>
                        <th className="py-2 px-4 font-medium text-right">Duration</th>
                      </tr>
                    </thead>
                    <tbody className={`divide-y ${borderCol}`}>
                      {savedReports.slice(0, 5).map((rep) => (
                        <tr key={rep.id}>
                          <td className={`py-2 px-4 font-mono text-xs ${marigoldText} font-semibold`}>#{rep.id}</td>
                          <td className={`py-2 px-4 ${headingText}`}>
                            {SIX_CORE_EXERCISES[rep.exercise]?.name || rep.exercise.replace(/_/g, ' ')}
                          </td>
                          <td className={`py-2 px-4 font-mono text-xs ${marigoldText} font-semibold`}>
                            {rep.rom.toFixed(1)}°
                          </td>
                          <td className={`py-2 px-4 font-mono text-xs ${headingText}`}>{rep.repetitions}</td>
                          <td className={`py-2 px-4 font-mono text-xs text-right ${labelText}`}>
                            {Math.round(rep.duration_seconds)}s
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Prescription Controls */}
            <div className={`border-b ${borderCol} pb-4`}>
              <div className={`pb-4 border-b ${borderCol} flex flex-col sm:flex-row sm:items-center justify-between gap-4`}>
                <div>
                  <div className={`font-mono text-[11px] uppercase tracking-wider ${marigoldText} font-semibold`}>
                    Prescription Controls {savedPrescriptions.length > 0 ? `· ${savedPrescriptions.length} Saved in SQLite` : ''}
                  </div>
                  <h3 className={`text-lg font-heading font-bold ${headingText} mt-0.5`}>
                    Adjust Target Thresholds
                  </h3>
                </div>
                <button
                  type="button"
                  onClick={handleSaveProtocol}
                  className="inline-flex items-center gap-1.5 px-4 py-2 rounded bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase cursor-pointer"
                >
                  <Save className="w-3.5 h-3.5" />
                  <span>Save &amp; Sync Prescription</span>
                </button>
              </div>

              <div className={`grid grid-cols-1 sm:grid-cols-2 divide-y sm:divide-y-0 sm:divide-x ${borderCol} font-mono text-xs`}>
                <div className={`p-5 space-y-4 border-b ${borderCol}`}>
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className={labelText}>TARGET ROM ANGLE</span>
                      <strong className={`text-base ${marigoldText}`}>{protocolSettings.targetAngle}°</strong>
                    </div>
                    <input
                      type="range"
                      min="30"
                      max="180"
                      step="5"
                      value={protocolSettings.targetAngle}
                      onChange={(e) => setProtocolSettings({ ...protocolSettings, targetAngle: Number(e.target.value) })}
                      className="w-full accent-[#C6F432] cursor-pointer"
                    />
                  </div>
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className={labelText}>REPETITIONS PER SET</span>
                      <strong className={`text-base ${headingText}`}>{protocolSettings.targetReps} REPS</strong>
                    </div>
                    <input
                      type="range"
                      min="5"
                      max="20"
                      step="1"
                      value={protocolSettings.targetReps}
                      onChange={(e) => setProtocolSettings({ ...protocolSettings, targetReps: Number(e.target.value) })}
                      className="w-full accent-[#C6F432] cursor-pointer"
                    />
                  </div>
                </div>

                <div className="p-5 space-y-4">
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className={labelText}>SETS PER SESSION</span>
                      <strong className={`text-base ${headingText}`}>{protocolSettings.sets} SETS</strong>
                    </div>
                    <input
                      type="range"
                      min="1"
                      max="5"
                      step="1"
                      value={protocolSettings.sets}
                      onChange={(e) => setProtocolSettings({ ...protocolSettings, sets: Number(e.target.value) })}
                      className="w-full accent-[#C6F432] cursor-pointer"
                    />
                  </div>
                  <div className="space-y-1.5">
                    <div className="flex items-center justify-between">
                      <span className={labelText}>MOVEMENT TEMPO</span>
                      <strong className={`text-base ${marigoldText}`}>{protocolSettings.tempoSeconds}s / REP</strong>
                    </div>
                    <input
                      type="range"
                      min="2"
                      max="8"
                      step="1"
                      value={protocolSettings.tempoSeconds}
                      onChange={(e) => setProtocolSettings({ ...protocolSettings, tempoSeconds: Number(e.target.value) })}
                      className="w-full accent-[#C6F432] cursor-pointer"
                    />
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>
      </main>
    </div>
  );
};
