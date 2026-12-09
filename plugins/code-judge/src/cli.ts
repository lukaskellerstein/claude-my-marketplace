// code-judge: one command for each thing a script decides. Every command works on one run folder (--out).
import path from 'node:path';
import { applyBreaks, pickPlaces } from './breaks.js';
import { checklist } from './checklist.js';
import { compare } from './compare.js';
import { runDocCommands, scanDocs } from './docs.js';
import { checkEvidence, defectsAgain, recount } from './evidence.js';
import { buildMap } from './map.js';
import { measure } from './metrics.js';
import { prepare } from './prepare.js';
import { down, runs, up } from './runs.js';
import { selftestCheck, selftestList, selftestMake, selftestOwner } from './selftest.js';
import { ship } from './ship.js';
import { slices } from './slices.js';
import { plan, scorecardOf, show } from './show.js';
import { total } from './total.js';
import { loadRubric, pluginVersion } from './types.js';
import { JudgeError, die, home, walk } from './util.js';

const USAGE = `code-judge ${'<command>'} — scores a project from five angles: Works, Code, Tests, Docs, Ship

One score, in order:
  prepare [path] [--task F] [--result F] [--base REF] [--out DIR] [--model ID]
                         the clean copy, the map, the blind copy, the metrics, the places
  runs --out DIR         install, start, build, lint, own tests (outside the sandbox)
  ship --out DIR         the deployment checks (outside the sandbox)
  plan --out DIR [--only ROLE]   the agents to start, one line each
  show <role> --out DIR  what one agent needs: judge, reviewer, reproducer, merger, breaker, docs-judge, tester
  check-evidence --out DIR   drop every reason with no real place; say which judge runs again; count one cause one time
  breaks --out DIR       apply each break alone and run the tests (outside the sandbox)
  docs --out DIR         run the commands that the docs give (outside the sandbox)
  up | down --out DIR    start and stop the product, for the testers
  checklist --out DIR    task mode: the items a script decides, and the results of the testers
  total --out DIR        write scorecard.json and scorecard.md

Other:
  compare <scorecard>... [--force] [--out FILE]
  selftest list|make <copy>|owner|check  --file selftest.yaml [--to DIR] [--runs DIR]
  map [path] | metrics [path] | places [path] | docscan [path] | slices [path]     one step alone, as JSON
  recount --out DIR      a stored run with no copy of the code: count the shown findings again, with the merger's groups
  defects-again --out DIR   a complete run with its copies: make room for new reviewers, reproducers and a merger
  version`;

const VALUE_FLAGS = new Set(['out', 'task', 'result', 'base', 'model', 'unit', 'run', 'n', 'file', 'to', 'runs', 'only']);

function parse(argv: string[]) {
  const flags: Record<string, string | boolean> = {};
  const rest: string[] = [];
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (!arg.startsWith('--')) {
      // An agent brief gives `unit=. run=2`: the same as --unit . --run 2.
      const pair = /^(\w+)=(.*)$/.exec(arg);
      if (pair && VALUE_FLAGS.has(pair[1])) flags[pair[1]] = pair[2];
      else rest.push(arg);
      continue;
    }
    const [name, inline] = arg.slice(2).split('=', 2);
    if (VALUE_FLAGS.has(name)) flags[name] = inline ?? argv[++i] ?? die(`--${name} needs a value`);
    else flags[name] = true;
  }
  return { flags, rest };
}

async function main(): Promise<string> {
  const [command, ...argv] = process.argv.slice(2);
  const { flags, rest } = parse(argv);
  const str = (name: string) => (typeof flags[name] === 'string' ? (flags[name] as string) : undefined);
  const out = () => str('out') ?? die(`\`code-judge ${command}\` needs --out <run folder>`);
  const file = () => str('file') ?? die(`\`code-judge selftest\` needs --file <selftest.yaml>`);
  const alone = () => {
    const root = path.resolve(home(rest[0] ?? '.'));
    const rubric = loadRubric();
    const files = walk(root, new Set(rubric.ignore));
    return { root, rubric, files, units: buildMap(root, files) };
  };
  switch (command) {
    case 'prepare':
      return prepare({ source: rest[0], out: str('out'), task: str('task'), result: str('result'), base: str('base'), model: str('model') });
    case 'runs':
      return runs(out(), flags.sandboxed === true);
    case 'ship':
      return ship(out());
    case 'plan':
      return plan(out(), str('only'));
    case 'show':
      return rest[0] === 'scorecard' ? scorecardOf(out()) : show(rest[0] ?? die('show needs a role'), out(), { unit: str('unit'), run: str('run'), n: str('n') });
    case 'check-evidence':
      return checkEvidence(out());
    case 'recount':
      return recount(out());
    case 'defects-again':
      return defectsAgain(out());
    case 'breaks':
      return applyBreaks(out());
    case 'docs':
      return runDocCommands(out());
    case 'up':
      return up(out());
    case 'down':
      return down(out());
    case 'checklist':
      return checklist(out());
    case 'total':
      return total(out());
    case 'compare':
      return compare(rest, flags.force === true, str('out'));
    case 'selftest':
      if (rest[0] === 'list') return selftestList(file());
      if (rest[0] === 'make') return selftestMake(rest[1] ?? die('selftest make needs the name of a copy'), file(), str('to') ?? die('selftest make needs --to <folder>'));
      if (rest[0] === 'owner') return selftestOwner(file(), str('to') ?? die('selftest owner needs --to <folder>'));
      if (rest[0] === 'check') return selftestCheck(file(), str('runs') ?? die('selftest check needs --runs <folder>'));
      return die('selftest: list, make, owner or check');
    case 'map':
      return JSON.stringify({ units: alone().units }, null, 2);
    case 'metrics': {
      const a = alone();
      return JSON.stringify(measure(a.root, a.files, a.units, a.rubric), null, 2);
    }
    case 'places': {
      const a = alone();
      return JSON.stringify(pickPlaces(a.root, a.files, a.units, a.rubric), null, 2);
    }
    case 'docscan': {
      const a = alone();
      return JSON.stringify(scanDocs(a.root, a.files, a.units, a.rubric), null, 2);
    }
    case 'slices': {
      const a = alone();
      return JSON.stringify(slices(a.root, a.files, a.rubric), null, 2);
    }
    case 'version':
      return `code-judge ${pluginVersion()} · rubric ${loadRubric().version}`;
    default:
      return USAGE;
  }
}

main().then(
  (text) => {
    console.log(text);
    // A product that `up` left running must not keep this process alive.
    process.exit(0);
  },
  (error) => {
    if (error instanceof JudgeError) {
      console.error(`code-judge: ${error.message}`);
      process.exit(2);
    }
    console.error(error);
    process.exit(1);
  },
);
