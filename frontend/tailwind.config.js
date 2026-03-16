/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // RefineAI dark industrial palette
        background: '#0f1117',
        surface: '#1a1d27',
        'surface-2': '#222636',
        'surface-3': '#2a2f45',
        border: '#2e3248',
        'border-light': '#3a3f5c',
        accent: {
          DEFAULT: '#3b82f6',
          hover: '#2563eb',
          light: '#60a5fa',
          subtle: 'rgba(59,130,246,0.12)',
        },
        warning: {
          DEFAULT: '#f59e0b',
          light: '#fbbf24',
          subtle: 'rgba(245,158,11,0.12)',
        },
        danger: {
          DEFAULT: '#ef4444',
          light: '#f87171',
          subtle: 'rgba(239,68,68,0.12)',
        },
        success: {
          DEFAULT: '#22c55e',
          light: '#4ade80',
          subtle: 'rgba(34,197,94,0.12)',
        },
        info: {
          DEFAULT: '#06b6d4',
          light: '#22d3ee',
          subtle: 'rgba(6,182,212,0.12)',
        },
        text: {
          primary: '#f1f5f9',
          secondary: '#94a3b8',
          muted: '#64748b',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      borderRadius: {
        DEFAULT: '8px',
        lg: '12px',
        xl: '16px',
      },
      boxShadow: {
        card: '0 1px 3px rgba(0,0,0,0.4), 0 1px 2px rgba(0,0,0,0.3)',
        'card-hover': '0 4px 12px rgba(0,0,0,0.5), 0 0 0 1px rgba(59,130,246,0.2)',
        glow: '0 0 20px rgba(59,130,246,0.3)',
        'glow-danger': '0 0 20px rgba(239,68,68,0.3)',
        'glow-success': '0 0 20px rgba(34,197,94,0.2)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'fade-in': 'fadeIn 0.3s ease-in-out',
        'slide-up': 'slideUp 0.3s ease-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { transform: 'translateY(8px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
}
