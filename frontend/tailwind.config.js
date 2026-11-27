/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#0F6E7C',
          light: '#148C9D',
          dark: '#0B4F59',
          50: '#F0F9FA',
          100: '#D5F1F5',
        },
        surface: {
          DEFAULT: '#F4F6F8',
          card: '#FFFFFF',
        }
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
