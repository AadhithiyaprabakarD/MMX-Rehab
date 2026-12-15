import React, { useState } from 'react';
import { Activity, Menu, X, ArrowRight, Smartphone } from 'lucide-react';
import { Button } from '../ui/Button';

interface NavbarProps {
  onStartRehab?: () => void;
  onOpenTherapist?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({ onStartRehab, onOpenTherapist }) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <header className="fixed top-0 inset-x-0 z-50 bg-[#070b14]/85 backdrop-blur-md border-b border-slate-800/80">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between">
        {/* Brand Logo */}
        <a href="#" className="flex items-center gap-3 group">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-600 via-cyan-500 to-teal-400 p-[1.5px] shadow-lg shadow-cyan-500/25 group-hover:shadow-cyan-400/40 transition-shadow">
            <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <Activity className="w-5 h-5 text-cyan-400 group-hover:scale-110 transition-transform" />
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="font-extrabold text-xl tracking-tight text-white font-mono">MMX</span>
              <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 uppercase font-semibold">
                XR REHAB
              </span>
            </div>
            <p className="text-[10px] text-slate-400 tracking-wider uppercase font-medium">Kinematics & Posture</p>
          </div>
        </a>

        {/* Desktop Nav Links */}
        <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-300">
          <a href="#how-it-works" className="hover:text-cyan-400 transition-colors">How It Works</a>
          <a href="#kinematics" className="hover:text-cyan-400 transition-colors">Kinematics</a>
          <a href="#hardware-freedom" className="hover:text-cyan-400 transition-colors flex items-center gap-1.5">
            <Smartphone className="w-4 h-4 text-cyan-400" />
            Zero Hardware
          </a>
          <a href="#exercises" className="hover:text-cyan-400 transition-colors">Exercises</a>
          <a href="#clinical" className="hover:text-cyan-400 transition-colors">Clinical Benefits</a>
        </nav>

        {/* Action CTAs */}
        <div className="hidden sm:flex items-center gap-3">
          <Button
            variant="ghost"
            size="sm"
            onClick={onOpenTherapist}
            className="text-slate-300 hover:text-white"
          >
            Therapist Portal
          </Button>
          <Button
            variant="primary"
            size="sm"
            icon={<ArrowRight className="w-4 h-4" />}
            iconPosition="right"
            onClick={onStartRehab}
          >
            Start Rehabilitation
          </Button>
        </div>

        {/* Mobile Hamburger Toggle */}
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          className="md:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 focus:outline-none"
        >
          {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
        </button>
      </div>

      {/* Mobile Menu Dropdown */}
      {mobileMenuOpen && (
        <div className="md:hidden bg-slate-950/95 border-b border-slate-800 px-4 pt-3 pb-6 flex flex-col gap-4 text-sm font-medium">
          <a
            href="#how-it-works"
            onClick={() => setMobileMenuOpen(false)}
            className="text-slate-300 hover:text-cyan-400 py-1"
          >
            How It Works
          </a>
          <a
            href="#kinematics"
            onClick={() => setMobileMenuOpen(false)}
            className="text-slate-300 hover:text-cyan-400 py-1"
          >
            Kinematics Engine
          </a>
          <a
            href="#hardware-freedom"
            onClick={() => setMobileMenuOpen(false)}
            className="text-slate-300 hover:text-cyan-400 py-1"
          >
            Zero Hardware Innovation
          </a>
          <a
            href="#exercises"
            onClick={() => setMobileMenuOpen(false)}
            className="text-slate-300 hover:text-cyan-400 py-1"
          >
            Exercise Library
          </a>
          <a
            href="#clinical"
            onClick={() => setMobileMenuOpen(false)}
            className="text-slate-300 hover:text-cyan-400 py-1"
          >
            Clinical Benefits
          </a>
          <div className="pt-3 border-t border-slate-800 flex flex-col gap-2">
            <Button
              variant="outline"
              size="md"
              onClick={() => {
                setMobileMenuOpen(false);
                onOpenTherapist?.();
              }}
            >
              Therapist Portal
            </Button>
            <Button
              variant="primary"
              size="md"
              icon={<ArrowRight className="w-4 h-4" />}
              iconPosition="right"
              onClick={() => {
                setMobileMenuOpen(false);
                onStartRehab?.();
              }}
            >
              Start Rehabilitation
            </Button>
          </div>
        </div>
      )}
    </header>
  );
};
