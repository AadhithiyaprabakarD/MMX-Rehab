import React, { useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';

interface ExerciseShowcaseProps {
  onSelectExercise?: (exerciseId: string) => void;
}

export const ExerciseShowcase: React.FC<ExerciseShowcaseProps> = ({ onSelectExercise }) => {
  const [activeTab, setActiveTab] = useState<'all' | 'lower' | 'upper' | 'multi'>('all');

  const exercises = [
    {
      id: 'left_knee_flexion',
      name: 'Knee Flexion',
      side: 'Bilateral (L / R)',
      category: 'lower',
      joint: 'Knee',
      landmarks: 'Hip → Knee → Ankle',
      range: '15° → 110°',
      indication: 'ACL rehabilitation, meniscus repair, total knee replacement mobility.',
      badge: 'Single Joint',
    },
    {
      id: 'left_squat',
      name: 'Squat',
      side: 'Bilateral Multi-Joint',
      category: 'multi',
      joint: 'Knees + Hips',
      landmarks: 'Shoulders → Hips → Knees → Ankles',
      range: '15° → 90°',
      indication: 'Lower extremity strengthening, functional mobility, balance recovery.',
      badge: 'Multi-Joint',
    },
    {
      id: 'left_elbow_flexion',
      name: 'Elbow Flexion',
      side: 'Bilateral (L / R)',
      category: 'upper',
      joint: 'Elbow',
      landmarks: 'Shoulder → Elbow → Wrist',
      range: '20° → 120°',
      indication: 'Post-fracture stiffness, bicep tendon recovery, neuro-rehab stroke motor regain.',
      badge: 'Single Joint',
    },
    {
      id: 'left_shoulder_raise',
      name: 'Shoulder Raise',
      side: 'Bilateral (L / R)',
      category: 'upper',
      joint: 'Shoulder',
      landmarks: 'Hip → Shoulder → Elbow',
      range: '20° → 90°',
      indication: 'Rotator cuff injury, frozen shoulder (adhesive capsulitis), impingement rehab.',
      badge: 'Single Joint',
    },
    {
      id: 'left_hip_flexion',
      name: 'Hip Flexion',
      side: 'Bilateral (L / R)',
      category: 'lower',
      joint: 'Hip',
      landmarks: 'Shoulder → Hip → Knee',
      range: '0° → 90°',
      indication: 'Total hip arthroplasty, labral tear management, iliopsoas activation.',
      badge: 'Single Joint',
    },
    {
      id: 'left_ankle_movement',
      name: 'Ankle Dorsiflexion',
      side: 'Bilateral (L / R)',
      category: 'lower',
      joint: 'Ankle',
      landmarks: 'Knee → Ankle → Foot Index',
      range: '170° → 120°',
      indication: 'Achilles tendon recovery, ankle sprain rehabilitation, gait stability.',
      badge: 'Calibrated',
    },
  ];

  const filtered = activeTab === 'all' ? exercises : exercises.filter((e) => e.category === activeTab);

  return (
    <section id="exercises" className="py-24 relative overflow-hidden">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-12 gap-6">
          <div>
            <Badge variant="cyan" dot className="mb-3">
              Exercise Catalogue
            </Badge>
            <h2 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight">
              12 Clinically Calibrated Movement Protocols
            </h2>
            <p className="mt-3 text-slate-300 text-base max-w-2xl">
              Configured with exact anatomical landmarks, motion directions, and tolerance angles verified against orthopedic clinical standards.
            </p>
          </div>

          {/* Filter Pills */}
          <div className="flex items-center gap-2 bg-slate-900 p-1.5 rounded-xl border border-slate-800 shrink-0 self-start md:self-auto">
            <button
              onClick={() => setActiveTab('all')}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                activeTab === 'all' ? 'bg-cyan-500 text-slate-950 font-semibold' : 'text-slate-400 hover:text-white'
              }`}
            >
              All Exercises
            </button>
            <button
              onClick={() => setActiveTab('lower')}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                activeTab === 'lower' ? 'bg-cyan-500 text-slate-950 font-semibold' : 'text-slate-400 hover:text-white'
              }`}
            >
              Lower Body
            </button>
            <button
              onClick={() => setActiveTab('upper')}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                activeTab === 'upper' ? 'bg-cyan-500 text-slate-950 font-semibold' : 'text-slate-400 hover:text-white'
              }`}
            >
              Upper Body
            </button>
            <button
              onClick={() => setActiveTab('multi')}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                activeTab === 'multi' ? 'bg-cyan-500 text-slate-950 font-semibold' : 'text-slate-400 hover:text-white'
              }`}
            >
              Multi-Joint
            </button>
          </div>
        </div>

        {/* Exercises Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((ex) => (
            <div
              key={ex.id}
              className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-6 flex flex-col justify-between hover:border-cyan-500/40 hover:bg-slate-900/90 transition-all duration-300 group shadow-lg shadow-black/20"
            >
              <div>
                <div className="flex items-center justify-between mb-4">
                  <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-800 text-cyan-400 border border-slate-700 font-semibold">
                    {ex.joint}
                  </span>
                  <span className="text-xs font-mono text-slate-400">{ex.side}</span>
                </div>

                <h3 className="text-xl font-bold text-white group-hover:text-cyan-300 transition-colors mb-2">
                  {ex.name}
                </h3>
                <p className="text-xs text-slate-300 mb-4 leading-relaxed">{ex.indication}</p>

                <div className="space-y-2 pt-2 border-t border-slate-800/70 text-xs font-mono">
                  <div className="flex items-center justify-between text-slate-400">
                    <span>Target Range:</span>
                    <strong className="text-emerald-400">{ex.range}</strong>
                  </div>
                  <div className="flex items-center justify-between text-slate-400">
                    <span>Key Landmarks:</span>
                    <span className="text-slate-300 text-[11px] truncate max-w-[160px]">{ex.landmarks}</span>
                  </div>
                </div>
              </div>

              <div className="pt-6 mt-4">
                <Button
                  variant="outline"
                  size="sm"
                  className="w-full justify-between group-hover:bg-cyan-500 group-hover:text-slate-950 group-hover:border-cyan-500 transition-all"
                  onClick={() => onSelectExercise?.(ex.id)}
                >
                  <span>Start Protocol</span>
                  <ArrowUpRight className="w-4 h-4" />
                </Button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
};
