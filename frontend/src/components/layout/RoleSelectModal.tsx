import React, { useState } from 'react';
import { X, LogIn, UserPlus, LogOut, ShieldCheck } from 'lucide-react';
import { supabase } from '../../lib/supabase';
import { type AuthUser } from '../../services/mmxApi';

interface RoleSelectModalProps {
  isOpen: boolean;
  currentRole: 'guest' | 'patient' | 'physiotherapist';
  activeUser: AuthUser | null;
  onAuthenticated: (user: AuthUser) => void;
  onLogout: () => void;
  onClose: () => void;
}

async function resolveSupabaseUser(
  userId: string,
  email: string,
  fallbackFullName?: string
): Promise<AuthUser> {
  const { data: profile } = await supabase
    .from('profiles')
    .select('id, email, full_name, role, patient_id, created_at')
    .eq('id', userId)
    .maybeSingle();

  const role =
    profile?.role === 'physiotherapist' ? 'physiotherapist' : 'patient';

  return {
    id: 0,
    username: profile?.email || email,
    full_name: profile?.full_name || fallbackFullName || email,
    role,
    patient_id:
      role === 'patient'
        ? profile?.patient_id || `pt-${userId.replace(/-/g, '').slice(0, 8)}`
        : null,
    is_active: true,
    created_at: profile?.created_at || new Date().toISOString(),
  };
}

export const RoleSelectModal: React.FC<RoleSelectModalProps> = ({
  isOpen,
  currentRole,
  activeUser,
  onAuthenticated,
  onLogout,
  onClose,
}) => {
  const [tab, setTab] = useState<'login' | 'register'>('login');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [otpCode, setOtpCode] = useState('');
  const [awaitingOtp, setAwaitingOtp] = useState(false);
  const [infoMsg, setInfoMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (!isOpen) return null;

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setInfoMsg(null);
    setIsSubmitting(true);
    const email = username.trim().toLowerCase();
    try {
      const { data, error } = await supabase.auth.signInWithPassword({
        email,
        password,
      });
      if (!error && data.user) {
        const mapped = await resolveSupabaseUser(
          data.user.id,
          data.user.email || email,
          data.user.user_metadata?.full_name
        );
        onAuthenticated(mapped);
        onClose();
        return;
      }

      throw new Error(error?.message || 'Invalid email or password');
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Unable to sign in');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setInfoMsg(null);
    setIsSubmitting(true);
    const email = username.trim().toLowerCase();
    try {
      const { data, error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          data: { full_name: fullName.trim() },
          emailRedirectTo:
            typeof window !== 'undefined' ? window.location.origin : undefined,
        },
      });
      if (error) {
        throw new Error(error.message);
      }
      if (data.user && data.session) {
        const mapped = await resolveSupabaseUser(
          data.user.id,
          data.user.email || email,
          fullName.trim()
        );
        onAuthenticated(mapped);
        onClose();
      } else {
        setAwaitingOtp(true);
        setInfoMsg(
          `Verification email sent to ${email}. Enter the 6-digit code from your email below (no need to open any localhost link).`
        );
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Unable to create account');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    setInfoMsg(null);
    setIsSubmitting(true);
    const email = username.trim().toLowerCase();
    try {
      const { data, error } = await supabase.auth.verifyOtp({
        email,
        token: otpCode.trim(),
        type: 'signup',
      });
      if (error) {
        throw new Error(error.message);
      }
      if (data.user) {
        const mapped = await resolveSupabaseUser(
          data.user.id,
          data.user.email || email,
          fullName.trim() || data.user.user_metadata?.full_name
        );
        onAuthenticated(mapped);
        onClose();
      } else {
        setInfoMsg('Email confirmed! You can now sign in.');
        setAwaitingOtp(false);
        setTab('login');
      }
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Invalid or expired verification code');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleResendOtp = async () => {
    setErrorMsg(null);
    setInfoMsg(null);
    setIsSubmitting(true);
    const email = username.trim().toLowerCase();
    try {
      const { error } = await supabase.auth.resend({
        type: 'signup',
        email,
      });
      if (error) throw new Error(error.message);
      setInfoMsg(`New verification code sent to ${email}.`);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Unable to resend code');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm select-none">
      <div className="relative w-full max-w-md bg-[#14181B] text-[#F0F2EE] border border-white/15 rounded-lg p-6 shadow-2xl font-body">
        <button
          type="button"
          onClick={onClose}
          aria-label="Close authentication modal"
          className="absolute top-4 right-4 p-1.5 rounded-md text-slate-400 hover:text-white hover:bg-white/10 cursor-pointer transition-colors"
        >
          <X className="w-4 h-4" />
        </button>

        <div className="mb-4 flex items-center gap-3">
          <img
            src="/mmx-logo.jpg"
            alt="MMX Logo"
            className="w-10 h-10 rounded-lg object-cover border border-white/15 shrink-0"
          />
          <div>
            <div className="inline-flex items-center gap-1.5 text-[10px] font-mono text-[#C6F432] uppercase tracking-[0.14em] font-semibold">
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>Supabase Auth &amp; Protected Access</span>
            </div>
            <h2 className="text-xl font-heading font-bold tracking-tight mt-0.5">
              {tab === 'login' ? 'Sign In to MMX Lab' : 'Create Clinical Account'}
            </h2>
          </div>
        </div>

        {/* Active Signed-In Banner */}
        {activeUser && (
          <div className="mb-4 p-3 rounded-md bg-[#0E1113] border border-[#C6F432]/40 flex items-center justify-between gap-3 font-mono text-xs">
            <div className="min-w-0">
              <div className="text-[#C6F432] font-semibold truncate">{activeUser.full_name}</div>
              <div className="text-[11px] text-slate-400 truncate">
                {activeUser.username} · {activeUser.role.toUpperCase()}
                {activeUser.patient_id ? ` · ${activeUser.patient_id}` : ''}
              </div>
            </div>
            <button
              type="button"
              onClick={async () => {
                await supabase.auth.signOut().catch(() => {});
                onLogout();
                onClose();
              }}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded border border-white/15 hover:border-rose-400 text-slate-300 hover:text-rose-300 text-[11px] uppercase cursor-pointer shrink-0"
            >
              <LogOut className="w-3 h-3" />
              <span>Sign Out</span>
            </button>
          </div>
        )}

        {/* Mode Tabs */}
        <div className="flex border-b border-white/10 mb-4 font-mono text-xs">
          <button
            type="button"
            onClick={() => {
              setTab('login');
              setErrorMsg(null);
              setInfoMsg(null);
            }}
            className={`flex-1 pb-2.5 font-semibold uppercase tracking-wider border-b-2 transition-colors cursor-pointer ${
              tab === 'login'
                ? 'border-[#C6F432] text-[#C6F432]'
                : 'border-transparent text-slate-400 hover:text-white'
            }`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => {
              setTab('register');
              setErrorMsg(null);
              setInfoMsg(null);
              setAwaitingOtp(false);
              setOtpCode('');
            }}
            className={`flex-1 pb-2.5 font-semibold uppercase tracking-wider border-b-2 transition-colors cursor-pointer ${
              tab === 'register'
                ? 'border-[#C6F432] text-[#C6F432]'
                : 'border-transparent text-slate-400 hover:text-white'
            }`}
          >
            Create Account
          </button>
        </div>

        {errorMsg && (
          <div className="mb-3 px-3 py-2 rounded border border-rose-500/40 bg-rose-950/40 text-rose-300 font-mono text-xs">
            {errorMsg}
          </div>
        )}

        {infoMsg && (
          <div className="mb-3 px-3 py-2 rounded border border-emerald-500/40 bg-emerald-950/30 text-emerald-300 font-mono text-xs">
            {infoMsg}
          </div>
        )}

        {tab === 'login' ? (
          <form onSubmit={handleLogin} className="space-y-3">
            <div>
              <label className="block font-mono text-[11px] uppercase text-slate-400 mb-1">
                Email Address
              </label>
              <input
                type="email"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="you@gmail.com"
                className="w-full px-3 py-2 rounded bg-[#0E1113] border border-white/15 focus:border-[#C6F432] outline-none font-mono text-xs text-white"
              />
            </div>
            <div>
              <label className="block font-mono text-[11px] uppercase text-slate-400 mb-1">
                Password
              </label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full px-3 py-2 rounded bg-[#0E1113] border border-white/15 focus:border-[#C6F432] outline-none font-mono text-xs text-white"
              />
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase tracking-wider transition-colors cursor-pointer disabled:opacity-50"
            >
              <LogIn className="w-3.5 h-3.5" />
              <span>{isSubmitting ? 'Signing In...' : 'Sign In'}</span>
            </button>

            <div className="pt-3 border-t border-white/10 flex items-center justify-between gap-2">
              <span className="font-mono text-[11px] text-slate-400">
                Want to explore first?
              </span>
              <button
                type="button"
                onClick={onClose}
                className="px-3 py-1.5 rounded border border-white/15 hover:border-[#C6F432] text-slate-200 hover:text-[#C6F432] font-mono text-[11px] uppercase tracking-wider cursor-pointer transition-colors"
              >
                Continue as Guest
              </button>
            </div>
          </form>
        ) : awaitingOtp ? (
          <form onSubmit={handleVerifyOtp} className="space-y-3">
            <div>
              <label className="block font-mono text-[11px] uppercase text-slate-400 mb-1">
                6-Digit Email Verification Code
              </label>
              <input
                type="text"
                required
                minLength={6}
                maxLength={8}
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
                placeholder="123456"
                className="w-full px-3 py-2 rounded bg-[#0E1113] border border-white/15 focus:border-[#C6F432] outline-none font-mono text-sm tracking-[0.25em] text-white"
              />
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase tracking-wider transition-colors cursor-pointer disabled:opacity-50"
            >
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>{isSubmitting ? 'Verifying...' : 'Confirm Email & Sign In'}</span>
            </button>
            <div className="flex items-center justify-between pt-1 font-mono text-[11px]">
              <button
                type="button"
                disabled={isSubmitting}
                onClick={handleResendOtp}
                className="text-[#C6F432] hover:underline cursor-pointer disabled:opacity-50"
              >
                Resend Code
              </button>
              <button
                type="button"
                onClick={() => {
                  setAwaitingOtp(false);
                  setTab('login');
                  setErrorMsg(null);
                }}
                className="text-slate-400 hover:text-white cursor-pointer"
              >
                Already confirmed? Sign In →
              </button>
            </div>
          </form>
        ) : (
          <form onSubmit={handleRegister} className="space-y-3">
            <div>
              <label className="block font-mono text-[11px] uppercase text-slate-400 mb-1">
                Full Name
              </label>
              <input
                type="text"
                required
                minLength={2}
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Anandhi"
                className="w-full px-3 py-2 rounded bg-[#0E1113] border border-white/15 focus:border-[#C6F432] outline-none font-mono text-xs text-white"
              />
            </div>
            <div>
              <label className="block font-mono text-[11px] uppercase text-slate-400 mb-1">
                Email Address (Verified via Supabase)
              </label>
              <input
                type="email"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="name@gmail.com"
                className="w-full px-3 py-2 rounded bg-[#0E1113] border border-white/15 focus:border-[#C6F432] outline-none font-mono text-xs text-white"
              />
            </div>
            <div>
              <label className="block font-mono text-[11px] uppercase text-slate-400 mb-1">
                Password (min 6 chars)
              </label>
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full px-3 py-2 rounded bg-[#0E1113] border border-white/15 focus:border-[#C6F432] outline-none font-mono text-xs text-white"
              />
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded bg-[#C6F432] hover:bg-[#A6D220] text-[#0E1113] font-mono text-xs font-bold uppercase tracking-wider transition-colors cursor-pointer disabled:opacity-50"
            >
              <UserPlus className="w-3.5 h-3.5" />
              <span>{isSubmitting ? 'Creating Account...' : 'Create Account & Verify Email'}</span>
            </button>
          </form>
        )}
      </div>
    </div>
  );
};
