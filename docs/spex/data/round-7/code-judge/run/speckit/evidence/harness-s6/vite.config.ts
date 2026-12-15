import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
export default defineConfig({
  root: "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/evidence/harness-s6", cacheDir: "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/evidence/harness-s6/.cache", plugins: [react()],
  resolve: { dedupe: ["react", "react-dom", "react-i18next", "i18next", "@tanstack/react-query"] },
  build: { outDir: "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/evidence/harness-s6/dist", emptyOutDir: true },
  server: { fs: { strict: false } },
});
