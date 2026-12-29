/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        dungeon: {
          charcoal: '#0E1015',
          navy: '#151A26',
          stone: '#2A3142',
          gold: '#D4AF37',
          emerald: '#10B981',
          danger: '#EF4444',
        },
      },
      boxShadow: {
        torch: '0 0 28px rgba(212, 175, 55, 0.18)',
      },
    },
  },
  plugins: [],
};
