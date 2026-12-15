import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { ArrowRight, RefreshCw, Database } from 'lucide-react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  ReferenceLine,
} from 'recharts';
import { useTheme } from '../context/ThemeContext';
import { SIX_CORE_EXERCISES } from '../mock/exercises';
import { mmxApi, type SavedSessionReport } from '../services/mmxApi';

interface ProgressPageProps {
  patientName?: string;
  isGuest?: boolean;
  onStartSession: (exerciseId: string) => void;
  onGoToDashboard: () => void;
}

const EXERCISE_SERIES_COLORS: Record<string, string> = {
  knee_flexion: '#C6F432',
  squat: '#38BDF8',
  hip_flexion: '#F472B6',
  shoulder_raise: '#A78BFA',
  elbow_flexion: '#34D399',
};

type TrajectoryMetric = 'rom' | 'reps';

function getReportDateKey(report: SavedSessionReport): string {
  const raw = report.end_time || report.start_time;
  if (!raw) return 'Unknown';
  const parsed = new Date(raw);
  if (Number.isNaN(parsed.getTime())) return 'Unknown';
  const year = parsed.getFullYear();
  const month = String(parsed.getMonth() + 1).padStart(2, '0');
  const day = String(parsed.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function formatDayLabel(dateKey: string): string {
  if (dateKey === 'Unknown') return 'Unknown';
  const [y, m, d] = dateKey.split('-').map(Number);
  const dt = new Date(y, (m || 1) - 1, d || 1);
  return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

export const ProgressPage: React.FC<ProgressPageProps> = ({
  patientName = 'Guest',
  isGuest = false,
  onStartSession,
  onGoToDashboard,
}) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  const [selectedExerciseKey, setSelectedExerciseKey] = useState<string>('all');
  const [trajectoryMetric, setTrajectoryMetric] = useState<TrajectoryMetric>('rom');
  const [savedReports, setSavedReports] = useState<SavedSessionReport[]>([]);
  const [backendLive, setBackendLive] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const fetchProgressData = useCallback(async () => {
    setIsLoading(true);
    try {
      const health = await mmxApi.checkHealth().catch(() => null);
      setBackendLive(health?.status === 'ok');
      if (isGuest) {
        setSavedReports([]);
        return;
      }
      const reportsRes = await mmxApi.getReports();
      setSavedReports(reportsRes.reports || []);
    } catch {
      setBackendLive(false);
    } finally {
      setIsLoading(false);
    }
  }, [isGuest]);

  useEffect(() => {
    fetchProgressData();
  }, [fetchProgressData]);

  const isAllExercises = selectedExerciseKey === 'all';
  const activeExercise = SIX_CORE_EXERCISES[selectedExerciseKey] || SIX_CORE_EXERCISES.knee_flexion;

  const matchingReports = useMemo(() => {
    const filtered = isAllExercises
      ? savedReports
      : savedReports.filter((r) => r.exercise === selectedExerciseKey);
    return [...filtered].sort((a, b) => {
      const da = getReportDateKey(a);
      const db = getReportDateKey(b);
      if (da !== db) return da.localeCompare(db);
      return a.id - b.id;
    });
  }, [savedReports, selectedExerciseKey, isAllExercises]);

  const recordedExerciseKeys = useMemo(() => {
    const present = new Set(savedReports.map((r) => r.exercise));
    return Object.keys(SIX_CORE_EXERCISES).filter((key) => present.has(key));
  }, [savedReports]);

  // Daily trajectory grouped by calendar day (YYYY-MM-DD) for all exercises or a single exercise
  const dailyChartData = useMemo(() => {
    const dayMap = new Map<string, Record<string, number | string>>();

    matchingReports.forEach((r) => {
      const dateKey = getReportDateKey(r);
      let entry = dayMap.get(dateKey);
      if (!entry) {
        entry = {
          dateKey,
          label: formatDayLabel(dateKey),
          sessions: 0,
          reps: 0,
          rom: 0,
        };
        dayMap.set(dateKey, entry);
      }

      entry.sessions = Number(entry.sessions) + 1;
      entry.reps = Number(entry.reps) + (r.repetitions || 0);
      entry.rom = Number(Math.max(Number(entry.rom) || 0, r.rom || 0).toFixed(1));

      // Per-exercise daily aggregates for the multi-exercise view
      const romKey = `${r.exercise}_rom`;
      const repsKey = `${r.exercise}_reps`;
      entry[romKey] = Number(Math.max(Number(entry[romKey]) || 0, r.rom || 0).toFixed(1));
      entry[repsKey] = (Number(entry[repsKey]) || 0) + (r.repetitions || 0);
    });

    return Array.from(dayMap.values()).sort((a, b) =>
      String(a.dateKey).localeCompare(String(b.dateKey))
    );
  }, [matchingReports]);

  const activeDaysCount = useMemo(
    () => new Set(matchingReports.map(getReportDateKey).filter((d) => d !== 'Unknown')).size,
    [matchingReports]
  );

  const bestRom = useMemo(
    () => (matchingReports.length > 0 ? Math.max(...matchingReports.map((r) => r.rom)) : 0),
    [matchingReports]
  );
  const totalReps = useMemo(
    () => matchingReports.reduce((sum, r) => sum + (r.repetitions || 0), 0),
    [matchingReports]
  );
  const avgDuration = useMemo(
    () =>
      matchingReports.length > 0
        ? Math.round(
            matchingReports.reduce((sum, r) => sum + (r.duration_seconds || 0), 0) / matchingReports.length
          )
        : 0,
    [matchingReports]
  );

  const symmetryData = useMemo(() => {
    const keys = ['knee_flexion', 'shoulder_raise', 'elbow_flexion'];
    return keys.map((key) => {
      const leftReps = savedReports.filter((r) => r.exercise === key && r.joint?.startsWith('left'));
      const rightReps = savedReports.filter((r) => r.exercise === key && r.joint?.startsWith('right'));
      const leftMax = leftReps.length > 0 ? Math.max(...leftReps.map((r) => r.rom)) : 0;
      const rightMax = rightReps.length > 0 ? Math.max(...rightReps.map((r) => r.rom)) : 0;
      return {
        joint: SIX_CORE_EXERCISES[key]?.name || key,
        leftSide: Number(leftMax.toFixed(1)),
        rightSide: Number(rightMax.toFixed(1)),
      };
    });
  }, [savedReports]);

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
      {/* Header Band with Underline Protocol Tabs */}
      <header className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-8">
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4 pb-6">
            <div className="space-y-1">
              <div className={`flex flex-wrap items-center gap-2 font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                <span>
                  Longitudinal Biomechanics · {isGuest ? 'Guest Mode' : `Patient: ${patientName}`}
                </span>
                <span className={labelText}>·</span>
                <span className={labelText}>
                  {backendLive ? `SQLite · ${savedReports.length} Sessions` : 'Standalone'}
                </span>
              </div>
              <h1 className={`text-2xl sm:text-3xl font-heading font-bold tracking-tight ${headingText}`}>
                Progress &amp; Joint Mobility Trends
              </h1>
            </div>

            <div className="flex items-center gap-2.5 font-mono text-xs">
              <button
                type="button"
                onClick={fetchProgressData}
                disabled={isLoading}
                className={`inline-flex items-center gap-1.5 px-3 py-2.5 rounded-md border ${borderCol} hover:border-[#C6F432] ${headingText} font-semibold uppercase transition-colors cursor-pointer`}
              >
                <RefreshCw className={`w-3.5 h-3.5 ${marigoldText} ${isLoading ? 'animate-spin' : ''}`} />
                <span>SYNC</span>
              </button>
              <button
                type="button"
                onClick={() => onStartSession(isAllExercises ? (recordedExerciseKeys[0] || 'knee_flexion') : selectedExerciseKey)}
                className="inline-flex items-center gap-2 px-5 py-2.5 rounded-md bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-bold uppercase transition-colors cursor-pointer"
              >
                <span>Launch Session</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>

          {/* Underline Protocol Tabs */}
          <nav className="flex flex-wrap items-center gap-x-4 gap-y-1 sm:gap-6" aria-label="Protocol filter">
            <button
              type="button"
              onClick={() => setSelectedExerciseKey('all')}
              className={`pb-2 sm:pb-3 font-mono text-xs uppercase tracking-wider whitespace-nowrap border-b-2 transition-colors cursor-pointer ${
                isAllExercises
                  ? `border-[#C6F432] ${marigoldText} font-semibold`
                  : `border-transparent ${labelText} hover:text-current`
              }`}
            >
              All Exercises {savedReports.length > 0 ? `(${savedReports.length})` : ''}
            </button>
            {Object.entries(SIX_CORE_EXERCISES).map(([key, ex]) => {
              const isSelected = selectedExerciseKey === key;
              const count = savedReports.filter((r) => r.exercise === key).length;
              return (
                <button
                  key={key}
                  type="button"
                  onClick={() => setSelectedExerciseKey(key)}
                  className={`pb-2 sm:pb-3 font-mono text-xs uppercase tracking-wider whitespace-nowrap border-b-2 transition-colors cursor-pointer ${
                    isSelected
                      ? `border-[#C6F432] ${marigoldText} font-semibold`
                      : `border-transparent ${labelText} hover:text-current`
                  }`}
                >
                  {ex.name} {count > 0 ? `(${count})` : ''}
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-10">
        {/* Full-Width ROM Progression Panel (Open Band) */}
        <section className={`border-b ${borderCol} pb-8`}>
          <div className={`pb-4 border-b ${borderCol} flex flex-col lg:flex-row lg:items-end justify-between gap-4`}>
            <div>
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                {matchingReports.length > 0
                  ? `SQLite Session Trajectory · ${activeDaysCount} Active ${activeDaysCount === 1 ? 'Day' : 'Days'}`
                  : 'Reference Baseline (No Recordings Yet)'}
              </div>
              <h2 className={`text-xl font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                {isAllExercises
                  ? `All Exercises — Daily ${trajectoryMetric === 'rom' ? 'Peak ROM' : 'Repetitions'} Over Days`
                  : `${activeExercise.name} — Daily ${trajectoryMetric === 'rom' ? `Peak ROM vs Target (${activeExercise.targetAngle}°)` : 'Repetitions Over Days'}`}
              </h2>
            </div>

            <div className="flex flex-wrap items-center gap-4 font-mono text-xs">
              <div className={`inline-flex rounded-md border ${borderCol} overflow-hidden`}>
                <button
                  type="button"
                  onClick={() => setTrajectoryMetric('rom')}
                  className={`px-3 py-1.5 text-[11px] uppercase tracking-wider font-semibold transition-colors cursor-pointer ${
                    trajectoryMetric === 'rom'
                      ? 'bg-[#C6F432] text-[#0E1113]'
                      : `${labelText} hover:text-current`
                  }`}
                >
                  Peak ROM (°)
                </button>
                <button
                  type="button"
                  onClick={() => setTrajectoryMetric('reps')}
                  className={`px-3 py-1.5 text-[11px] uppercase tracking-wider font-semibold transition-colors cursor-pointer ${
                    trajectoryMetric === 'reps'
                      ? 'bg-[#C6F432] text-[#0E1113]'
                      : `${labelText} hover:text-current`
                  }`}
                >
                  Total Reps
                </button>
              </div>

              {isAllExercises ? (
                <div className="flex flex-wrap items-center gap-3">
                  {recordedExerciseKeys.map((key) => (
                    <button
                      key={key}
                      type="button"
                      onClick={() => setSelectedExerciseKey(key)}
                      className={`inline-flex items-center gap-1.5 ${labelText} hover:text-current transition-colors cursor-pointer`}
                      title={`Filter to ${SIX_CORE_EXERCISES[key]?.name}`}
                    >
                      <span
                        className="w-2.5 h-2.5 rounded-full"
                        style={{ backgroundColor: EXERCISE_SERIES_COLORS[key] || '#C6F432' }}
                      />
                      <span>{SIX_CORE_EXERCISES[key]?.name || key}</span>
                    </button>
                  ))}
                </div>
              ) : (
                <div className="flex items-center gap-5">
                  <span className={`flex items-center gap-1.5 ${marigoldText} font-semibold`}>
                    <span className="w-3 h-1 bg-[#C6F432] rounded-full" />
                    {trajectoryMetric === 'rom' ? 'Daily Peak ROM (°)' : 'Daily Total Reps'}
                  </span>
                  {trajectoryMetric === 'rom' && (
                    <span className="flex items-center gap-1.5 text-emerald-500 font-semibold">
                      <span className="w-3 h-0.5 border-t-2 border-dashed border-emerald-500" />
                      Target ({activeExercise.targetAngle}°)
                    </span>
                  )}
                </div>
              )}
            </div>
          </div>

          <div className="py-6">
            {dailyChartData.length === 0 ? (
              <div className={`h-[280px] w-full flex flex-col items-center justify-center border border-dashed ${borderCol} rounded-md text-center px-4`}>
                <div className={`font-mono text-xs uppercase tracking-wider ${marigoldText} font-semibold`}>
                  No Recorded Sessions for {isAllExercises ? 'Any Exercise' : activeExercise.name}
                </div>
                <p className={`text-sm ${mutedText} mt-1 max-w-md`}>
                  Complete a live rehabilitation session to plot daily performance across days.
                </p>
              </div>
            ) : (
              <div className="h-[280px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={dailyChartData} margin={{ top: 15, right: 20, left: -10, bottom: 5 }}>
                    <CartesianGrid stroke={isDark ? 'rgba(255,255,255,0.07)' : 'rgba(15,23,42,0.08)'} strokeDasharray="3 3" />
                    <XAxis
                      dataKey="label"
                      tick={{ fill: '#94A3B8', fontSize: 11, fontFamily: 'JetBrains Mono' }}
                      padding={{ left: 20, right: 20 }}
                    />
                    <YAxis
                      domain={trajectoryMetric === 'rom' ? [0, 190] : [0, 'auto']}
                      tick={{ fill: '#94A3B8', fontSize: 11, fontFamily: 'JetBrains Mono' }}
                      unit={trajectoryMetric === 'rom' ? '°' : ''}
                      allowDecimals={false}
                    />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#0E1113',
                        borderColor: '#C6F432',
                        borderRadius: '6px',
                        fontFamily: 'JetBrains Mono',
                        fontSize: '12px',
                        color: '#F0F2EE',
                      }}
                      formatter={(value: unknown, name: unknown) => {
                        const unit = trajectoryMetric === 'rom' ? '°' : ' reps';
                        const nameStr = String(name);
                        if (isAllExercises) {
                          const exKey = nameStr.replace(/_(rom|reps)$/, '');
                          return [`${value}${unit}`, SIX_CORE_EXERCISES[exKey]?.name || exKey];
                        }
                        return [`${value}${unit}`, trajectoryMetric === 'rom' ? 'Daily Peak ROM' : 'Daily Total Reps'];
                      }}
                    />
                    {!isAllExercises && trajectoryMetric === 'rom' && (
                      <ReferenceLine
                        y={activeExercise.targetAngle}
                        stroke="#10B981"
                        strokeDasharray="4 4"
                        strokeWidth={2}
                        label={{
                          value: `TARGET: ${activeExercise.targetAngle}°`,
                          fill: '#10B981',
                          fontSize: 10,
                          position: 'insideTopRight',
                        }}
                      />
                    )}
                    {isAllExercises ? (
                      recordedExerciseKeys.map((key) => {
                        const color = EXERCISE_SERIES_COLORS[key] || '#C6F432';
                        return (
                          <Line
                            key={key}
                            type="monotone"
                            dataKey={`${key}_${trajectoryMetric}`}
                            name={`${key}_${trajectoryMetric}`}
                            stroke={color}
                            strokeWidth={2.5}
                            connectNulls
                            dot={{ fill: color, r: 5, strokeWidth: 1.5, stroke: '#0E1113' }}
                            activeDot={{ fill: color, stroke: '#F0F2EE', strokeWidth: 2, r: 7 }}
                          />
                        );
                      })
                    ) : (
                      <Line
                        type="monotone"
                        dataKey={trajectoryMetric}
                        stroke="#C6F432"
                        strokeWidth={3}
                        connectNulls
                        dot={{ fill: '#C6F432', r: 5, strokeWidth: 1.5, stroke: '#0E1113' }}
                        activeDot={{ fill: '#C6F432', stroke: '#F0F2EE', strokeWidth: 2, r: 7 }}
                      />
                    )}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          {/* Hairline-Divided 3-Column Analytical Summary Strip */}
          <div className={`grid grid-cols-1 sm:grid-cols-3 divide-y sm:divide-y-0 sm:divide-x ${borderCol} border-t ${borderCol}`}>
            <div className="p-5">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                Recorded Sessions · Active Days
              </div>
              <div className={`font-mono text-2xl font-bold ${marigoldText} mt-1`}>
                {matchingReports.length} <span className={`text-xs font-normal ${labelText}`}>sessions · {activeDaysCount}d</span>
              </div>
            </div>
            <div className="p-5">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                {isAllExercises ? 'Peak ROM · Exercises Tracked' : 'Best Recorded ROM'}
              </div>
              <div className={`font-mono text-2xl font-bold ${headingText} mt-1`}>
                {matchingReports.length > 0
                  ? isAllExercises
                    ? `${bestRom.toFixed(1)}° · ${recordedExerciseKeys.length}/6`
                    : `${bestRom.toFixed(1)}°`
                  : '—'}
              </div>
            </div>
            <div className="p-5">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                Total Reps · Avg Duration
              </div>
              <div className={`font-mono text-2xl font-bold ${marigoldText} mt-1`}>
                {totalReps} reps · {avgDuration}s
              </div>
            </div>
          </div>
        </section>

        {/* Bilateral Comparison + Recent SQLite Session Log */}
        <section className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div className={`lg:col-span-6 pb-6 lg:pb-0`}>
            <div className={`flex items-center justify-between pb-3 border-b ${borderCol} mb-4`}>
              <div>
                <div className={`font-mono text-[11px] uppercase tracking-wider ${marigoldText} font-semibold`}>
                  Bilateral Comparison (SQLite)
                </div>
                <h3 className={`font-heading font-bold text-lg ${headingText} mt-0.5`}>
                  Left vs Right Recorded Peak ROM
                </h3>
              </div>
              <Database className={`w-4 h-4 ${marigoldText}`} />
            </div>

            <div className="h-[220px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={symmetryData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <XAxis dataKey="joint" tick={{ fill: '#94A3B8', fontSize: 10, fontFamily: 'JetBrains Mono' }} />
                  <YAxis tick={{ fill: '#94A3B8', fontSize: 10, fontFamily: 'JetBrains Mono' }} unit="°" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0E1113',
                      borderColor: '#C6F432',
                      borderRadius: '6px',
                      fontFamily: 'JetBrains Mono',
                      fontSize: '12px',
                      color: '#F0F2EE',
                    }}
                  />
                  <Bar dataKey="leftSide" name="Left Side (°)" fill="#C6F432" radius={[3, 3, 0, 0]} />
                  <Bar dataKey="rightSide" name="Right Side (°)" fill="#64748B" radius={[3, 3, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className={`lg:col-span-6 lg:border-l ${borderCol} lg:pl-8 overflow-hidden`}>
            <div className={`pb-4 border-b ${borderCol} flex items-center justify-between`}>
              <div>
                <div className={`font-mono text-[11px] uppercase tracking-wider ${marigoldText} font-semibold`}>
                  Session Milestones
                </div>
                <h3 className={`font-heading font-bold text-lg ${headingText} mt-0.5`}>
                  Recent Recorded Sessions ({savedReports.length})
                </h3>
              </div>
              <button
                type="button"
                onClick={onGoToDashboard}
                className={`font-mono text-xs font-semibold ${marigoldText} hover:underline cursor-pointer`}
              >
                Dashboard →
              </button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className={`border-b ${borderCol} ${subtleBg} font-mono text-[11px] uppercase ${mutedText}`}>
                    <th className="py-2.5 px-4 font-medium">ID</th>
                    <th className="py-2.5 px-4 font-medium">Exercise</th>
                    <th className="py-2.5 px-4 font-medium">Peak ROM</th>
                    <th className="py-2.5 px-4 font-medium">Reps</th>
                    <th className="py-2.5 px-4 font-medium text-right">Duration</th>
                  </tr>
                </thead>
                <tbody className={`divide-y ${borderCol}`}>
                  {savedReports.slice(0, 5).map((rep) => (
                    <tr key={rep.id} className={isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-[#E2E8F0]/40'}>
                      <td className={`py-2.5 px-4 font-mono text-xs ${marigoldText} font-semibold`}>
                        #{rep.id}
                      </td>
                      <td className={`py-2.5 px-4 font-medium ${headingText}`}>
                        {SIX_CORE_EXERCISES[rep.exercise]?.name || rep.exercise.replace(/_/g, ' ')}
                      </td>
                      <td className={`py-2.5 px-4 font-mono text-xs ${marigoldText} font-semibold`}>
                        {rep.rom.toFixed(1)}°
                      </td>
                      <td className={`py-2.5 px-4 font-mono text-xs ${headingText}`}>{rep.repetitions}</td>
                      <td className={`py-2.5 px-4 font-mono text-xs text-right ${labelText}`}>
                        {Math.round(rep.duration_seconds)}s
                      </td>
                    </tr>
                  ))}
                  {savedReports.length === 0 && (
                    <tr>
                      <td colSpan={5} className={`py-6 px-4 text-center text-xs font-mono ${mutedText}`}>
                        Complete a live session to populate longitudinal trends.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
};
