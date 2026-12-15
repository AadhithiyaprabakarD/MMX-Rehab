import React from 'react';
import { ArrowRight, ShieldCheck, Cpu, CheckCircle2 } from 'lucide-react';
import { Button } from '../ui/Button';
import { Badge } from '../ui/Badge';
import { LiveSkeletonSimulator } from './LiveSkeletonSimulator';

interface HeroProps {
  onStartRehab?: () => void;
  onExploreExercises?: () => void;
}

export const Hero: React.FC<HeroProps> = ({ onStartRehab, onExploreExercises }) => {
  return (
    <section className="relative pt-32 pb-20 md:pt-36 md:pb-28 overflow-hidden">
      {/* Background radial glow & geometric grid */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[700px] h-[500px] bg-cyan-500/10 rounded-full blur-[120px] pointer-events-none -z-10" />
      <div className="absolute top-1/3 right-10 w-[400px] h-[400px] bg-teal-500/10 rounded-full blur-[100px] pointer-events-none -z-10" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-8 items-center">
          {/* Left Column: Value Proposition & Copy */}
          <div className="lg:col-span-6 flex flex-col gap-6 text-left">
            {/* Top pill badge */}
            <div className="flex flex-wrap items-center gap-2">
              <Badge variant="cyan" dot>
                Accessible XR Healthcare
              </Badge>
              <Badge variant="slate">
                Zero VR Headsets Needed
              </Badge>
            </div>

            {/* Main Headline */}
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-white leading-[1.12]">
              AI-Powered <span className="bg-gradient-to-r from-cyan-400 via-teal-300 to-cyan-200 bg-clip-text text-transparent">XR Rehabilitation</span> Using Any Camera.
            </h1>

            {/* Subheading */}
            <p className="text-base sm:text-lg text-slate-300 leading-relaxed font-normal max-w-2xl">
              <strong className="text-white font-semibold">MMX</strong> transforms standard smartphone cameras and laptop webcams into clinical-grade rehabilitation tools. Layering real-time 3D skeletal telemetry, joint kinematics, and posture guidance directly over your live video.
            </p>

            {/* Feature Checklist */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm text-slate-300 pt-1">
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
                <span>Ordinary smartphone & laptop webcams</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
                <span>Biomechanical joint angle calculations</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
                <span>EMA filtered jitter-free tracking</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-cyan-400 shrink-0" />
                <span>Audio-visual posture correction</span>
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex flex-wrap items-center gap-4 pt-4">
              <Button
                variant="glow"
                size="lg"
                icon={<ArrowRight className="w-5 h-5" />}
                iconPosition="right"
                onClick={onStartRehab}
              >
                Launch Exercise Session
              </Button>
              <Button
                variant="secondary"
                size="lg"
                onClick={onExploreExercises}
              >
                View 12 Exercises
              </Button>
            </div>

            {/* Quick credibility note */}
            <div className="flex items-center gap-6 pt-2 text-xs text-slate-400 font-mono">
              <div className="flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-teal-400" />
                <span>Evidence-based ROM targets</span>
              </div>
              <div className="flex items-center gap-1.5">
                <Cpu className="w-4 h-4 text-cyan-400" />
                <span>Real-time Kinematics Engine</span>
              </div>
            </div>
          </div>

          {/* Right Column: Live Interactive XR Skeleton Simulator */}
          <div className="lg:col-span-6">
            <div className="relative">
              {/* Outer decorative glowing ring */}
              <div className="absolute -inset-1.5 bg-gradient-to-r from-cyan-500/30 via-teal-500/20 to-sky-500/30 rounded-3xl blur-md opacity-60" />
              <LiveSkeletonSimulator />
            </div>
          </div>
        </div>

        {/* Bottom Hardware vs MMX Stats Ribbon */}
        <div className="mt-16 sm:mt-24 pt-8 border-t border-slate-800/80 grid grid-cols-2 md:grid-cols-4 gap-6 text-center">
          <div className="flex flex-col items-center">
            <span className="text-3xl sm:text-4xl font-extrabold font-mono text-cyan-400">$0</span>
            <span className="text-xs uppercase tracking-wider text-slate-400 mt-1">Extra Hardware Cost</span>
          </div>
          <div className="flex flex-col items-center">
            <span className="text-3xl sm:text-4xl font-extrabold font-mono text-white">12</span>
            <span className="text-xs uppercase tracking-wider text-slate-400 mt-1">Validated Exercises</span>
          </div>
          <div className="flex flex-col items-center">
            <span className="text-3xl sm:text-4xl font-extrabold font-mono text-emerald-400">&lt;35ms</span>
            <span className="text-xs uppercase tracking-wider text-slate-400 mt-1">Feedback Latency</span>
          </div>
          <div className="flex flex-col items-center">
            <span className="text-3xl sm:text-4xl font-extrabold font-mono text-teal-300">100%</span>
            <span className="text-xs uppercase tracking-wider text-slate-400 mt-1">Browser & Mobile Ready</span>
          </div>
        </div>
      </div>
    </section>
  );
};
