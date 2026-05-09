/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          50: "#eff6ff",
          100: "#dbeafe",
          200: "#bfdbfe",
          300: "#93c5fd",
          400: "#60a5fa",
          500: "#3b82f6",
          600: "#2563eb",
          700: "#1d4ed8",
          800: "#1e40af",
          900: "#1e3a8a",
        },
        grade: {
          S: "#8b5cf6",
          A: "#10b981",
          B: "#3b82f6",
          C: "#f59e0b",
          D: "#ef4444",
        },
      },
      screens: {
        mobile: "375px",
        tablet: "768px",
        desktop: "1280px",
      },
    },
  },
  plugins: [],
};
