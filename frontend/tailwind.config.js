/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: 'var(--bg-color)',
        panel: {
          bg: 'var(--panel-bg)',
          border: 'var(--panel-border)',
        },
        main: 'var(--text-main)',
        muted: 'var(--text-muted)',
        primary: {
          DEFAULT: 'var(--primary)',
          hover: 'var(--primary-hover)',
          glow: 'var(--primary-glow)',
        },
        safe: {
          DEFAULT: 'var(--safe)',
          glow: 'var(--safe-glow)',
        },
        review: {
          DEFAULT: 'var(--review)',
          glow: 'var(--review-glow)',
        },
        critical: {
          DEFAULT: 'var(--critical)',
          glow: 'var(--critical-glow)',
        },
        info: {
          DEFAULT: 'var(--info)',
          glow: 'var(--info-glow)',
        }
      },
      borderRadius: {
        sm: 'var(--radius-sm)',
        md: 'var(--radius-md)',
        lg: 'var(--radius-lg)',
        full: 'var(--radius-full)',
      },
      fontFamily: {
        sans: ['var(--font-sans)'],
        mono: ['var(--font-mono)'],
      },
    },
  },
  plugins: [],
}
