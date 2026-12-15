import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Play, ArrowRight, ChevronRight, CheckCircle2, RefreshCw } from 'lucide-react';
import { useTheme } from '../context/ThemeContext';
import { MOCK_PATIENTS, type Patient } from '../mock/patients';
import { SIX_CORE_EXERCISES } from '../mock/exercises';
import { mmxApi, type SavedPrescription, type SavedSessionReport } from '../services/mmxApi';

interface PatientDashboardPageProps {
  patientId?: string;
  patientName?: string;
  isGuest?: boolean;
  onOpenAuthModal?: () => void;
  onStartExercise: (exerciseId: string) => void;
  onViewSummary: (report?: SavedSessionReport) => void;
  onViewProgress: () => void;
}

function getCurrentWeekDates(): { label: string; dayNum: number; dateKey: string }[] {
  const now = new Date();
  const dayOfWeek = (now.getDay() + 6) % 7; // Monday = 0 .. Sunday = 6
  const monday = new Date(now);
  monday.setHours(0, 0, 0, 0);
  monday.setDate(now.getDate() - dayOfWeek);

  const labels = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];
  return labels.map((label, idx) => {
    const d = new Date(monday);
    d.setDate(monday.getDate() + idx);
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return { label, dayNum: d.getDate(), dateKey: `${yyyy}-${mm}-${dd}` };
  });
}

function toLocalDateKey(iso?: string): string | null {
  if (!iso) return null;
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return null;
  const yyyy = d.getFullYear();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return `${yyyy}-${mm}-${dd}`;
}

export const PatientDashboardPage: React.FC<PatientDashboardPageProps> = ({
  patientId = 'guest',
  patientName = 'Guest',
  isGuest = false,
  onOpenAuthModal,
  onStartExercise,
  onViewSummary,
  onViewProgress,
}) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  const patient: Patient = useMemo(() => {
    const matched = !isGuest ? MOCK_PATIENTS.find((p) => p.id === patientId) : undefined;
    if (matched) {
      return patientName ? { ...matched, name: patientName } : matched;
    }
    return {
      ...MOCK_PATIENTS[0],
      id: patientId,
      name: patientName || 'Guest',
      condition: isGuest ? 'Guest Rehabilitation Workspace' : 'Personal Rehabilitation Protocol',
      rehabWeek: 1,
      adherenceRate: 0,
      streakDays: 0,
      lastSession: 'No sessions yet',
      romHistory: [],
    };
  }, [patientId, patientName, isGuest]);
  const [savedReports, setSavedReports] = useState<SavedSessionReport[]>([]);
  const [savedPrescriptions, setSavedPrescriptions] = useState<SavedPrescription[]>([]);
  const [backendLive, setBackendLive] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const fetchDashboardData = useCallback(async () => {
    setIsLoading(true);
    try {
      const health = await mmxApi.checkHealth().catch(() => null);
      setBackendLive(health?.status === 'ok');
      if (isGuest) {
        setSavedReports([]);
        setSavedPrescriptions([]);
        return;
      }
      const [reportsRes, rxRes] = await Promise.all([
        mmxApi.getReports(),
        mmxApi.getPrescriptions(patient.id).catch(() => ({ count: 0, prescriptions: [] })),
      ]);
      setSavedReports(reportsRes.reports || []);
      setSavedPrescriptions(rxRes.prescriptions || []);
    } catch {
      setBackendLive(false);
    } finally {
      setIsLoading(false);
    }
  }, [patient.id, isGuest]);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const latestReport = savedReports[0] ?? null;
  const latestExercise = latestReport
    ? SIX_CORE_EXERCISES[latestReport.exercise] || SIX_CORE_EXERCISES.knee_flexion
    : SIX_CORE_EXERCISES.knee_flexion;
  const nextPrescribed = patient.prescribedExercises[0];

  const totalRepsLogged = useMemo(
    () => savedReports.reduce((sum, r) => sum + (r.repetitions || 0), 0),
    [savedReports]
  );

  const weekDays = useMemo(() => getCurrentWeekDates(), []);
  const activeDateKeys = useMemo(() => {
    const keys = new Set<string>();
    for (const r of savedReports) {
      const key = toLocalDateKey(r.end_time || r.start_time);
      if (key) keys.add(key);
    }
    return keys;
  }, [savedReports]);

  const sessionsThisWeekCount = useMemo(() => {
    const weekSet = new Set(weekDays.map((w) => w.dateKey));
    return savedReports.filter((r) => {
      const key = toLocalDateKey(r.end_time || r.start_time);
      return key ? weekSet.has(key) : false;
    }).length;
  }, [savedReports, weekDays]);

  const romTelemetryItems = useMemo(() => {
    const seen = new Set<string>();
    const items: {
      exerciseId: string;
      label: string;
      currentRom: number;
      target: number;
      baseline: number;
      fromBackend: boolean;
    }[] = [];

    for (const rom of patient.romHistory) {
      seen.add(rom.exerciseId);
      const matching = savedReports.filter((r) => r.exercise === rom.exerciseId && r.rom > 0);
      const bestRecorded = matching.length > 0 ? Math.max(...matching.map((r) => r.rom)) : null;
      items.push({
        exerciseId: rom.exerciseId,
        label: SIX_CORE_EXERCISES[rom.exerciseId]?.name || rom.exerciseId.replace(/_/g, ' '),
        currentRom: bestRecorded ?? rom.current,
        target: rom.target,
        baseline: rom.baseline,
        fromBackend: bestRecorded !== null,
      });
    }

    for (const rep of savedReports) {
      if (!seen.has(rep.exercise) && rep.rom > 0) {
        seen.add(rep.exercise);
        const matching = savedReports.filter((r) => r.exercise === rep.exercise && r.rom > 0);
        const bestRecorded = Math.max(...matching.map((r) => r.rom));
        const exDef = SIX_CORE_EXERCISES[rep.exercise];
        items.push({
          exerciseId: rep.exercise,
          label: exDef?.name || rep.exercise.replace(/_/g, ' '),
          currentRom: bestRecorded,
          target: exDef?.targetAngle ?? 90,
          baseline: exDef?.startAngle ?? 0,
          fromBackend: true,
        });
      }
    }

    return items;
  }, [patient.romHistory, savedReports]);

  // Ice Silver, Deep Aubergine & Marigold Palette
  const pageBg = isDark ? 'bg-[#0E1113] text-[#F0F2EE]' : 'bg-[#F8FAFC] text-[#0E1113]';
  const surfaceBg = isDark ? 'bg-[#14181B]' : 'bg-[#F8FAFC]';
  const subtleBg = isDark ? 'bg-[#1A1E21]' : 'bg-[#E2E8F0]';
  const borderCol = isDark ? 'border-white/15' : 'border-[#94A3B8]';
  const headingText = isDark ? 'text-[#F0F2EE]' : 'text-[#0E1113]';
  const mutedText = isDark ? 'text-[#94A3B8]' : 'text-[#475569]';
  const labelText = isDark ? 'text-slate-300' : 'text-[#475569]';
  const marigoldText = isDark ? 'text-[#C6F432]' : 'text-[#4D7C0F]';
  const trackBg = isDark ? 'bg-white/10' : 'bg-[#94A3B8]/70';

  return (
    <div className={`min-h-[calc(100vh-3.5rem)] font-body ${pageBg} transition-colors`}>
      {/* Patient Workspace Header Band */}
      <header className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
            <div className="space-y-1.5">
              <div className={`flex flex-wrap items-center gap-3 font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                <span>Patient Rehabilitation Workspace · Attending: {patient.attendingPhysio}</span>
                <span
                  className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded border text-[10px] ${
                    backendLive
                      ? `border-[#C6F432]/50 ${marigoldText} bg-[#C6F432]/10`
                      : `border-[#94A3B8] ${mutedText}`
                  }`}
                >
                  <span
                    className={`w-1.5 h-1.5 rounded-full ${
                      backendLive ? 'bg-[#C6F432] animate-pulse' : 'bg-slate-400'
                    }`}
                  />
                  {backendLive ? 'SQLITE SYNCED' : 'STANDALONE'}
                </span>
              </div>
              <h1 className={`text-2xl sm:text-3xl font-heading font-bold tracking-tight ${headingText}`}>
                Welcome back, {patient.name}
              </h1>
              <p className={`text-sm ${mutedText}`}>
                Protocol: <span className={`font-medium ${headingText}`}>{patient.diagnosis}</span> · Week{' '}
                <span className={`font-mono font-semibold ${marigoldText}`}>{patient.postOpWeek}</span>
              </p>
            </div>

            {/* Integrated Clinical Metrics & Primary CTA */}
            <div className="flex flex-wrap items-center gap-6 sm:gap-8">
              <div className={`flex items-center gap-6 sm:gap-8 pr-0 sm:pr-6 sm:border-r ${borderCol}`}>
                <div>
                  <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                    Recorded
                  </div>
                  <div className={`font-mono text-xl font-semibold ${marigoldText} mt-0.5`}>
                    {savedReports.length}{' '}
                    <span className={`text-xs font-normal ${labelText}`}>sessions</span>
                  </div>
                </div>
                <div>
                  <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                    Total Reps
                  </div>
                  <div className={`font-mono text-xl font-semibold ${headingText} mt-0.5`}>
                    {totalRepsLogged}
                  </div>
                </div>
                <div>
                  <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                    Latest ROM
                  </div>
                  <div className={`font-mono text-xl font-semibold ${marigoldText} mt-0.5`}>
                    {latestReport ? `${latestReport.rom.toFixed(1)}°` : `${nextPrescribed?.targetAngle ?? 90}°`}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2.5">
                <button
                  type="button"
                  onClick={fetchDashboardData}
                  disabled={isLoading}
                  className={`inline-flex items-center gap-1.5 px-3 py-2.5 rounded-md border ${borderCol} hover:border-[#C6F432] ${headingText} text-xs font-mono font-semibold transition-colors cursor-pointer disabled:opacity-50`}
                  title="Sync latest sessions from SQLite backend"
                >
                  <RefreshCw className={`w-3.5 h-3.5 ${marigoldText} ${isLoading ? 'animate-spin' : ''}`} />
                  <span>SYNC</span>
                </button>

                <button
                  type="button"
                  onClick={() => onStartExercise(nextPrescribed?.exerciseId || 'knee_flexion')}
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-md bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] text-sm font-semibold transition-colors cursor-pointer"
                >
                  <Play className="w-4 h-4 fill-current" />
                  Start Next Session
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Workspace Grid */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-10">
          {/* Left Column (8 cols): Prescribed Routine + Session Insight + History */}
          <div className="lg:col-span-8 space-y-10">
            {/* Prescribed Rehabilitation Routine */}
            <section>
              <div className={`flex flex-col sm:flex-row sm:items-end justify-between gap-2 pb-4 border-b ${borderCol}`}>
                <div>
                  <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                    Clinician Prescribed
                  </div>
                  <h2 className={`text-xl font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                    Today&apos;s Rehabilitation Routine
                  </h2>
                </div>
                <span className={`font-mono text-xs ${labelText} font-medium`}>
                  {patient.prescribedExercises.length} EXERCISES · EST. 18 MIN
                </span>
              </div>

              <div className={`divide-y ${borderCol} border-b ${borderCol}`}>
                {patient.prescribedExercises.map((pex, idx) => {
                  const latestRx = savedPrescriptions.find((rx) => rx.exercise_id === pex.exerciseId);
                  const effTarget = latestRx ? latestRx.target_angle : pex.targetAngle;
                  const effSets = latestRx ? latestRx.sets : pex.sets;
                  const effReps = latestRx ? latestRx.target_reps : pex.targetReps;
                  const effTempo = latestRx ? latestRx.tempo_seconds : pex.tempoSeconds;
                  const matching = savedReports.filter((r) => r.exercise === pex.exerciseId);
                  const recordedCount = matching.length;
                  const recordedReps = matching.reduce((sum, r) => sum + (r.repetitions || 0), 0);

                  return (
                    <div
                      key={pex.exerciseId}
                      className={`py-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4 transition-colors ${
                        isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-[#F8FAFC]'
                      }`}
                    >
                      <div className="space-y-1">
                        <div className="flex items-center gap-2.5">
                          <span className={`font-mono text-xs ${marigoldText} font-semibold`}>
                            0{idx + 1}
                          </span>
                          <h3 className={`text-base font-semibold tracking-tight ${headingText}`}>
                            {pex.exerciseName}
                          </h3>
                          <span className={`font-mono text-[11px] uppercase px-1.5 py-0.5 rounded border ${borderCol} ${subtleBg} ${mutedText}`}>
                            {pex.side}
                          </span>
                        </div>
                        <p className={`text-xs sm:text-sm ${mutedText} pl-6`}>
                          Target <span className={`font-mono font-semibold ${marigoldText}`}>{effTarget}°</span> ·{' '}
                          {effSets} sets × {effReps} reps · {effTempo}s tempo
                          {latestRx && <span className={`ml-2 font-mono text-[10px] ${marigoldText}`}>(Clinician Synced)</span>}
                        </p>
                      </div>

                      <div className="flex items-center justify-between sm:justify-end gap-5 pl-6 sm:pl-0">
                        <div className="text-left sm:text-right font-mono text-xs">
                          <div className={`text-[10px] uppercase ${labelText}`}>
                            {recordedCount > 0 ? 'SQLite Recorded' : 'Prescribed Goal'}
                          </div>
                          <div className={`font-semibold ${recordedCount > 0 ? marigoldText : headingText}`}>
                            {recordedCount > 0
                              ? `${recordedCount} sessions · ${recordedReps} reps`
                              : `${pex.frequencyPerWeek} sessions / wk`}
                          </div>
                        </div>

                        <button
                          type="button"
                          onClick={() => onStartExercise(pex.exerciseId)}
                          className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded border border-[#C6F432]/60 ${marigoldText} hover:bg-[#C6F432] hover:text-[#0E1113] font-medium text-xs transition-colors cursor-pointer`}
                        >
                          <span>Start</span>
                          <ArrowRight className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>

            {/* Latest Session Performance */}
            <section>
              <div className={`flex flex-col sm:flex-row sm:items-end justify-between gap-2 pb-4 border-b ${borderCol}`}>
                <div>
                  <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                    {latestReport ? `Latest Recorded Session · #${latestReport.id}` : 'Latest Recorded Session'}
                  </div>
                  <h2 className={`text-xl font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                    {latestReport
                      ? `${latestExercise.name} (${latestReport.joint.split('_')[0].toUpperCase()})`
                      : 'No Live Sessions Recorded Yet'}
                  </h2>
                </div>
                {latestReport && (
                  <button
                    type="button"
                    onClick={() => onViewSummary(latestReport)}
                    className={`inline-flex items-center gap-1 text-xs font-medium ${marigoldText} hover:underline cursor-pointer self-start sm:self-auto`}
                  >
                    <span>View full session report</span>
                    <ChevronRight className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              {latestReport ? (
                <div className={`border-b ${borderCol} mt-2`}>
                  <div className={`flex flex-wrap items-center justify-between gap-2 py-3 border-b ${borderCol} font-mono text-xs`}>
                    <span className={labelText}>
                      {latestReport.end_time
                        ? `Completed ${new Date(latestReport.end_time).toLocaleString()}`
                        : `Session #${latestReport.id}`}
                    </span>
                    <span className={`inline-flex items-center gap-1.5 ${marigoldText} font-semibold`}>
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      {latestReport.session_source === 'live_webcam' ? 'Live Webcam · SQLite' : 'Legacy Record · SQLite'}
                    </span>
                  </div>

                  <div className={`grid grid-cols-1 sm:grid-cols-3 divide-y sm:divide-y-0 sm:divide-x ${borderCol}`}>
                    <div className="py-5 sm:pr-6">
                      <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                        Peak ROM Reached
                      </div>
                      <div className={`font-mono text-2xl font-semibold ${marigoldText} mt-1`}>
                        {latestReport.rom.toFixed(1)}°
                      </div>
                      <div className={`text-xs mt-1 ${labelText}`}>
                        Prescribed target:{' '}
                        <span className={`font-mono font-medium ${headingText}`}>
                          {latestExercise.targetAngle}°
                        </span>
                      </div>
                    </div>

                    <div className="py-5 sm:px-6">
                      <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                        Repetitions
                      </div>
                      <div className={`font-mono text-2xl font-semibold ${headingText} mt-1`}>
                        {latestReport.repetitions} <span className={`text-sm font-normal ${labelText}`}>reps</span>
                      </div>
                      <div className={`text-xs mt-1 ${marigoldText} font-medium`}>
                        {latestReport.target_reached ? 'Target threshold reached' : 'In progress'}
                      </div>
                    </div>

                    <div className="py-5 sm:pl-6">
                      <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                        Session Duration
                      </div>
                      <div className={`font-mono text-2xl font-semibold ${headingText} mt-1`}>
                        {Math.round(latestReport.duration_seconds)}s
                      </div>
                      <div className={`text-xs mt-1 ${mutedText}`}>
                        {latestReport.feedback || 'Controlled alignment'}
                      </div>
                    </div>
                  </div>

                  <div className={`py-3.5 border-t ${borderCol} text-xs leading-relaxed ${mutedText}`}>
                    <strong className={`${marigoldText} font-semibold`}>Clinical Note:</strong>{' '}
                    Recorded {latestReport.repetitions} repetitions of {latestExercise.name} with{' '}
                    {latestReport.rom.toFixed(1)}° peak range of motion over{' '}
                    {Math.round(latestReport.duration_seconds)}s (
                    {latestReport.feedback || 'Controlled execution'}).
                  </div>
                </div>
              ) : (
                <div className={`border-b ${borderCol} py-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4`}>
                  <div className="space-y-1">
                    <div className={`text-sm font-semibold ${headingText}`}>
                      Complete a live session to record real telemetry
                    </div>
                    <p className={`text-xs ${mutedText}`}>
                      Start any exercise above, perform repetitions on camera, and click END SESSION to persist readings to SQLite.
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => onStartExercise(nextPrescribed?.exerciseId || 'shoulder_raise')}
                    className="px-4 py-2 rounded bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-semibold uppercase cursor-pointer shrink-0"
                  >
                    Record First Session
                  </button>
                </div>
              )}
            </section>

            {/* Recent Session History (from SQLite) */}
            {savedReports.length > 0 && (
              <section>
                <div className={`flex items-end justify-between pb-3 border-b ${borderCol}`}>
                  <div>
                    <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                      SQLite Session Log
                    </div>
                    <h2 className={`text-lg font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                      Recent Session History
                    </h2>
                  </div>
                  <span className={`font-mono text-xs ${labelText}`}>
                    Showing {Math.min(6, savedReports.length)} of {savedReports.length}
                  </span>
                </div>

                <div className={`border-b ${borderCol} mt-2 overflow-x-auto`}>
                  <table className="w-full text-left border-collapse text-sm">
                    <thead>
                      <tr className={`border-b ${borderCol} font-mono text-[11px] uppercase ${mutedText}`}>
                        <th className="py-2.5 pr-4 font-medium">Recorded</th>
                        <th className="py-2.5 px-4 font-medium">Exercise</th>
                        <th className="py-2.5 px-4 font-medium">Peak ROM</th>
                        <th className="py-2.5 px-4 font-medium">Reps</th>
                        <th className="py-2.5 px-4 font-medium">Duration</th>
                        <th className="py-2.5 pl-4 font-medium text-right">Report</th>
                      </tr>
                    </thead>
                    <tbody className={`divide-y ${borderCol}`}>
                      {savedReports.slice(0, 6).map((rep) => {
                        const exMeta = SIX_CORE_EXERCISES[rep.exercise];
                        const sideLabel = rep.joint?.split('_')[0]?.toUpperCase() || '';
                        return (
                          <tr key={rep.id} className={isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-[#F8FAFC]/60'}>
                            <td className={`py-2.5 pr-4 font-mono text-xs ${labelText} whitespace-nowrap`}>
                              {rep.end_time
                                ? new Date(rep.end_time).toLocaleString([], {
                                    month: 'short',
                                    day: 'numeric',
                                    hour: '2-digit',
                                    minute: '2-digit',
                                  })
                                : `#${rep.id}`}
                            </td>
                            <td className={`py-2.5 px-4 font-medium ${headingText}`}>
                              {exMeta?.name || rep.exercise.replace(/_/g, ' ')}{' '}
                              <span className={`font-mono text-[10px] ${labelText}`}>
                                ({sideLabel ? `${sideLabel} · ` : ''}{rep.session_source === 'live_webcam' ? 'LIVE' : 'LEGACY'})
                              </span>
                            </td>
                            <td className={`py-2.5 px-4 font-mono text-xs ${marigoldText} font-semibold`}>
                              {rep.rom.toFixed(1)}°
                            </td>
                            <td className={`py-2.5 px-4 font-mono text-xs font-semibold ${headingText}`}>
                              {rep.repetitions}
                            </td>
                            <td className={`py-2.5 px-4 font-mono text-xs ${labelText}`}>
                              {Math.round(rep.duration_seconds)}s
                            </td>
                            <td className="py-2.5 pl-4 text-right">
                              <button
                                type="button"
                                onClick={() => onViewSummary(rep)}
                                className={`text-xs font-medium ${marigoldText} hover:underline cursor-pointer`}
                              >
                                Open
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </section>
            )}
          </div>

          {/* Right Column (4 cols): Joint ROM Measurements & Weekly Activity */}
          <aside className={`lg:col-span-4 lg:border-l ${borderCol} lg:pl-8 space-y-10`}>
            {/* Joint Range of Motion Measurements */}
            <section>
              <div className={`flex items-end justify-between pb-4 border-b ${borderCol}`}>
                <div>
                  <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                    Joint Telemetry
                  </div>
                  <h2 className={`text-lg font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                    Range of Motion Status
                  </h2>
                </div>
                <button
                  type="button"
                  onClick={onViewProgress}
                  className={`text-xs font-medium ${marigoldText} hover:underline cursor-pointer`}
                >
                  Trends →
                </button>
              </div>

              <div className={`divide-y ${borderCol}`}>
                {romTelemetryItems.map((item) => {
                  const percentage = Math.min(100, Math.round((item.currentRom / item.target) * 100));

                  return (
                    <div key={item.exerciseId} className="py-4 space-y-2">
                      <div className="flex items-baseline justify-between gap-2">
                        <span className={`text-sm font-medium ${headingText}`}>
                          {item.label}
                          {item.fromBackend && (
                            <span className={`ml-2 font-mono text-[10px] uppercase ${marigoldText}`}>
                              · SQLite
                            </span>
                          )}
                        </span>
                        <span className={`font-mono text-xs font-semibold ${headingText} whitespace-nowrap`}>
                          {item.currentRom.toFixed(1)}°{' '}
                          <span className={`font-normal ${labelText}`}>/ {item.target}°</span>
                        </span>
                      </div>

                      <div className={`w-full h-1.5 rounded-full overflow-hidden ${trackBg}`}>
                        <div
                          className="h-full bg-[#C6F432] transition-all duration-500 rounded-full"
                          style={{ width: `${percentage}%` }}
                        />
                      </div>

                      <div className={`flex items-center justify-between font-mono text-[11px] ${labelText}`}>
                        <span>Baseline {item.baseline}°</span>
                        <span className={`${marigoldText} font-semibold`}>{percentage}% of target</span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>

            {/* Weekly Rehabilitation Activity */}
            <section>
              <div className={`pb-4 border-b ${borderCol}`}>
                <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                  Consistency
                </div>
                <h2 className={`text-lg font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                  Weekly Rehabilitation Activity
                </h2>
              </div>

              <div className="pt-5 space-y-4">
                <div className="grid grid-cols-7 gap-2 text-center font-mono">
                  {weekDays.map((day, i) => (
                    <div key={`lbl-${i}`} className={`text-[10px] font-medium ${labelText}`}>
                      {day.label}
                    </div>
                  ))}
                  {weekDays.map((day) => {
                    const completed = activeDateKeys.has(day.dateKey);
                    return (
                      <div
                        key={day.dateKey}
                        className={`h-9 rounded flex items-center justify-center text-xs font-semibold border transition-colors ${
                          completed
                            ? 'bg-[#C6F432] text-[#0E1113] border-[#C6F432]'
                            : `${surfaceBg} ${labelText} ${borderCol}`
                        }`}
                        title={completed ? `Session recorded on ${day.dateKey}` : day.dateKey}
                      >
                        {day.dayNum}
                      </div>
                    );
                  })}
                </div>

                <div className={`pt-3 border-t ${borderCol} flex items-center justify-between text-xs`}>
                  <span className={mutedText}>Recorded this week</span>
                  <span className={`font-mono font-semibold ${marigoldText}`}>
                    {sessionsThisWeekCount} {sessionsThisWeekCount === 1 ? 'session' : 'sessions'}
                  </span>
                </div>
              </div>
            </section>
          </aside>
        </div>
      </main>
    </div>
  );
};
