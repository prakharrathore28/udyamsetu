module.exports = {
  content: [
    "./frontend.html.html",
    "./frontend/**/*.{html,js}",
  ],
  theme: {
    extend: {},
  },
  plugins: [require("@tailwindcss/forms")],
};
