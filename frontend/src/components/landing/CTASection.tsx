import React from 'react';
import { ArrowRight, Smartphone, CheckCircle2 } from 'lucide-react';
import { Button } from '../ui/Button';

interface CTASectionProps {
  onStartRehab?: () => void;
}

export const CTASection: React.FC<CTASectionProps> = ({ onStartRehab }) => {
  return (
    <section className="py-24 relative overflow-hidden">
      {/* Glow highlight */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-gradient-to-r from-cyan-500/20 to-teal-500/20 rounded-full blur-[100px] pointer-events-none -z-10" />

      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-gradient-to-b from-slate-900 via-slate-900/90 to-slate-950 border border-cyan-500/30 p-8 sm:p-14 text-center shadow-2xl shadow-cyan-950/40 relative">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/30 text-cyan-400 text-xs font-mono font-semibold uppercase mb-6">
            <Smartphone className="w-3.5 h-3.5" />
            No Setup • Instant Browser Launch
          </div>

          <h2 className="text-3xl sm:text-5xl font-extrabold text-white tracking-tight max-w-3xl mx-auto leading-tight">
            Ready to Begin Your Recovery with Next-Gen XR Precision?
          </h2>

          <p className="mt-5 text-slate-300 text-base sm:text-lg max-w-2xl mx-auto leading-relaxed">
            All you need is your phone or laptop camera. Position your device, follow the visual skeleton overlay, and receive immediate clinical feedback.
          </p>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
            <Button
              variant="glow"
              size="lg"
              icon={<ArrowRight className="w-5 h-5" />}
              iconPosition="right"
              onClick={onStartRehab}
              className="text-base"
            >
              Start Free Rehabilitation Session
            </Button>
          </div>

          <div className="mt-8 flex flex-wrap items-center justify-center gap-6 text-xs text-slate-400 font-mono">
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              Zero Hardware Purchase
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              100% Patient Privacy Safe
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="w-4 h-4 text-emerald-400" />
              Works on iOS, Android & Desktop
            </span>
          </div>
        </div>
      </div>
    </section>
  );
};
