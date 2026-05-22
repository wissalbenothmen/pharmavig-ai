/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'ui-sans-serif', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'Menlo', 'monospace'],
      },
      colors: {
        pharma: {
          50:  '#f1f5f9',
          100: '#e2e8f0',
          200: '#cbd5e1',
          300: '#94a3b8',
          400: '#64748b',
          500: '#475569',
          600: '#334155',
          700: '#1e293b',
          800: '#101a2e',
          900: '#0a1426',
          950: '#06101f',
        },
        brand: {
          50:  '#e6fffa',
          100: '#b2f5ea',
          200: '#81e6d9',
          300: '#4fd1c5',
          400: '#38d4b6',
          500: '#00d4aa',
          600: '#00b894',
          700: '#008874',
          800: '#005c4f',
          900: '#003d30',
        },
        accent: {
          sky:    '#38bdf8',
          indigo: '#818cf8',
          violet: '#a78bfa',
          orange: '#fb923c',
          pink:   '#f472b6',
        },
        teal: {
          400: '#2dd4bf',
          500: '#14b8a6',
          600: '#0d9488',
        },
      },
      backgroundImage: {
        'aurora':       'radial-gradient(60% 80% at 10% 20%, rgba(0,212,170,0.10) 0%, rgba(0,0,0,0) 60%), radial-gradient(50% 70% at 90% 100%, rgba(56,189,248,0.10) 0%, rgba(0,0,0,0) 60%), linear-gradient(180deg, #06101f 0%, #0a1426 100%)',
        'brand-glow':   'radial-gradient(40% 60% at 50% 0%, rgba(0,212,170,0.25) 0%, rgba(0,0,0,0) 70%)',
        'mesh-card':    'linear-gradient(180deg, rgba(255,255,255,0.02) 0%, rgba(255,255,255,0) 100%)',
      },
      boxShadow: {
        'glow-brand':   '0 0 0 1px rgba(0,212,170,0.30), 0 8px 30px -10px rgba(0,212,170,0.30)',
        'glow-danger':  '0 0 0 1px rgba(239,68,68,0.30), 0 8px 30px -10px rgba(239,68,68,0.30)',
        'card':         '0 1px 0 0 rgba(255,255,255,0.04) inset, 0 8px 20px -12px rgba(0,0,0,0.6)',
      },
      animation: {
        'pulse-soft':   'pulse-soft 2.4s ease-in-out infinite',
        'shimmer':      'shimmer 1.6s linear infinite',
        'fade-in-up':   'fade-in-up 0.4s ease-out both',
      },
      keyframes: {
        'pulse-soft':   { '0%,100%': { opacity: 1 }, '50%': { opacity: 0.5 } },
        'shimmer':      {
          '0%':   { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        'fade-in-up':   {
          '0%':   { opacity: 0, transform: 'translateY(6px)' },
          '100%': { opacity: 1, transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
}
