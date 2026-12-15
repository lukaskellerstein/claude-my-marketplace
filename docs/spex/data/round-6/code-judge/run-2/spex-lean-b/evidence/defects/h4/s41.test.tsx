import { cleanup, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { expect, test, vi } from "vitest";
import { Payments } from "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/clean/web/src/staff/Payments";
import { LanguageProvider } from "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/spex-lean-b/clean/web/src/i18n";

test("S4-1 row state carries to next row", async () => {
  let rows = [
    { id: "B1", date: "2026-12-01", amount: 100, currency: "CZK", variable_symbol: "1", account_name: "A", message: "m1", reason: "wrong_amount" },
    { id: "B2", date: "2026-12-02", amount: 5000, currency: "CZK", variable_symbol: "2", account_name: "B", message: "m2", reason: "wrong_amount" },
  ];
  const invoices = [{ id: "INV1", number: "2026-001", customer: { name: "Novak" }, total: 900 }, { id: "INV2", number: "2026-002", customer: { name: "Svoboda" }, total: 5000 }];
  const posts: string[] = [];
  vi.stubGlobal("fetch", async (url: string, init?: RequestInit) => {
    if (init?.method === "POST") { posts.push(url + " " + init.body); rows = rows.slice(1); return Response.json({}); }
    if (url.includes("bank/open")) return Response.json(rows);
    if (url.includes("invoices")) return Response.json(invoices);
    return Response.json([]);
  });
  render(<LanguageProvider><MemoryRouter><Payments /></MemoryRouter></LanguageProvider>);
  await screen.findByText("m1");
  await userEvent.selectOptions(screen.getAllByLabelText("Faktura")[0], "INV1");
  await userEvent.click(screen.getAllByRole("checkbox")[0]);
  await userEvent.click(screen.getAllByRole("button", { name: "Přiřadit" })[0]);
  await screen.findByText("m2");
  await new Promise(r => setTimeout(r, 100));
  console.log("POSTS", posts);
  console.log("Remaining row (m2) select value:", (screen.getAllByLabelText("Faktura")[0] as HTMLSelectElement).value, "settle checked:", (screen.getAllByRole("checkbox")[0] as HTMLInputElement).checked);
  expect((screen.getAllByLabelText("Faktura")[0] as HTMLSelectElement).value).toBe("");
});
