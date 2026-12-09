import { render } from "@testing-library/react";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";
import { test, vi } from "vitest";
import { ParentArea } from "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/clean/web/src/parent/ParentArea";
import { LanguageProvider } from "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/clean/web/src/i18n";
const out = (s: string) => process.stderr.write(s + "\n");
function Loc() { const l = useLocation(); out("LOCATION " + l.pathname); return null; }
test("S4-3 deep link lost on reload", async () => {
  vi.stubGlobal("fetch", async (url: string) => {
    await new Promise(r => setTimeout(r, 100));
    if (url.includes("identity/me")) return Response.json({ id:"1", email:"p@x.cz", name:"P", role:"parent", active:true });
    return Response.json([]);
  });
  out("start at /parent/invoices, signed-in parent (identity/me answers after 100 ms)");
  render(<LanguageProvider><MemoryRouter initialEntries={["/parent/invoices"]}><Loc /><Routes><Route path="/parent/*" element={<ParentArea />} /></Routes></MemoryRouter></LanguageProvider>);
  await new Promise(r => setTimeout(r, 400));
  out("h1 after session check: " + document.querySelector("h1")?.textContent);
});
