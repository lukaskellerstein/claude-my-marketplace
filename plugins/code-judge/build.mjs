// Bundle src/cli.ts into scripts/code-judge.mjs: one file, no install step for users.
// The banner gives the CommonJS dependency (yaml) a `require` inside the ESM bundle.
import { build } from 'esbuild';

await build({
  entryPoints: ['src/cli.ts'],
  bundle: true,
  platform: 'node',
  format: 'esm',
  target: 'node22',
  outfile: 'scripts/code-judge.mjs',
  banner: {
    js: ['#!/usr/bin/env node', "import { createRequire as __createRequire } from 'node:module';", 'const require = __createRequire(import.meta.url);'].join('\n'),
  },
  logLevel: 'warning',
  legalComments: 'none',
  // Whitespace and syntax only: identifiers stay, so a stack trace from a user's repo still reads.
  minifyWhitespace: true,
  minifySyntax: true,
});
