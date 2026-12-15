import React, { useEffect, useState } from 'react';
import {
  Play,
  LayoutDashboard,
  FileText,
  TrendingUp,
  Stethoscope,
  BookOpen,
  Globe,
  User,
  Sun,
  Moon,
  Menu,
  X,
} from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';

export type ScreenId =
  | 'live'
  | 'dashboard'
  | 'summary'
  | 'progress'
  | 'physio'
  | 'library'
  | 'landing';

interface AppHeaderProps {
  currentScreen: ScreenId;
  onNavigate: (screen: ScreenId) => void;
  currentRole: 'guest' | 'patient' | 'physiotherapist';
  onOpenRoleModal: () => void;
  activePatientName?: string;
}

export const AppHeader: React.FC<AppHeaderProps> = ({
  currentScreen,
  onNavigate,
  currentRole,
  onOpenRoleModal,
  activePatientName = 'Guest',
}) => {
  const { theme, toggleTheme } = useTheme();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  // Listen for keyboard numbers 1..7 for instant keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes((e.target as HTMLElement)?.tagName)) {
        return;
      }

      switch (e.key) {
        case '1':
          onNavigate('live');
          break;
        case '2':
          onNavigate('dashboard');
          break;
        case '3':
          onNavigate('summary');
          break;
        case '4':
          onNavigate('progress');
          break;
        case '5':
          onNavigate('physio');
          break;
        case '6':
          onNavigate('library');
          break;
        case '7':
          onNavigate('landing');
          break;
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onNavigate]);

  const navItems: { id: ScreenId; label: string; shortcut: string; icon: React.ReactNode; isLive?: boolean }[] = [
    { id: 'live', label: 'LIVE SESSION', shortcut: '1', icon: <Play className="w-3.5 h-3.5" />, isLive: true },
    { id: 'dashboard', label: 'DASHBOARD', shortcut: '2', icon: <LayoutDashboard className="w-3.5 h-3.5" /> },
    { id: 'summary', label: 'SUMMARY', shortcut: '3', icon: <FileText className="w-3.5 h-3.5" /> },
    { id: 'progress', label: 'PROGRESS', shortcut: '4', icon: <TrendingUp className="w-3.5 h-3.5" /> },
    { id: 'physio', label: 'CLINICIAN', shortcut: '5', icon: <Stethoscope className="w-3.5 h-3.5" /> },
    { id: 'library', label: 'LIBRARY', shortcut: '6', icon: <BookOpen className="w-3.5 h-3.5" /> },
    { id: 'landing', label: 'OVERVIEW', shortcut: '7', icon: <Globe className="w-3.5 h-3.5" /> },
  ];

  const isLiveScreen = currentScreen === 'live';
  const isLightNonLive = !isLiveScreen && theme === 'light';

  return (
    <header className={`h-14 select-none z-50 sticky top-0 px-4 sm:px-6 flex items-center justify-between text-xs font-mono border-b ${
      isLightNonLive
        ? 'bg-[#F8FAFC] border-slate-200 text-[#0E1113]'
        : 'bg-[#0E1113] border-white/10 text-[#F0F2EE]'
    }`}>
      {/* Brand & Active Patient Context */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <img
            src="/mmx-logo.jpg"
            alt="MMX Logo"
            className={`w-7 h-7 rounded-md object-cover border ${
              isLightNonLive ? 'border-slate-300' : 'border-white/20'
            }`}
          />
          <span className={`font-heading font-extrabold text-sm tracking-tight ${isLightNonLive ? 'text-[#0E1113]' : 'text-[#F0F2EE]'}`}>MMX</span>
          <span className={`text-[10px] px-1.5 py-0.5 border font-semibold uppercase tracking-wider hidden md:inline ${
            isLightNonLive
              ? 'border-slate-200 bg-slate-100 text-slate-700'
              : 'border-white/15 bg-[#14181B] text-[#7E858B]'
          }`}>
            KINEMATICS LAB
          </span>
        </div>

        <div className={`h-4 w-[1px] hidden sm:block ${isLightNonLive ? 'bg-slate-200' : 'bg-white/10'}`} />

        {/* Patient Switcher Chip */}
        <button
          onClick={onOpenRoleModal}
          className={`flex items-center gap-2 px-2.5 py-1 border text-[11px] font-mono transition-colors cursor-pointer rounded-[3px] ${
            isLightNonLive
              ? 'bg-white border-slate-200 hover:border-[#4D7C0F] text-[#0E1113]'
              : 'bg-[#14181B] border-white/10 hover:border-[#C6F432]/60 text-[#F0F2EE]'
          }`}
          title="Click to sign in or manage account"
        >
          <User className={`w-3.5 h-3.5 ${isLightNonLive ? 'text-[#4D7C0F]' : 'text-[#C6F432]'}`} />
          <span className={`font-semibold ${isLightNonLive ? 'text-[#0E1113]' : 'text-[#F0F2EE]'}`}>{activePatientName}</span>
          <span className={`text-[10px] uppercase hidden lg:inline font-mono ${
            isLightNonLive ? 'text-slate-600' : 'text-[#7E858B]'
          }`}>
            · {currentRole === 'guest' ? 'GUEST MODE' : currentRole}
          </span>
        </button>
      </div>

      {/* Screen Navigation Tabs (Clean underline workstation hierarchy) */}
      <nav className="hidden sm:flex items-center h-full gap-0.5 sm:gap-1 overflow-x-auto">
        {navItems.map((item) => {
          const isActive = currentScreen === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onNavigate(item.id)}
              className={`relative h-full px-2 font-mono text-[11px] font-semibold flex items-center gap-1 transition-colors whitespace-nowrap cursor-pointer border-b-2 ${
                isActive
                  ? item.isLive
                    ? 'border-[#C6F432] text-[#C6F432] bg-white/[0.04]'
                    : isLightNonLive
                    ? 'border-[#4D7C0F] text-[#0E1113]'
                    : 'border-[#C6F432] text-[#C6F432]'
                  : isLightNonLive
                  ? 'border-transparent text-slate-600 hover:text-[#0E1113]'
                  : 'border-transparent text-[#7E858B] hover:text-[#F0F2EE]'
              }`}
            >
              {item.isLive && (
                <span className={`w-1.5 h-1.5 rounded-full ${isActive ? 'bg-[#C6F432]' : 'bg-[#10B981]'}`} />
              )}
              <span>{item.label}</span>
              <kbd className={`hidden xl:inline text-[9px] px-1 rounded font-mono ${
                isLightNonLive ? 'bg-slate-100 text-slate-500' : 'bg-white/10 text-slate-400'
              }`}>
                {item.shortcut}
              </kbd>
            </button>
          );
        })}
      </nav>

      {/* System Telemetry, Theme Toggle & Role Switcher */}
      <div className="flex items-center gap-2 sm:gap-3 text-[11px] text-slate-400">
        {/* Theme Toggle Button */}
        <button
          onClick={toggleTheme}
          className="flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-900 border border-slate-750 hover:border-slate-600 text-slate-200 hover:text-white transition-all cursor-pointer"
          title={`Switch to ${theme === 'dark' ? 'Light' : 'Dark'} mode`}
          aria-label="Toggle theme"
        >
          {theme === 'dark' ? (
            <>
              <Sun className="w-3.5 h-3.5 text-amber-400" />
              <span className="text-[10px] font-semibold text-amber-300">LIGHT</span>
            </>
          ) : (
            <>
              <Moon className="w-3.5 h-3.5 text-slate-300" />
              <span className="text-[10px] font-semibold text-slate-300">DARK</span>
            </>
          )}
        </button>

        <button
          onClick={onOpenRoleModal}
          className="hover:text-white text-slate-400 uppercase tracking-wider font-semibold cursor-pointer transition-colors hidden sm:inline"
        >
          ROLE
        </button>

        <span className="hidden md:flex items-center gap-1.5 text-emerald-400 font-bold px-2 py-0.5 rounded bg-emerald-950/40 border border-emerald-800/40 text-[10px]">
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
          ONLINE
        </span>

        {/* Mobile Navigation Drawer Toggle (< 640px) */}
        <button
          type="button"
          onClick={() => setMobileMenuOpen((prev) => !prev)}
          className={`sm:hidden p-1.5 rounded-md border transition-colors cursor-pointer ${
            isLightNonLive
              ? 'border-slate-300 text-[#0E1113] hover:bg-slate-100'
              : 'border-white/15 text-[#F0F2EE] hover:bg-white/10'
          }`}
          aria-label={mobileMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
          aria-expanded={mobileMenuOpen}
        >
          {mobileMenuOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
        </button>
      </div>

      {/* Mobile Navigation Drawer (< 640px) */}
      {mobileMenuOpen && (
        <div
          className={`sm:hidden fixed inset-x-0 top-14 z-50 border-b shadow-lg px-4 py-3 space-y-1 ${
            isLightNonLive
              ? 'bg-[#F8FAFC] border-slate-200 text-[#0E1113]'
              : 'bg-[#0E1113] border-white/15 text-[#F0F2EE]'
          }`}
        >
          {navItems.map((item) => {
            const isActive = currentScreen === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  onNavigate(item.id);
                  setMobileMenuOpen(false);
                }}
                className={`w-full flex items-center justify-between px-3 py-2.5 rounded-md font-mono text-xs font-semibold transition-colors cursor-pointer ${
                  isActive
                    ? isLightNonLive
                      ? 'bg-slate-200/80 text-[#0E1113] border-l-2 border-[#4D7C0F]'
                      : 'bg-white/[0.06] text-[#C6F432] border-l-2 border-[#C6F432]'
                    : isLightNonLive
                    ? 'text-slate-600 hover:bg-slate-100'
                    : 'text-[#94A3B8] hover:bg-white/[0.04] hover:text-[#F0F2EE]'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  {item.icon}
                  <span>{item.label}</span>
                </span>
                <span className="text-[10px] opacity-60">{item.shortcut}</span>
              </button>
            );
          })}
          <div className={`pt-2 mt-2 border-t flex items-center justify-between ${
            isLightNonLive ? 'border-slate-200' : 'border-white/10'
          }`}>
            <button
              type="button"
              onClick={() => {
                onOpenRoleModal();
                setMobileMenuOpen(false);
              }}
              className={`px-3 py-2 rounded-md font-mono text-xs font-semibold uppercase tracking-wider cursor-pointer ${
                isLightNonLive ? 'text-slate-700 hover:bg-slate-100' : 'text-[#C6F432] hover:bg-white/[0.04]'
              }`}
            >
              Switch Role ({currentRole})
            </button>
            <span className="flex items-center gap-1.5 text-emerald-400 font-bold text-[10px] px-2">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              ONLINE
            </span>
          </div>
        </div>
      )}
    </header>
  );
};
