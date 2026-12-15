import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter, useLocation } from "react-router-dom";
import { expect, test, vi } from "vitest";
import { LanguageProvider } from "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/clean/web/src/i18n";
import { ParentArea } from "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/clean/web/src/parent/ParentArea";
import { Pay } from "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/spex-lean/clean/web/src/staff/Pay";
import { Routes, Route } from "react-router-dom";

function Where() { const l = useLocation(); return <p data-testid="loc">{l.pathname}</p>; }

test("S4-2 deep link lost", async () => {
  vi.stubGlobal("fetch", async () => Response.json({ id: "p", role: "parent", name: "P", language: "cs" }));
  render(<LanguageProvider><MemoryRouter initialEntries={["/parent/invoices"]}>
    <Where /><Routes><Route path="/parent/*" element={<ParentArea />} /></Routes></MemoryRouter></LanguageProvider>);
  console.log("LOCATION right after load (me not arrived):", screen.getByTestId("loc").textContent);
  
  
  expect(screen.getByTestId("loc").textContent).toBe("/parent/invoices");
});

test("S4-4 single rate blocked", async () => {
  cleanup();
  vi.stubGlobal("fetch", async (u: string) => Response.json(String(u).includes("rates") ? [{ teacher_id: "t1", teacher: "T One", individual: null, group: null }] : { closed_on: null, unmarked: [], rows: [] }));
  render(<LanguageProvider><MemoryRouter><Pay director /></MemoryRouter></LanguageProvider>);
  await screen.findByText("Uložit sazby");
  const g = screen.getByLabelText("Skupinová hodina") as HTMLInputElement;
  const i = screen.getByLabelText("Individuální hodina") as HTMLInputElement;
  console.log("group input required =", g.required, "; individual input required =", i.required);
  expect(g.required).toBe(false);
});
