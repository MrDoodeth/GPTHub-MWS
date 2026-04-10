/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        surface: {
          DEFAULT: '#202123',
          secondary: '#343541',
          tertiary: '#444654',
        },
        accent: {
          DEFAULT: '#10a37f',
          hover: '#0d8c6e',
        },
      },
    },
  },
  plugins: [],
}
