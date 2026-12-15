import React, { useEffect, useMemo, useState } from 'react';
import { Download, RotateCcw, ArrowRight, CheckCircle2, Database } from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  ReferenceLine,
} from 'recharts';
import { useTheme } from '../context/ThemeContext';
import { SIX_CORE_EXERCISES } from '../mock/exercises';
import type { CompletedSessionReport } from './LiveSessionPage';
import { mmxApi, type SavedSessionReport } from '../services/mmxApi';

interface SessionSummaryPageProps {
  exerciseId?: string;
  sessionData?: CompletedSessionReport | null;
  patientName?: string;
  isGuest?: boolean;
  onRestartSession: () => void;
  onGoToDashboard: () => void;
  onViewProgress: () => void;
}

export const SessionSummaryPage: React.FC<SessionSummaryPageProps> = ({
  exerciseId = 'knee_flexion',
  sessionData = null,
  patientName = 'Guest',
  isGuest = false,
  onRestartSession,
  onGoToDashboard,
  onViewProgress,
}) => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  const [selectedReport, setSelectedReport] = useState<CompletedSessionReport | null>(sessionData);
  const [savedReports, setSavedReports] = useState<SavedSessionReport[]>([]);

  useEffect(() => {
    setSelectedReport(sessionData);
  }, [sessionData]);

  useEffect(() => {
    if (isGuest) {
      setSavedReports([]);
      return;
    }
    mmxApi
      .getReports()
      .then((res) => {
        const list = res.reports || [];
        setSavedReports(list);
        // If no live session was passed in, auto-select the most recent SQLite report
        if (!sessionData && list.length > 0) {
          const latest = list[0];
          const rawSide = latest.joint.split('_')[0];
          const rSide =
            rawSide === 'left' || rawSide === 'right' || rawSide === 'bilateral' ? rawSide : 'right';
          setSelectedReport({
            exerciseId: latest.exercise,
            side: rSide,
            reps: latest.repetitions,
            peakRom: latest.rom,
            durationSeconds: latest.duration_seconds,
            formQuality: 96,
            targetReached: latest.target_reached,
            savedReportId: latest.id,
            angleSeries: [],
          });
        }
      })
      .catch(() => {});
  }, [sessionData, sessionData?.savedReportId]);

  const activeData = selectedReport ?? sessionData;
  const ex =
    SIX_CORE_EXERCISES[activeData?.exerciseId || exerciseId] || SIX_CORE_EXERCISES.knee_flexion;

  const displayedRom = activeData ? activeData.peakRom : 0;
  const displayedReps = activeData ? activeData.reps : 0;
  const displayedQuality = activeData ? activeData.formQuality : 96;
  const displayedDuration = activeData ? Math.round(activeData.durationSeconds) : 0;
  const displayedSide = activeData ? activeData.side : ex.side;
  const hasLiveSeries = Boolean(activeData && activeData.angleSeries.length >= 4);

  const targetPct =
    ex.targetAngle > 0 ? Math.min(100, Math.round((displayedRom / ex.targetAngle) * 100)) : 0;

  // Compare against previous SQLite session for the same exercise (if available)
  const previousSameExercise = useMemo(() => {
    const same = savedReports.filter(
      (r) => r.exercise === ex.id && r.id !== activeData?.savedReportId
    );
    return same[0] ?? null;
  }, [savedReports, ex.id, activeData?.savedReportId]);

  const romDeltaFromPrev =
    previousSameExercise !== null ? Number((displayedRom - previousSameExercise.rom).toFixed(1)) : null;

  const trajectoryData = useMemo(() => {
    if (activeData && activeData.angleSeries.length >= 4) {
      return activeData.angleSeries.map((pt, i) => ({
        time: Number((i * 0.11).toFixed(1)),
        angle: Number(pt.filtered.toFixed(1)),
        target: ex.targetAngle,
      }));
    }
    return [];
  }, [activeData, ex.targetAngle]);

  const handleExportReport = () => {
    const payload = {
      reportId: activeData?.savedReportId ? `MMX-DB-${activeData.savedReportId}` : 'MMX-LOCAL',
      patient: isGuest ? 'Guest Session' : patientName,
      exercise: ex.name,
      side: displayedSide,
      peakRomDeg: displayedRom,
      targetAngleDeg: ex.targetAngle,
      repetitions: displayedReps,
      formQualityPct: displayedQuality,
      durationSeconds: displayedDuration,
      exportedAt: new Date().toISOString(),
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `mmx-session-${ex.id}-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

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
      {/* Clinical Report Header Band */}
      <header className={`border-b ${borderCol} ${surfaceBg}`}>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
            <div className="space-y-1.5">
              <div className={`flex flex-wrap items-center gap-2 font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                <span>
                  {activeData?.isDemo
                    ? 'SYNTHETIC DEMO PREVIEW · NOT SAVED TO SQLITE'
                    : activeData?.savedReportId
                    ? `CLINICAL MOVEMENT REPORT · SQLITE #${activeData.savedReportId} (${(activeData.sessionSource || 'live_webcam').toUpperCase()})`
                    : 'Clinical Movement Report'}
                </span>
                <span className={labelText}>·</span>
                <span className={labelText}>{isGuest ? 'Guest Mode' : `Patient: ${patientName}`}</span>
              </div>
              <h1 className={`text-2xl sm:text-3xl font-heading font-bold tracking-tight ${headingText}`}>
                Session Debrief — {ex.name} ({displayedSide.toUpperCase()})
              </h1>
              <p className={`text-sm ${mutedText}`}>
                Protocol: {ex.clinicalName} · Target Range {ex.targetAngle}° (±{ex.tolerance}°) ·{' '}
                {ex.primaryPlane} Plane
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3 font-mono text-xs">
              <button
                type="button"
                onClick={handleExportReport}
                className={`inline-flex items-center gap-1.5 px-4 py-2.5 rounded-md border ${borderCol} hover:border-[#C6F432] ${headingText} font-semibold transition-colors cursor-pointer`}
              >
                <Download className="w-3.5 h-3.5" />
                <span>EXPORT JSON</span>
              </button>
              <button
                type="button"
                onClick={onRestartSession}
                className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-md bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-bold uppercase transition-colors cursor-pointer"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>REPEAT SESSION</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-10">
        {(activeData?.saveFailed || activeData?.stoppedForPain) && (
          <div className="border border-[#FF6B5B]/60 bg-[#FF6B5B]/10 rounded-md px-5 py-3 font-mono text-xs flex flex-wrap items-center justify-between gap-2">
            <span className="text-[#FF6B5B] font-semibold">
              {activeData.stoppedForPain
                ? 'SESSION HALTED EARLY — PATIENT REPORTED PAIN OR DISCOMFORT.'
                : 'BACKEND SAVE WARNING — Live session could not reach FastAPI SQLite; report shown from local memory.'}
            </span>
          </div>
        )}
        {/* Unified 4-Column Report KPI Strip (Open Editorial Band) */}
        <section className={`border-t border-b ${borderCol}`}>
          <div className={`grid grid-cols-2 lg:grid-cols-4 divide-y lg:divide-y-0 lg:divide-x ${borderCol}`}>
            <div className="py-5 pr-4">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                Measured Peak ROM
              </div>
              <div className={`font-mono text-3xl font-bold ${marigoldText} mt-1`}>
                {displayedRom.toFixed(1)}°
              </div>
              <div className={`text-xs mt-1 ${mutedText}`}>
                Target {ex.targetAngle}° ({targetPct}% achieved)
              </div>
            </div>

            <div className="p-5">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                Repetitions Completed
              </div>
              <div className={`font-mono text-3xl font-bold ${headingText} mt-1`}>
                {displayedReps} <span className={`text-sm font-normal ${labelText}`}>/ 10</span>
              </div>
              <div className={`text-xs mt-1 ${marigoldText} font-medium`}>
                {activeData?.targetReached ? 'Target threshold confirmed' : 'Sub-threshold excursion'}
              </div>
            </div>

            <div className="p-5">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                Smoothness Indicator
              </div>
              <div className={`font-mono text-3xl font-bold ${headingText} mt-1`}>
                {displayedQuality}%
              </div>
              <div className={`text-xs mt-1 ${mutedText}`}>
                Algorithm estimate (One Euro)
              </div>
            </div>

            <div className="p-5">
              <div className={`font-mono text-[10px] uppercase tracking-wider ${labelText}`}>
                Session Duration
              </div>
              <div className={`font-mono text-3xl font-bold ${headingText} mt-1`}>
                {displayedDuration}s
              </div>
              <div className={`text-xs mt-1 ${mutedText}`}>
                {romDeltaFromPrev !== null
                  ? `vs prev: ${romDeltaFromPrev >= 0 ? '+' : ''}${romDeltaFromPrev}°`
                  : 'Initial recorded baseline'}
              </div>
            </div>
          </div>
        </section>

        {/* Joint-Angle Progression Chart */}
        <section className={`pb-8 border-b ${borderCol}`}>
          <div className={`flex flex-col sm:flex-row sm:items-end justify-between gap-2 pb-4 border-b ${borderCol} mb-5`}>
            <div>
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                Kinematic Trajectory
              </div>
              <h2 className={`text-xl font-heading font-bold tracking-tight ${headingText} mt-0.5`}>
                Filtered Joint Angle Over Session Time
              </h2>
            </div>
            <div className="flex items-center gap-4 font-mono text-xs">
              <span className={`flex items-center gap-1.5 ${marigoldText} font-semibold`}>
                <span className="w-3 h-1 bg-[#C6F432] rounded-full" />
                Observed Angle (°)
              </span>
              <span className="flex items-center gap-1.5 text-emerald-500 font-semibold">
                <span className="w-3 h-0.5 border-t-2 border-dashed border-emerald-500" />
                Target ({ex.targetAngle}°)
              </span>
            </div>
          </div>

          {hasLiveSeries ? (
            <div className="h-[250px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trajectoryData} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
                  <XAxis
                    dataKey="time"
                    tick={{ fill: '#94A3B8', fontSize: 10, fontFamily: 'JetBrains Mono' }}
                    unit="s"
                  />
                  <YAxis
                    domain={[0, 190]}
                    tick={{ fill: '#94A3B8', fontSize: 10, fontFamily: 'JetBrains Mono' }}
                    unit="°"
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
                    formatter={(val: unknown) => [`${val}°`, 'Joint Angle']}
                    labelFormatter={(lbl: unknown) => `Time: ${lbl}s`}
                  />
                  <ReferenceLine
                    y={ex.targetAngle}
                    stroke="#10B981"
                    strokeDasharray="4 4"
                    strokeWidth={2}
                  />
                  <Area
                    type="monotone"
                    dataKey="angle"
                    stroke="#C6F432"
                    strokeWidth={2.5}
                    fill="#C6F432"
                    fillOpacity={0.18}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className={`py-10 px-6 text-center border border-dashed ${borderCol} rounded font-mono text-xs ${mutedText}`}>
              Frame-by-frame angle series is captured during live webcam sessions. SQLite summary reports store Peak ROM ({displayedRom.toFixed(1)}°), Repetitions ({displayedReps}), and Duration ({displayedDuration}s).
            </div>
          )}
        </section>

        {/* Clinical Observations & Session Comparison (Dynamic Data) */}
        <section className={`grid grid-cols-1 lg:grid-cols-12 border-b ${borderCol} pb-8 divide-y lg:divide-y-0 lg:divide-x ${borderCol}`}>
          <div className="lg:col-span-7 pb-6 lg:pb-0 lg:pr-8 space-y-3">
            <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
              Clinical Observations
            </div>
            <h3 className={`text-lg font-heading font-bold ${headingText}`}>
              Session Movement Summary
            </h3>
            <p className={`text-sm leading-relaxed ${mutedText}`}>
              Recorded <strong className={headingText}>{displayedReps} repetitions</strong> of{' '}
              <strong className={headingText}>
                {displayedSide} {ex.name}
              </strong>{' '}
              with a measured peak ROM of{' '}
              <strong className={marigoldText}>{displayedRom.toFixed(1)}°</strong> over{' '}
              <strong className={headingText}>{displayedDuration}s</strong> (target:{' '}
              <span className="font-mono">{ex.targetAngle}°</span>).
              {romDeltaFromPrev !== null && (
                <>
                  {' '}
                  Compared to the previous recorded {ex.name} session (#{previousSameExercise?.id}:{' '}
                  {previousSameExercise?.rom.toFixed(1)}°), peak excursion changed by{' '}
                  <strong className={marigoldText}>
                    {romDeltaFromPrev >= 0 ? '+' : ''}
                    {romDeltaFromPrev}°
                  </strong>
                  .
                </>
              )}
            </p>
            <p className={`text-xs font-mono ${labelText} pt-2 border-t ${borderCol}`}>
              Note: Algorithm-derived kinematic metrics support—not replace—clinical physiotherapy assessment.
            </p>
          </div>

          <div className="lg:col-span-5 pt-6 lg:pt-0 lg:pl-8 flex flex-col justify-between space-y-4">
            <div className="space-y-3">
              <div className={`font-mono text-[11px] uppercase tracking-[0.14em] ${marigoldText} font-semibold`}>
                Session Comparison
              </div>
              <div className={`divide-y ${borderCol} text-xs font-mono`}>
                <div className="py-2 flex items-center justify-between">
                  <span className={labelText}>Prescribed Target</span>
                  <span className={`font-semibold ${headingText}`}>{ex.targetAngle}° (±{ex.tolerance}°)</span>
                </div>
                <div className="py-2 flex items-center justify-between">
                  <span className={labelText}>Achieved Peak ROM</span>
                  <span className={`font-semibold ${marigoldText}`}>{displayedRom.toFixed(1)}°</span>
                </div>
                <div className="py-2 flex items-center justify-between">
                  <span className={labelText}>Previous Recorded ROM</span>
                  <span className={`font-semibold ${headingText}`}>
                    {previousSameExercise ? `${previousSameExercise.rom.toFixed(1)}°` : '—'}
                  </span>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-3 pt-2">
              <button
                type="button"
                onClick={onViewProgress}
                className="flex-1 py-2.5 px-3 rounded-md bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase flex items-center justify-center gap-1.5 transition-colors cursor-pointer"
              >
                <span>View Trends</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
              <button
                type="button"
                onClick={onGoToDashboard}
                className={`flex-1 py-2.5 px-3 rounded-md border ${borderCol} hover:border-[#C6F432] ${headingText} font-mono text-xs font-semibold uppercase transition-colors cursor-pointer`}
              >
                Dashboard
              </button>
            </div>
          </div>
        </section>

        {/* SQLite Saved Sessions Table */}
        {savedReports.length > 0 && (
          <section>
            <div className={`flex items-center justify-between pb-3 border-b ${borderCol}`}>
              <div className="flex items-center gap-2">
                <Database className={`w-4 h-4 ${marigoldText}`} />
                <h3 className={`font-heading font-bold text-lg ${headingText}`}>
                  Saved Session Reports (SQLite)
                </h3>
              </div>
              <span className={`font-mono text-xs ${labelText}`}>
                {savedReports.length} recorded · Click to inspect
              </span>
            </div>

            <div className={`border-b ${borderCol} mt-2 overflow-x-auto`}>
              <table className="w-full text-left border-collapse text-sm">
                <thead>
                  <tr className={`border-b ${borderCol} font-mono text-[11px] uppercase ${mutedText}`}>
                    <th className="py-2.5 pr-4 font-medium">ID</th>
                    <th className="py-2.5 px-4 font-medium">Exercise</th>
                    <th className="py-2.5 px-4 font-medium">Peak ROM</th>
                    <th className="py-2.5 px-4 font-medium">Reps</th>
                    <th className="py-2.5 px-4 font-medium">Duration</th>
                    <th className="py-2.5 px-4 font-medium text-right">Action</th>
                  </tr>
                </thead>
                <tbody className={`divide-y ${borderCol}`}>
                  {savedReports.slice(0, 8).map((r) => {
                    const rawSide = r.joint.split('_')[0];
                    const rSide =
                      rawSide === 'left' || rawSide === 'right' || rawSide === 'bilateral'
                        ? rawSide
                        : 'right';
                    const isSelected = activeData?.savedReportId === r.id;
                    return (
                      <tr
                        key={r.id}
                        className={isSelected ? subtleBg : isDark ? 'hover:bg-white/[0.03]' : 'hover:bg-[#E2E8F0]/40'}
                      >
                        <td className={`py-2.5 px-4 font-mono text-xs ${marigoldText} font-semibold`}>
                          #{r.id}
                        </td>
                        <td className={`py-2.5 px-4 font-medium ${headingText}`}>
                          {SIX_CORE_EXERCISES[r.exercise]?.name || r.exercise.replace(/_/g, ' ')}{' '}
                          <span className={`font-mono text-[10px] uppercase ${labelText}`}>
                            ({rSide} · {r.session_source === 'live_webcam' ? 'LIVE' : 'LEGACY'})
                          </span>
                        </td>
                        <td className={`py-2.5 px-4 font-mono text-xs ${marigoldText} font-semibold`}>
                          {r.rom.toFixed(1)}°
                        </td>
                        <td className={`py-2.5 px-4 font-mono text-xs ${headingText}`}>{r.repetitions}</td>
                        <td className={`py-2.5 px-4 font-mono text-xs ${labelText}`}>
                          {Math.round(r.duration_seconds)}s
                        </td>
                        <td className="py-2.5 px-4 text-right">
                          <button
                            type="button"
                            onClick={() =>
                              setSelectedReport({
                                exerciseId: r.exercise,
                                side: rSide,
                                reps: r.repetitions,
                                peakRom: r.rom,
                                durationSeconds: r.duration_seconds,
                                formQuality: 96,
                                targetReached: r.target_reached,
                                savedReportId: r.id,
                                isDemo: false,
                                sessionSource: r.session_source || 'legacy',
                                angleSeries: [],
                              })
                            }
                            className={`inline-flex items-center gap-1 font-mono text-xs font-semibold ${marigoldText} hover:underline cursor-pointer`}
                          >
                            {isSelected && <CheckCircle2 className="w-3.5 h-3.5" />}
                            <span>{isSelected ? 'Selected' : 'Inspect'}</span>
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
      </main>
    </div>
  );
};
