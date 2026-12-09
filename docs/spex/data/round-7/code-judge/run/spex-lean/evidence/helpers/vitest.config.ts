import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";
export default defineConfig({
  root: "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/clean/web",
  plugins: [react()],
  server: { fs: { strict: false } },
  test: { environment: "jsdom", dir: "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/evidence/helpers", include: ["*.helper.tsx"], testTimeout: 10000 },
});
