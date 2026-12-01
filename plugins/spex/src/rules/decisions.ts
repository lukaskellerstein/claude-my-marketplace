// The decision rules: a lasting decision says why, and a supersede names a decision that is accepted. What replaces
// a decision is sized by the rule of big and small changes (README, "Small or big"); these rules only make sure the
// record of it is whole.

import { featureDecisions, projectDecisions } from '../decisions.js';
import type { Finding } from '../types.js';
import type { RuleContext } from './requirements.js';

export function checkDecisions(ctx: RuleContext): Finding[] {
  const { feature } = ctx;
  const own = featureDecisions(feature, false);
  if (!own.length) return [];
  const all = (ctx.decisions ??= projectDecisions(ctx.root).decisions);
  const out: Finding[] = [];
  for (const d of own) {
    const f = (severity: Finding['severity'], code: string, message: string, fix: string): void => {
      out.push({ severity, code, message, fix, path: d.file, id: d.id });
    };
    if (!d.why) {
      if (d.supersedes) f('error', 'DEC-SUPERSEDE-WHY', `${d.id} supersedes ${d.supersedes} and gives no why`, 'A decision that replaces an accepted one says why the old one no longer holds. Add `why`.');
      else f('warning', 'DEC-NO-WHY', `${d.id} is a lasting decision with no why`, 'Every later plan reads it, and a later spec that wants to change it must know why it was made. Add `why`.');
    }
    if (!d.supersedes) continue;
    const target = all.find((x) => x.id === d.supersedes);
    const fix = `\`spex show ${feature.dir} --decisions --project\` lists the accepted decisions. Name one of them in supersedes, or drop the field.`;
    if (!target) f('error', 'DEC-UNKNOWN', `${d.id} supersedes ${d.supersedes}, which is no decision of the project`, fix);
    else if (target.status === 'open') f('error', 'DEC-UNKNOWN', `${d.id} supersedes ${target.id}, which is not accepted: its spec is not closed`, fix);
    else if (target.status === 'superseded' && target.superseded_by !== d.id) f('error', 'DEC-UNKNOWN', `${d.id} supersedes ${target.id}, which ${target.superseded_by} replaced already`, `Supersede ${target.superseded_by} instead, if it is the one that no longer holds.`);
  }
  return out;
}
