import type { KnipConfig } from "knip";

const config: KnipConfig = {
  entry: ["src/app/**/*.{js,ts,jsx,tsx}", "next.config.js"],
  project: ["**/*.{js,ts,jsx,tsx}"],
  ignore: ["**/*.d.ts", "**/node_modules/**", ".next/**", "out/**"],
  ignoreDependencies: [
    "eslint-config-next",
    "@types/node",
    "@types/react",
    "@types/react-dom",
    "@hookform/resolvers",
    "axios",
    "clsx",
    "date-fns",
    "lucide-react",
    "react-hook-form",
    "tailwind-merge",
    "zod",
    "zustand",
  ],
};

export default config;
