/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        surface: "#10141f",
        panel: "#171c29",
        panelAlt: "#1d2433",
        ridge: "#232c3d",
        accent: "#7dd3fc",
        accentSoft: "#1e3a5f",
        mint: "#5eead4",
        danger: "#fb7185",
        info: "#67e8f9",
        ink: "#e6edf8",
        muted: "#94a3b8",
      },
      fontFamily: {
        display: ["Space Grotesk", "sans-serif"],
        body: ["Manrope", "sans-serif"],
      },
      boxShadow: {
        glow: "0 22px 44px rgba(5, 10, 20, 0.55)",
        neu: "18px 18px 34px rgba(7, 10, 18, 0.72), -14px -14px 28px rgba(36, 44, 63, 0.72)",
        neuInset: "inset 10px 10px 18px rgba(7, 10, 18, 0.68), inset -8px -8px 18px rgba(36, 44, 63, 0.7)",
        neuSoft: "12px 12px 28px rgba(7, 10, 18, 0.5), -10px -10px 24px rgba(34, 42, 60, 0.65)",
      },
    },
  },
  plugins: [],
};
