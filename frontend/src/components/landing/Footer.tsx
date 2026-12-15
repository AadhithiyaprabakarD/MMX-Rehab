import React from 'react';
import { Activity, ShieldCheck, Heart } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-slate-950 border-t border-slate-800 text-slate-400 text-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-10 mb-12">
          {/* Brand Column */}
          <div className="md:col-span-2">
            <div className="flex items-center gap-3 mb-4">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-cyan-600 to-teal-400 p-[1px]">
                <div className="w-full h-full bg-slate-950 rounded-[7px] flex items-center justify-center">
                  <Activity className="w-4 h-4 text-cyan-400" />
                </div>
              </div>
              <span className="font-mono font-bold text-lg text-white">MMX XR REHAB</span>
            </div>
            <p className="text-slate-400 text-sm leading-relaxed max-w-md mb-4">
              Mathematical Foundation for Joint Angle & Posture Correction. Transforming ordinary smartphone and laptop webcams into clinical-grade rehabilitation tools with zero specialized hardware.
            </p>
            <div className="flex items-center gap-2 text-[11px] font-mono text-cyan-400/90">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>MMX Kinematics Engine v1.0.0 • Connected to Python Biomechanics Pipeline</span>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="font-semibold text-white uppercase tracking-wider text-xs font-mono mb-4">Rehabilitation</h4>
            <ul className="space-y-2.5">
              <li><a href="#how-it-works" className="hover:text-cyan-400 transition-colors">How It Works</a></li>
              <li><a href="#kinematics" className="hover:text-cyan-400 transition-colors">Kinematics & EMA</a></li>
              <li><a href="#exercises" className="hover:text-cyan-400 transition-colors">Exercise Protocols</a></li>
              <li><a href="#hardware-freedom" className="hover:text-cyan-400 transition-colors">Zero Hardware Tech</a></li>
            </ul>
          </div>

          {/* Clinical & Compliance */}
          <div>
            <h4 className="font-semibold text-white uppercase tracking-wider text-xs font-mono mb-4">Platform</h4>
            <ul className="space-y-2.5">
              <li><a href="#clinical" className="hover:text-cyan-400 transition-colors">Clinician Oversight</a></li>
              <li><a href="#" className="hover:text-cyan-400 transition-colors">Patient Privacy Policy</a></li>
              <li><a href="#" className="hover:text-cyan-400 transition-colors">Biomechanical Accuracy Study</a></li>
              <li><a href="#" className="hover:text-cyan-400 transition-colors">MediaPipe Pose Documentation</a></li>
            </ul>
          </div>
        </div>

        {/* Clinical Disclaimer Box */}
        <div className="rounded-xl bg-slate-900/60 border border-slate-800/80 p-4 text-[11px] text-slate-400 leading-relaxed mb-8">
          <div className="flex items-center gap-2 font-semibold text-slate-300 mb-1">
            <ShieldCheck className="w-4 h-4 text-teal-400" />
            <span>Clinical Notice & Intended Use</span>
          </div>
          <p>
            MMX is a computer-vision powered movement tracking and telemetry aid designed to support guided rehabilitation exercises. It provides rule-based kinematics feedback and does not replace the clinical judgment, diagnosis, or personalized prescription of a licensed physical therapist or orthopedic physician.
          </p>
        </div>

        {/* Copyright */}
        <div className="pt-6 border-t border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4 text-[11px] text-slate-400">
          <div>
            © {new Date().getFullYear()} MMX Rehabilitation Platform. All rights reserved.
          </div>
          <div className="flex items-center gap-1">
            <span>Built for accessible healthcare with</span>
            <Heart className="w-3.5 h-3.5 text-red-400 fill-red-400 mx-0.5" />
            <span>and mathematical precision</span>
          </div>
        </div>
      </div>
    </footer>
  );
};
