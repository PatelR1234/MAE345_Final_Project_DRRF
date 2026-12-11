// Merge the staff demos and our own demos into one training folder.
//
//   node ai_outputs/merge_demos.js [--staff il_dataset] [--own imitation_data] [--out il_merged]
//                                  [--offset 38] [--force]
//
// Written in Node (not Python) because the Windows laptop it was first run on had no Python yet.
//
// - Staff trial_NN is copied unchanged as trial_NN.
// - Own trial_NN becomes trial_(NN+offset) (default +38: trial_02..43 -> trial_40..81), cleaned:
//     * mid-flight hover steps (action all zero between the first and last move) are dropped:
//       our pilot paused between key presses (~17% of our frames, vs 58 frames in all 38 staff
//       demos), and hover is masked in flight anyway;
//     * backward steps (vx < 0) are dropped: never in the staff demos, never allowed in flight.
//   Leading/trailing idle is kept: the dataloader trims it (trim_idle).
//   Kept entries keep their original `timestep`; only images of kept steps are copied.
// - Each own trial's metadata.json gets session_name/trial_number updated, total_timesteps set to
//   the kept count, and a `merge` record (source folder, steps dropped and why).
// - Writes <out>/MERGE_REPORT.json. Sources are never modified.
// Train on it with: python ai_outputs/train.py --data il_merged ...

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const args = { staff: 'il_dataset', own: 'imitation_data', out: 'il_merged', offset: 38, force: false };
for (let i = 2; i < process.argv.length; i++) {
  const a = process.argv[i];
  if (a === '--force') args.force = true;
  else if (a.startsWith('--')) args[a.slice(2)] = process.argv[++i];
}
args.offset = Number(args.offset);
const abs = (p) => path.resolve(ROOT, p);
const staffDir = abs(args.staff), ownDir = abs(args.own), outDir = abs(args.out);

if (fs.existsSync(outDir)) {
  if (!args.force) { console.error(`${outDir} exists; pass --force to rebuild it`); process.exit(1); }
  fs.rmSync(outDir, { recursive: true });
}
fs.mkdirSync(outDir, { recursive: true });

const trials = (dir) => fs.readdirSync(dir).filter((d) => /^trial_\d+$/.test(d) &&
  fs.existsSync(path.join(dir, d, 'data_log.json')) && fs.existsSync(path.join(dir, d, 'metadata.json'))).sort();
const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const isIdle = (e) => e.action.every((a) => a === 0);
const name = (n) => `trial_${String(n).padStart(2, '0')}`;

function writeTrial(srcTrial, dstName, log, meta) {
  const dst = path.join(outDir, dstName);
  fs.mkdirSync(path.join(dst, 'images'), { recursive: true });
  for (const e of log) {
    const src = path.join(srcTrial, e.image_path);
    if (!fs.existsSync(src)) throw new Error(`missing frame ${src}`);
    fs.copyFileSync(src, path.join(dst, e.image_path));
  }
  fs.writeFileSync(path.join(dst, 'data_log.json'), JSON.stringify(log, null, 2));
  fs.writeFileSync(path.join(dst, 'metadata.json'), JSON.stringify(meta, null, 2));
}

const report = { staff: args.staff, own: args.own, offset: args.offset, trials: [] };
const taken = new Set();

for (const t of trials(staffDir)) {
  const src = path.join(staffDir, t);
  const log = readJson(path.join(src, 'data_log.json'));
  writeTrial(src, t, log, readJson(path.join(src, 'metadata.json')));
  taken.add(t);
  report.trials.push({ out: t, source: `${args.staff}/${t}`, steps: log.length, dropped_idle: 0, dropped_backward: 0 });
  process.stdout.write(`staff ${t} -> ${t} (${log.length} steps)\n`);
}

for (const t of trials(ownDir)) {
  const src = path.join(ownDir, t);
  const newName = name(Number(t.split('_')[1]) + args.offset);
  if (taken.has(newName)) throw new Error(`${t} -> ${newName} collides with a staff trial; raise --offset`);
  const full = readJson(path.join(src, 'data_log.json'));
  const moving = full.map((e, i) => (isIdle(e) ? -1 : i)).filter((i) => i >= 0);
  if (!moving.length) { console.warn(`skip ${t}: no moves`); continue; }
  const first = moving[0], last = moving[moving.length - 1];
  let droppedIdle = 0, droppedBack = 0;
  const log = full.filter((e, i) => {
    if (e.action[0] < 0) { droppedBack++; return false; }
    if (i > first && i < last && isIdle(e)) { droppedIdle++; return false; }
    return true;
  });
  const meta = readJson(path.join(src, 'metadata.json'));
  meta.session_name = newName;
  meta.trial_number = Number(newName.split('_')[1]);
  meta.total_timesteps = log.length;
  meta.merge = { source: `${args.own}/${t}`, original_timesteps: full.length,
    dropped_mid_flight_idle: droppedIdle, dropped_backward: droppedBack,
    note: 'mid-flight hover and backward steps removed (masked in flight); timesteps keep original numbering' };
  writeTrial(src, newName, log, meta);
  taken.add(newName);
  report.trials.push({ out: newName, source: `${args.own}/${t}`, steps: log.length,
    dropped_idle: droppedIdle, dropped_backward: droppedBack });
  process.stdout.write(`own   ${t} -> ${newName} (${log.length} kept, -${droppedIdle} idle, -${droppedBack} back)\n`);
}

const sum = (k, f = () => true) => report.trials.filter(f).reduce((s, r) => s + r[k], 0);
const own = (r) => r.source.startsWith(args.own);
report.totals = { trials: report.trials.length, staff_trials: report.trials.filter((r) => !own(r)).length,
  own_trials: report.trials.filter(own).length, steps: sum('steps'),
  own_dropped_idle: sum('dropped_idle'), own_dropped_backward: sum('dropped_backward') };
fs.writeFileSync(path.join(outDir, 'MERGE_REPORT.json'), JSON.stringify(report, null, 2));
console.log('\n', report.totals);
