import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Balaka Official Brand Colors
        brand: {
          DEFAULT: "#2E2D8E",
          light: "#4654AC",
          dark: "#1C1E5D",
          hover: "#252474",
        },
        accent: {
          DEFAULT: "#58C034",
          light: "#6cd946",
          dark: "#459c27",
        },
        navy: {
          950: "#050914",
          900: "#070E1E",
          850: "#0B132B",
          800: "#101D3F",
          700: "#1C2541",
          600: "#2B3A67",
        },
        slate: {
          900: "#0F172A",
          850: "#141E33",
          800: "#1E293B",
          750: "#25334D",
          700: "#334155",
          600: "#475569",
          500: "#64748B",
          400: "#94A3B8",
          300: "#CBD5E1",
          200: "#E2E8F0",
          100: "#F1F5F9",
          50: "#F8FAFC",
        },
        stone: {
          50: "#FAFAF9",
          100: "#F5F5F4",
          200: "#E7E5E4",
        },
        emerald: {
          500: "#10B981",
          600: "#059669",
        },
        teal: {
          500: "#14B8A6",
          600: "#0D9488",
        }
      },
      fontFamily: {
        sans: ["'Plus Jakarta Sans'", "Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["'JetBrains Mono'", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "monospace"],
      }
    },
  },
  plugins: [],
};
export default config;
