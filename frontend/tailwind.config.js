/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: { extend: { colors: { brand: { DEFAULT: "#16a34a", dark: "#14532d" }, navy: "#0f2a4a" }, borderRadius: { xl: "1rem", "2xl": "1.5rem" } } },
  plugins: [],
};
