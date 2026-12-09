import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";
export default defineConfig({ plugins:[react()], root: "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/evidence/defects/h4", server:{fs:{strict:false}}, test:{environment:"jsdom", include:["*.test.tsx"], testTimeout:10000}});
