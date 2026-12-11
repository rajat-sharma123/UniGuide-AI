/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        emeraldBrand: "#16856B",
        emeraldDark: "#116A55",
        navyBrand: "#122B3E",
        surfaceBg: "#F7F9F7",
        sageAccent: "#DCEDE5",
      },
      fontFamily: {
        sans: ["Inter", "Manrope", "system-ui", "-apple-system", "sans-serif"],
      },
      boxShadow: {
        soft: "0 8px 30px -10px rgba(18, 43, 62, 0.08)",
        card: "0 2px 12px -2px rgba(18, 43, 62, 0.06)",
      },
    },
  },
  plugins: [],
};
