import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: "#0A0A0F",
          secondary: "#12121A",
          card: "#1A1A2E",
        },
        accent: {
          DEFAULT: "#6C63FF",
          hover: "#7B73FF",
          muted: "rgba(108, 99, 255, 0.12)",
        },
        text: {
          primary: "#E0E0E0",
          secondary: "#8888A0",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
