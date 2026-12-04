/* Unit tests for 0.20 per-set double progression (coach.js suggest with item.perSet). Reference values worked out by hand in the comments. */
global.window = {};
require(require('path').join(__dirname,'..','..','plans.js')); require(require('path').join(__dirname,'..','..','coach.js'));
const data = require(require('path').join(__dirname,'..','..','data/exercises.json'));
const RC = window.RepsmithCoach;
const ex = new Map(data.exercises.map(e => [e.id, { ...e, custom: false }]));
const T = { 10: [100, 95.5, 92.2, 89.2, 86.3, 83.7, 81.1, 78.6, 76.2, 73.9, 70.7, 68.0], 9.5: [97.8, 93.9, 90.7, 87.8, 85.0, 82.4, 79.9, 77.4, 75.1, 72.3, 69.4, 66.7], 9: [95.5, 92.2, 89.2, 86.3, 83.7, 81.1, 78.6, 76.2, 73.9, 70.7, 68.0, 65.3], 8.5: [93.9, 90.7, 87.8, 85.0, 82.4, 79.9, 77.4, 75.1, 72.3, 69.4, 66.7, 64.0], 8: [92.2, 89.2, 86.3, 83.7, 81.1, 78.6, 76.2, 73.9, 70.7, 68.0, 65.3, 62.6], 7.5: [90.7, 87.8, 85.0, 82.4, 79.9, 77.4, 75.1, 72.3, 69.4, 66.7, 64.0, 61.3], 7: [89.2, 86.3, 83.7, 81.1, 78.6, 76.2, 73.9, 70.7, 68.0, 65.3, 62.6, 59.9], 6.5: [87.8, 85.0, 82.4, 79.9, 77.4, 75.1, 72.3, 69.4, 66.7, 64.0, 61.3, 58.6] };
const num = v => { if (v === '' || v == null) return null; const n = parseFloat(String(v).replace(',', '.')); return Number.isFinite(n) ? n : null; };
const normRpe = v => { const n = num(v); if (n == null || n < 1 || n > 10) return null; return Math.round(n * 2) / 2; };
const rpePct = (reps, rpe) => { const r = Math.round(num(reps)); if (!(r >= 1 && r <= 12)) return null; let q = normRpe(rpe); if (q == null) q = 10; if (q < 6.5) q = 6.5; return T[q][r - 1]; };
const e1rm = (w, r, rpe) => { const p = rpePct(r, rpe); return p ? w / (p / 100) : null; };
let sessions = [];
const settings = { increment: 2.5, backoffPct: 90, deloadEvery: 5, regressPct: 5 };
let n = 0; const uid = () => 'id' + (++n);
const loadOf = (e, s) => { const w = num(s.weight); return w > 0 ? w : null; };
const lastE1rm = (exId, before) => {
  const pts = sessions.filter(s => s.startedAt < before).sort((a, b) => a.startedAt - b.startedAt).map(s => { const it = s.items.find(i => i.exId === exId); if (!it) return null; let b = null; for (const x of it.sets) if (x.done && x.kind !== 'warmup') { const v = e1rm(num(x.weight), num(x.reps), x.rpe); if (v && (!b || v > b)) b = v; } return b; }).filter(Boolean);
  return pts.length ? pts[pts.length - 1] : null;
};
const C = RC.factory({ ex: () => ex, settings: () => settings, sessions: () => sessions, uid, num, normRpe, rpePct, e1rm, roundTo: (w, s) => Math.round(w / s) * s, lang: () => 0, lastE1rm, loadOf, sessionBw: () => null });
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; } else { fail++; console.log('FAIL', m); } };
const eq = (a, b, m) => ok(JSON.stringify(a) === JSON.stringify(b), `${m}: got ${JSON.stringify(a)} want ${JSON.stringify(b)}`);

const ses = (t, exId, sets, sig) => ({ id: 's' + t, startedAt: t, endedAt: t + 1, items: [{ exId, sig, sets: sets.map(([weight, reps, rpe]) => ({ kind: 'work', weight: String(weight), reps: String(reps), rpe: rpe == null ? '' : String(rpe), done: true })) }] });
const PS = [{ reps: '6-9', rpe: 10, rpeMax: 10 }, { reps: '10-12', rpe: 9, rpeMax: 9 }, { reps: '15-20', rpe: 8, rpeMax: 8 }];
const SIG = 'H1|6-9,10-12,15-20|ps';
const item = (perSet = PS) => ({ exId: 'cable-curl', method: 'H1', scheme: 'straight', reps: perSet[0].reps, rpe: perSet[0].rpe, rpeMax: perSet[0].rpeMax, sets: perSet.length, perSet });
const sug = (hist, it = item()) => { sessions = hist; return C.suggest(it, { before: 1e12, sig: SIG, effort: 'rir' }); };

/* set 1: 40 x 9 = top of 6-9 at RPE 10 (cap 10) -> 40 + 2.5 = 42.5, start again at 6
   set 2: 35 x 11 in 10-12 -> same 35, aim for 12
   set 3: 25 x 20 = top of 15-20 at RPE 8 (cap 8) -> 27.5, start at 15 */
let r = sug([ses(1000, 'cable-curl', [[40, 9, 10], [35, 11, 9], [25, 20, 8]], SIG)]);
eq(r.loads, [42.5, 35, 27.5], 'each set its own load');
eq(r.reps, [6, 12, 15], 'each set its own rep target');
eq([r.why, r.d.up, r.d.n, r.load], ['psUp', 2, 3, 42.5], 'reason: 2 of 3 sets up, first load 42.5');

/* set 3 reached 20 reps but at RPE 9 > cap 8 -> stays 25, target stays 20 (top of range) */
r = sug([ses(1000, 'cable-curl', [[40, 7, 10], [35, 12, 9], [25, 20, 9]], SIG)]);
eq(r.loads, [40, 37.5, 25], 'RPE above the set cap blocks the increase; set 2 at 12 goes up');
eq(r.reps, [8, 10, 20], 'targets: 7+1, reset to 10 after the increase, stays 20');

/* below the range: set 2 only 8 reps (range 10-12) -> same load, target 10 (bottom), not 9 */
r = sug([ses(1000, 'cable-curl', [[40, 6, 10], [35, 8, 9], [25, 16, 8]], SIG)]);
eq([r.loads, r.reps, r.why], [[40, 35, 25], [7, 10, 17], 'psReps'], 'below range: hold the load, target the bottom of the range');

/* last time only 2 sets were done: set 3 has no result -> no load from history (no e1RM in this history for a 15-20 estimate beyond 12 reps) */
r = sug([ses(1000, 'cable-curl', [[40, 9, 10], [35, 12, 9]], SIG)]);
eq([r.loads[0], r.loads[1], r.loads[2], r.reps[2]], [42.5, 37.5, null, null], 'a set without a result gets no load');

/* nothing logged ever: no suggestion load, reason "first" */
r = sug([]);
eq([r.load, r.why], [null, 'first'], 'first time: nothing to suggest');

/* history from the old layout (top set + back-off, other sig): the done sets map to the sets in order */
r = sug([{ id: 'o', startedAt: 500, endedAt: 501, items: [{ exId: 'cable-curl', sig: 'H1|6-9|topback', sets: [{ kind: 'top', weight: '40', reps: '8', rpe: '10', done: true }, { kind: 'backoff', weight: '36', reps: '12', rpe: '', done: true }] }] }]);
eq([r.loads[0], r.loads[1], r.reps[0], r.reps[1]], [40, 38.5, 9, 10], 'old top set + back-off history: 40 x 8 holds (target 9), 36 x 12 goes up to 38.5');

/* without perSet the old H1 rule is unchanged: 2 straight sets 10-12, both at 12 -> +2.5 */
sessions = [ses(1000, 'cable-curl', [[30, 12, 9], [30, 12, 9]], 'H1|10-12|straight')];
r = C.suggest({ exId: 'cable-curl', method: 'H1', scheme: 'straight', reps: '10-12', rpe: 9, rpeMax: 9, sets: 2 }, { before: 1e12, sig: 'H1|10-12|straight', effort: 'rir' });
eq([r.load, r.why, r.loads === undefined], [32.5, 'up', true], 'plain double progression untouched');

console.log(`perset tests: ${pass} pass, ${fail} fail`);
process.exit(fail ? 1 : 0);
