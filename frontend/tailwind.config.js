/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'forest-green': '#2d5016',
        'leaf-green': '#6a994e',
        'warm-off-white': '#faf8f3',
        'muted-amber': '#d4a373',
      },
    },
  },
  plugins: [],
}
