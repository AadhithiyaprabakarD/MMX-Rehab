import React from 'react';
import { Camera, Cpu, Activity, Volume2 } from 'lucide-react';
import { Badge } from '../ui/Badge';

export const HowItWorks: React.FC = () => {
  const steps = [
    {
      num: '01',
      icon: <Camera className="w-6 h-6 text-cyan-400" />,
      title: 'Point Your Camera',
      subtitle: 'Desktop Webcam or Smartphone',
      description:
        'Position your device 6–8 feet away. Our automated framing guide checks your lighting, ensures full-body landmark visibility, and validates camera orientation.',
      detail: 'Supports front and rear lenses with auto-mirroring.',
    },
    {
      num: '02',
      icon: <Cpu className="w-6 h-6 text-teal-400" />,
      title: '3D Landmark Extraction',
      subtitle: 'Real-time Computer Vision',
      description:
        'The MediaPipe pose pipeline extracts 33 spatial keypoints at 30+ frames per second, capturing shoulders, hips, elbows, knees, and ankles with spatial depth coordinates.',
      detail: 'Runs client-side or streams lightweight frames to MMX backend.',
    },
    {
      num: '03',
      icon: <Activity className="w-6 h-6 text-cyan-400" />,
      title: 'MMX Kinematics Engine',
      subtitle: 'Biomechanical Mathematics',
      description:
        'Our mathematical engine calculates joint angle vectors using anatomical reference definitions. Exponential Moving Average (EMA) filters eliminate optical tremor and landmark jitter.',
      detail: 'Neutral baseline calibration prevents morphological error.',
    },
    {
      num: '04',
      icon: <Volume2 className="w-6 h-6 text-emerald-400" />,
      title: 'Real-Time XR Guidance',
      subtitle: 'Rep Counting & Correction',
      description:
        'Watch your live video feed augmented with glowing joint arcs and corrective guidance. Hear audio feedback on range-of-motion completion while repetitions count automatically.',
      detail: 'Hysteresis state machine prevents false repetition counts.',
    },
  ];

  return (
    <section id="how-it-works" className="py-24 relative overflow-hidden">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center max-w-3xl mx-auto mb-16">
          <Badge variant="cyan" dot className="mb-3">
            Workflow Architecture
          </Badge>
          <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
            How MMX Delivers Clinical Telerehabilitation
          </h2>
          <p className="mt-4 text-slate-300 text-base sm:text-lg">
            From raw webcam pixels to clinical biomechanical telemetry in less than 35 milliseconds.
          </p>
        </div>

        {/* Steps Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {steps.map((step, idx) => (
            <div
              key={idx}
              className="relative rounded-2xl bg-slate-900/70 border border-slate-800 p-6 flex flex-col justify-between hover:border-cyan-500/40 transition-all duration-300 group hover:-translate-y-1 shadow-lg shadow-black/40"
            >
              {/* Step number watermark */}
              <div className="absolute top-4 right-4 text-4xl font-extrabold font-mono text-slate-800/80 group-hover:text-cyan-500/20 transition-colors pointer-events-none select-none">
                {step.num}
              </div>

              <div>
                {/* Step Icon */}
                <div className="w-12 h-12 rounded-xl bg-slate-800/90 border border-slate-700/80 flex items-center justify-center mb-6 group-hover:border-cyan-500/40 group-hover:shadow-md group-hover:shadow-cyan-500/20 transition-all">
                  {step.icon}
                </div>

                <div className="text-xs uppercase font-mono tracking-wider text-cyan-400 font-semibold mb-1">
                  {step.subtitle}
                </div>
                <h3 className="text-lg font-bold text-white mb-3">{step.title}</h3>
                <p className="text-sm text-slate-300 leading-relaxed">{step.description}</p>
              </div>

              <div className="mt-6 pt-4 border-t border-slate-800 text-xs text-slate-400 font-mono">
                {step.detail}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};
