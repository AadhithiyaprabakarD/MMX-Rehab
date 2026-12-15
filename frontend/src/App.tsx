import React, { useEffect, useState } from 'react';
import { ThemeProvider, useTheme } from './context/ThemeContext';
import { AppHeader, type ScreenId } from './components/layout/AppHeader';
import { RoleSelectModal } from './components/layout/RoleSelectModal';
import { IntroSplash } from './components/layout/IntroSplash';
import { LiveSessionPage, type CompletedSessionReport } from './pages/LiveSessionPage';
import { PatientDashboardPage } from './pages/PatientDashboardPage';
import { SessionSummaryPage } from './pages/SessionSummaryPage';
import { ProgressPage } from './pages/ProgressPage';
import { PhysioDashboardPage } from './pages/PhysioDashboardPage';
import { ExerciseLibraryPage } from './pages/ExerciseLibraryPage';
import { LandingPage } from './pages/LandingPage';
import { supabase } from './lib/supabase';
import { mmxApi, type AuthUser } from './services/mmxApi';

function AppContent() {
  const { theme } = useTheme();
  const [currentScreen, setCurrentScreen] = useState<ScreenId>('live');
  const [currentRole, setCurrentRole] = useState<'guest' | 'patient' | 'physiotherapist'>('guest');
  const [activeUser, setActiveUser] = useState<AuthUser | null>(null);
  const [isRoleModalOpen, setIsRoleModalOpen] = useState(false);
  const [showIntro, setShowIntro] = useState(true);
  const [appRevealed, setAppRevealed] = useState(false);
  const [activeExerciseId, setActiveExerciseId] = useState<string>('knee_flexion');
  const [lastCompletedSession, setLastCompletedSession] = useState<CompletedSessionReport | null>(null);

  useEffect(() => {
    let active = true;

    const loadSupabaseSession = async () => {
      try {
        const { data } = await supabase.auth.getSession();
        const sbUser = data.session?.user;
        if (sbUser && active) {
          const { data: profile } = await supabase
            .from('profiles')
            .select('email, full_name, role, patient_id, created_at')
            .eq('id', sbUser.id)
            .maybeSingle();
          const role = profile?.role === 'physiotherapist' ? 'physiotherapist' : 'patient';
          setActiveUser({
            id: 0,
            username: profile?.email || sbUser.email || '',
            full_name: profile?.full_name || sbUser.user_metadata?.full_name || sbUser.email || 'User',
            role,
            patient_id:
              role === 'patient'
                ? profile?.patient_id || `pt-${sbUser.id.replace(/-/g, '').slice(0, 8)}`
                : null,
            is_active: true,
            created_at: profile?.created_at || new Date().toISOString(),
          });
          setCurrentRole(role);
          return;
        }
      } catch {
        // fallback to local token
      }

      if (mmxApi.getStoredToken() && active) {
        mmxApi
          .getMe()
          .then((res) => {
            if (!active) return;
            setActiveUser(res.user);
            setCurrentRole(res.user.role);
          })
          .catch(() => {
            mmxApi.logout();
          });
      }
    };

    loadSupabaseSession();

    const { data: authSub } = supabase.auth.onAuthStateChange((_event, session) => {
      if (!session?.user) {
        if (!mmxApi.getStoredToken()) {
          setActiveUser(null);
          setCurrentRole('guest');
        }
      } else {
        loadSupabaseSession();
      }
    });

    return () => {
      active = false;
      authSub.subscription.unsubscribe();
    };
  }, []);

  const handleLaunchExercise = (exerciseId: string) => {
    setActiveExerciseId(exerciseId);
    setCurrentScreen('live');
  };

  return (
    <div className={`min-h-screen flex flex-col transition-colors duration-200 ${
      currentScreen === 'live'
        ? 'bg-[#0E1113] text-[#F0F2EE]'
        : theme === 'light'
        ? 'bg-[#F8FAFC] text-[#0E1113]'
        : 'bg-[#0E1113] text-[#F0F2EE]'
    }`}>
      {showIntro && (
        <IntroSplash
          onStartReveal={() => setAppRevealed(true)}
          onComplete={() => {
            setAppRevealed(true);
            setShowIntro(false);
          }}
        />
      )}

      <div
        className={`min-h-screen flex flex-col transition-all duration-500 ease-out ${
          appRevealed ? 'opacity-100 scale-100' : 'opacity-0 scale-[0.95]'
        }`}
      >
      {appRevealed && (
        <>
      {/* Top Universal Production Header */}
      <AppHeader
        currentScreen={currentScreen}
        onNavigate={(screen) => setCurrentScreen(screen)}
        currentRole={currentRole}
        onOpenRoleModal={() => setIsRoleModalOpen(true)}
        activePatientName={activeUser?.full_name ?? 'Guest'}
      />

      {/* Screen Router (Guest Mode allowed across patient/exercise views; Clinician protected) */}
      <main className="flex-1">
        {currentScreen === 'physio' && activeUser?.role !== 'physiotherapist' ? (
          <div className="min-h-[calc(100vh-3.5rem)] flex items-center justify-center p-6">
            <div className="max-w-md w-full border border-rose-500/30 bg-[#14181B] text-[#F0F2EE] rounded-lg p-8 text-center space-y-4">
              <div className="font-mono text-[11px] uppercase tracking-[0.14em] text-rose-400 font-semibold">
                403 · Clinician Authorization Required
              </div>
              <h2 className="text-xl font-heading font-bold">Physiotherapist Access Only</h2>
              <p className="text-sm text-slate-400">
                {activeUser
                  ? `Your current account (${activeUser.username}) is scoped to patient records. Sign in with a physiotherapist account to open the Clinician Station.`
                  : 'You are currently in Guest Mode. Sign in with a physiotherapist account to open the Clinician Station.'}
              </p>
              <button
                type="button"
                onClick={() => setIsRoleModalOpen(true)}
                className="w-full py-2.5 px-4 rounded border border-[#C6F432] text-[#C6F432] hover:bg-[#C6F432]/10 font-mono text-xs font-bold uppercase tracking-wider cursor-pointer"
              >
                Sign In / Switch Account
              </button>
            </div>
          </div>
        ) : (
          <>
            {currentScreen === 'live' && (
          <LiveSessionPage
            initialExerciseId={activeExerciseId}
            patientId={activeUser?.patient_id ?? 'guest'}
            onEndSession={(report) => {
              if (report) {
                setLastCompletedSession(report);
                setActiveExerciseId(report.exerciseId);
              }
              setCurrentScreen('summary');
            }}
            onOpenDashboard={() => setCurrentScreen('dashboard')}
          />
        )}

        {currentScreen === 'dashboard' && (
          <PatientDashboardPage
            patientId={activeUser?.patient_id ?? 'guest'}
            patientName={activeUser?.full_name ?? 'Guest'}
            isGuest={!activeUser}
            onOpenAuthModal={() => setIsRoleModalOpen(true)}
            onStartExercise={handleLaunchExercise}
            onViewSummary={(savedReport) => {
              if (savedReport) {
                const rawSide = savedReport.joint.split('_')[0];
                const side = rawSide === 'left' || rawSide === 'right' || rawSide === 'bilateral' ? rawSide : 'right';
                setLastCompletedSession({
                  exerciseId: savedReport.exercise,
                  side,
                  reps: savedReport.repetitions,
                  peakRom: savedReport.rom,
                  durationSeconds: savedReport.duration_seconds,
                  formQuality: 96,
                  targetReached: savedReport.target_reached,
                  savedReportId: savedReport.id,
                  angleSeries: [],
                });
                setActiveExerciseId(savedReport.exercise);
              }
              setCurrentScreen('summary');
            }}
            onViewProgress={() => setCurrentScreen('progress')}
          />
        )}

        {currentScreen === 'summary' && (
          <SessionSummaryPage
            exerciseId={lastCompletedSession?.exerciseId ?? activeExerciseId}
            sessionData={lastCompletedSession}
            patientName={activeUser?.full_name ?? 'Guest'}
            isGuest={!activeUser}
            onRestartSession={() => setCurrentScreen('live')}
            onGoToDashboard={() => setCurrentScreen('dashboard')}
            onViewProgress={() => setCurrentScreen('progress')}
          />
        )}

        {currentScreen === 'progress' && (
          <ProgressPage
            patientName={activeUser?.full_name ?? 'Guest'}
            isGuest={!activeUser}
            onStartSession={handleLaunchExercise}
            onGoToDashboard={() => setCurrentScreen('dashboard')}
          />
        )}

        {currentScreen === 'physio' && (
          <PhysioDashboardPage
            onLaunchLiveSession={handleLaunchExercise}
            onViewProgress={() => setCurrentScreen('progress')}
          />
        )}

        {currentScreen === 'library' && (
          <ExerciseLibraryPage onSelectExercise={handleLaunchExercise} />
        )}

        {currentScreen === 'landing' && (
          <LandingPage
            onStartSession={handleLaunchExercise}
            onOpenLibrary={() => setCurrentScreen('library')}
            onOpenClinician={() => setCurrentScreen('physio')}
          />
        )}
          </>
        )}
      </main>

      {/* Role Selection & Authentication Modal */}
      <RoleSelectModal
        isOpen={isRoleModalOpen}
        currentRole={currentRole}
        activeUser={activeUser}
        onAuthenticated={(user) => {
          setActiveUser(user);
          setCurrentRole(user.role);
          if (user.role === 'physiotherapist') {
            setCurrentScreen('physio');
          } else {
            setCurrentScreen('dashboard');
          }
        }}
        onLogout={() => {
          mmxApi.logout();
          setActiveUser(null);
          setCurrentRole('guest');
        }}
        onClose={() => setIsRoleModalOpen(false)}
      />
        </>
      )}
      </div>
    </div>
  );
}

export function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}

export default App;
