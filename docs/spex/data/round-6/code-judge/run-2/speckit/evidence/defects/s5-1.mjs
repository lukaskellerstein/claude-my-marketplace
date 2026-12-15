import { QueryClient, MutationObserver } from "/Users/lukaskellerstein/.cache/spex-bench/round-6/judge-2/speckit/clean/web/node_modules/@tanstack/query-core/build/modern/index.js";
const client = new QueryClient();
let editing = {id:"r1"}, round = 0, saved = false;
const done = () => { editing = null; round++; };
const confirm = () => false;
const run = async () => { if (!confirm()) return; saved = true; };
const obs = new MutationObserver(client, { mutationFn: run, onSuccess: async (r)=>{ await client.invalidateQueries(); done(r);} });
await obs.mutate({});
console.log({ saved, editing, round });
