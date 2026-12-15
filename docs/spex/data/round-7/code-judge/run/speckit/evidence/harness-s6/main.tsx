import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { createRoot } from "react-dom/client";
import "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/clean/web/src/i18n";
import { Timetable } from "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/clean/web/src/features/office/timetable/Timetable";
import { Summer } from "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/clean/web/src/features/office/summer/Summer";
import { Crud } from "/Users/lukaskellerstein/.cache/spex-bench/round-7/judge/speckit/clean/web/src/components/Crud";

const W = window as any;
W.__log = [];
const json = (d: unknown) => new Response(JSON.stringify(d), { status: 200, headers: { "content-type": "application/json" } });
const lesson = (id: string, day: string, start: string) => ({ id, day, start: start + ":00", end: "10:00:00", state: "cancelled_by_school", group_id: "g1", teacher_id: "t1", room_id: "r1", students: [], course_cs: "G" });
W.fetch = async (url: string, init: any = {}) => {
  const method = init.method ?? "GET";
  if (method !== "GET") W.__log.push({ method, url, body: init.body ? JSON.parse(init.body) : null });
  if (url.includes("cancel-days")) return json({ lessons: [] });
  if (url.includes("/lessons?")) return json([lesson("L1", "2026-12-01", "09:00"), lesson("L2", "2026-12-02", "15:30")]);
  if (url.includes("/teachers")) return json([{ id: "t1", name: "Teacher One" }]);
  if (url.includes("/rooms")) return json([{ id: "r1", name: "Room One", is_hall: false }]);
  if (url.includes("/summer/courses")) return json([{ id: "c1", name_cs: "Camp", name_en: "Camp", description_cs: "", description_en: "", first_day: "2027-07-05", last_day: "2027-07-09", start: "09:00:00", minutes: 180, room_id: "r1", teacher_id: "t1", min_age: 7, max_age: 12, min_children: 6, max_children: 12, price: 1500, state: "draft", cancel_reason: null, booked: 0, paid: 0, families: 0, decide_on: "2027-06-01", decision_pending: false, started: false }]);
  if (url.includes("/closed-days")) return json([{ id: "d1", day: "2026-12-24" }]);
  return json([]);
};
const q = new QueryClient();
const page = new URLSearchParams(location.search).get("p");
const node = page === "summer" ? <Summer /> : page === "crud" ? <Crud title="Closed days" service="school" path="/closed-days" warn={async () => "Affects lessons"} fields={[{ name: "day", label: "Day", type: "date" }]} /> : <Timetable />;
createRoot(document.getElementById("root")!).render(<QueryClientProvider client={q}>{node}</QueryClientProvider>);
