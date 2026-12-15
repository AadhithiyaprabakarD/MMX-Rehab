/**
 * MMX DESIGN SYSTEM — "THE KINEMATICS LAB & CLINICAL SUITE"
 * 
 * Aesthetic: Precision medical biomechanics instrument × modern sports-science studio.
 * Palettes:
 * - Live Session: Deep Graphite (#0E1113) with Electric Lime (#C6F432) & Soft Coral (#FF6B5B)
 * - Clinical & Dashboard Pages: Modern Clean Medical Slate (#F8FAFC) & Crisp White (#FFFFFF)
 *   with authoritative Tech Navy (#0B132B / #0F172A), Bio-Teal / Cyan (#0284C7 / #06B6D4),
 *   Vibrant Emerald (#10B981 / #059669), and Warm Amber (#F59E0B).
 */

export const DESIGN_TOKENS = {
  surfaces: {
    // Clinical & analytical pages: Crisp medical slate & porcelain
    clinical: {
      base: '#F8FAFC',          // Slate-50: crisp, modern, clinical
      card: '#FFFFFF',          // Pure white cards
      subtle: '#F1F5F9',        // Slate-100: table headers, inner panels
      border: '#E2E8F0',        // Slate-200: refined hairline borders
      borderHover: '#CBD5E1',   // Slate-300: hover state
      text: '#0F172A',          // Slate-900: high-contrast authoritative dark slate
      textMuted: '#475569',     // Slate-600: clinical secondary text
      textSubtle: '#94A3B8',    // Slate-400: captions & helper hints
      gridLine: 'rgba(15, 23, 42, 0.04)',
    },
    // Deep graphite for live exercise camera session and unified top bar
    graphite: {
      base: '#0E1113',
      card: '#14181B',
      cardHover: '#1B2024',
      border: '#22272B',
      borderHairline: 'rgba(240, 242, 238, 0.1)',
      text: '#F0F2EE',
      textMuted: '#7E858B',
      textSubtle: '#4E555B',
      gridLine: 'rgba(240, 242, 238, 0.035)',
    },
  },

  // Color harmony for healthcare, AI tracking, telemetry, and clinical states
  brand: {
    navy: {
      DEFAULT: '#0F172A',
      dark: '#0B132B',
      light: '#1E293B',
      tint: '#F1F5F9',
    },
    cyan: {
      DEFAULT: '#0284C7', // Clinical Cyan for AI joints, goniometer, primary accents
      light: '#38BDF8',
      dark: '#0369A1',
      tint: '#E0F2FE',
      border: '#BAE6FD',
    },
    teal: {
      DEFAULT: '#0D9488', // Bio-Teal for kinematic vectors and joint ROM
      light: '#14B8A6',
      dark: '#0F766E',
      tint: '#CCFBF1',
      border: '#99F6E4',
    },
    emerald: {
      DEFAULT: '#10B981', // Clinical Success, 94%+ Adherence, perfect repetitions
      light: '#34D399',
      dark: '#059669',
      tint: '#D1FAE5',
      border: '#A7F3D0',
    },
    lime: {
      DEFAULT: '#C6F432', // Electric Lime for real-time live telemetry & active sensor
      dark: '#A6D220',
      tint: 'rgba(198, 244, 50, 0.15)',
      glow: 'rgba(198, 244, 50, 0.4)',
    },
    amber: {
      DEFAULT: '#F59E0B', // Caution, attention needed, mild compensation
      light: '#FBBF24',
      dark: '#D97706',
      tint: '#FEF3C7',
      border: '#FDE68A',
    },
    coral: {
      DEFAULT: '#FF6B5B', // Error, out-of-range, valgus alert
      dark: '#EF4444',
      tint: '#FEE2E2',
      border: '#FECACA',
      glow: 'rgba(255, 107, 91, 0.35)',
    },
    indigo: {
      DEFAULT: '#4F46E5', // Protocol prescriptions & physio station
      light: '#6366F1',
      tint: '#EEF2FF',
      border: '#C7D2FE',
    },
  },

  typography: {
    fonts: {
      heading: "'Plus Jakarta Sans', -apple-system, sans-serif",
      body: "'Plus Jakarta Sans', -apple-system, sans-serif",
      mono: "'JetBrains Mono', monospace",
    },
    scales: {
      telemetryDisplay: 'text-6xl sm:text-7xl font-bold font-mono tracking-tighter',
      telemetryLarge: 'text-4xl sm:text-5xl font-bold font-mono tracking-tight',
      telemetryMedium: 'text-2xl sm:text-3xl font-semibold font-mono tracking-tight',
      telemetrySmall: 'text-base sm:text-lg font-medium font-mono',
      telemetryBadge: 'text-xs font-mono uppercase tracking-wider',

      h1: 'text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight font-heading',
      h2: 'text-2xl sm:text-3xl font-bold tracking-tight font-heading',
      h3: 'text-xl sm:text-2xl font-bold tracking-tight font-heading',
      h4: 'text-base sm:text-lg font-semibold tracking-tight font-heading',

      bodyLarge: 'text-lg leading-relaxed font-body',
      bodyRegular: 'text-sm sm:text-base leading-normal font-body',
      bodySmall: 'text-xs sm:text-sm text-slate-500 font-body',
    },
  },

  radii: {
    none: '0px',
    sm: '4px',
    md: '6px',
    panel: '8px',
    lg: '12px',
    pill: '9999px',
  },

  borders: {
    hairline: '1px solid',
  },
} as const;
