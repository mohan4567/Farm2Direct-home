/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        farm: {
          green: "#2F6E45",
          "green-light": "#5EA867",
          cream: "#FFF8EC",
          brown: "#A87A4C",
          gold: "#E3A63E",
        },
      },
      fontFamily: {
        display: ["Georgia", "serif"],
        body: ["Inter", "system-ui", "sans-serif"],
      },
      backgroundImage: {
        "farm-gradient": "linear-gradient(135deg, #2F6E45 0%, #5EA867 100%)",
      },
    },
  },
  plugins: [],
};
