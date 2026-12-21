// Caelid — the hunt for the Greatsword.
//
// This file is the whole game *logic*. The browser runs it to play; the server
// runs the very same file to replay a submitted run and decide whether the
// Greatsword is earned. The client only ever sends the buttons it held on each
// tick; the outcome is recomputed server-side from a seed the server chose.
//
// Determinism rules for everything in this file:
//   no Math.random / Date / DOM, no transcendental Math functions.
//   Only + - * /, comparisons, Math.floor/round/min/max/imul. These are
//   bit-identical in every JS engine, so a run played in Firefox replays
//   exactly in Node.
//
// The hunt, in short:
//   SPRINT to cover ground toward the carriage; it costs stamina.
//   The pack closes in whenever you are not sprinting. LOOK back to see how far.
//   A dog lunges from one side: roll AWAY from it.
//   A crow dives from one side: roll INTO it.
//   Every clean dodge carries you to the next stretch of road.
//   At the chest you have moments to tear it open before the pack lands.
//   Too slow, and the pack bites (a hound's bite, not death) and falls back;
//   the count resets and the lock must be torn anew. The bite kills only if it
//   takes the last of your health.
//   Then one dog remains, and now you have the iron to answer it.

export const TICK_HZ = 60;
export const MAX_TICKS = TICK_HZ * 300;

export const IN = { LEFT: 1, RIGHT: 2, DODGE: 4, SPRINT: 8, LOOK: 16, ACT: 32, FLASK: 64 };
export const IN_MASK = 127;

export const T = {
  HP: 100, ST: 100,
  STAGES: 8, STAGE_LEN: 360,
  SPRINT_GAIN: 0.55, WALK_GAIN: 0.14, LOOK_GAIN: 0.07,
  SPRINT_COST: 0.32, ST_REGEN: 0.55, ST_DELAY: 24, EXHAUST_UNTIL: 30, ROLL_COST: 22,
  GAP_START: 50, GAP_MAX: 100, GAP_WALK: 0.30, GAP_SPRINT: 0.10,
  ROLL_T: 28, IF0: 2, IF1: 14,                 // i-frames: 13 ticks (~0.22s)
  // An attack: a growl (or caw) of random length you only HEAR, from one side;
  // then the LEAP, LEAP ticks long, when it shows itself. Roll during the leap.
  // A feint huffs where the leap would have been, and leaps later.
  LEAP: 20,
  DOG_PRE: [[42, 84], [26, 60]],               // [min, max] growl ticks, stage 0 -> last
  CROW_PRE: [[48, 90], [32, 66]],
  FEINT: [18, 34],
  CROW_EVERY: [260, 160],
  FEINT_CHANCE: [0, 0, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5],
  DOG_DMG: 40, CROW_DMG: 34, FINAL_DMG: 45,
  QUIET: 34,
  FLASKS: 1, FLASK_T: 50, FLASK_AT: 30, HEAL: 45,
  CHEST_T: 160, MASH_NEED: 18, CHEST_REST: 45,  // too slow at the lock: the pack bites (a hound's bite), falls back, and the lock must be torn anew
  SWORD_SHOW: 150,
  FINAL_PRE: [50, 90], STRIKE_EARLY: 26, STRIKE_LATE: 8,
};

// ------------------------------------------------------------ primitives --
function rand(s) { // mulberry32, state lives on the sim
  s.rng = (s.rng + 0x6D2B79F5) | 0;
  let t = s.rng;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const lerpStage = (s, pair) => Math.round(pair[0] + (pair[1] - pair[0]) * Math.min(s.stage, T.STAGES - 1) / (T.STAGES - 1));
const between = (s, lo, hi) => lo + Math.floor(rand(s) * (hi - lo + 1));
const preFor = (s, ranges) => between(s, lerpStage(s, [ranges[0][0], ranges[1][0]]), lerpStage(s, [ranges[0][1], ranges[1][1]]));
const pickSide = (s) => (rand(s) < 0.5 ? -1 : 1);

export function createSim(seed) {
  const s = {
    seed: seed >>> 0, rng: seed | 0, tick: 0, status: 'play', cause: null,
    prevIn: 0, events: [],
    phase: 'hunt', stage: 0, prog: 0, gap: T.GAP_START,
    hp: T.HP, st: T.ST, stIdle: 0, exhausted: false, sprinting: false, looking: false,
    flasks: T.FLASKS, drink: -1,
    roll: -1, rollDir: 0, rollWeak: false,
    atk: null, quiet: 90, crowCd: 0,
    phaseT: 0, mash: 0, finalTries: 0, chestRest: 0, chestTries: 0,
    dodges: 0, hits: 0,
  };
  s.crowCd = 260 + Math.floor(rand(s) * 140);
  return s;
}

// What an attack demands: away from a dog, into a crow, either way from a charge.
export function needed(kind, fromSide) {
  if (kind === 'dog') return -fromSide;
  if (kind === 'crow') return fromSide;
  return 0;
}

function startAttack(s, kind) {
  const sd = kind === 'final' ? 0 : pickSide(s);
  const fc = T.FEINT_CHANCE[Math.min(s.stage, T.STAGES - 1)];
  let pre, feint = 0;
  if (kind === 'dog') {
    pre = preFor(s, T.DOG_PRE);
    if (rand(s) < fc) feint = between(s, T.FEINT[0], T.FEINT[1]);
  } else if (kind === 'crow') {
    pre = preFor(s, T.CROW_PRE);
    if (rand(s) < fc * 0.6) feint = between(s, T.FEINT[0], T.FEINT[1]);
  } else {
    pre = between(s, T.FINAL_PRE[0], T.FINAL_PRE[1]);
    if (s.finalTries > 0 && rand(s) < 0.5) feint = between(s, T.FEINT[0], T.FEINT[1]);
  }
  const leap = pre + feint;
  s.atk = { kind, side: sd, t: 0, pre, feint, leap, strike: leap + T.LEAP, swing: -1, variant: Math.floor(rand(s) * 4) };
  s.events.push({ t: 'tell', kind, side: sd });
}

function tickAttack(s) {
  const a = s.atk;
  a.t++;
  if (a.feint && a.t === a.pre) s.events.push({ t: 'feint', kind: a.kind, side: a.side });
  if (a.t === a.leap) s.events.push({ t: 'leap', kind: a.kind, side: a.side });
  if (a.t >= a.strike) resolveStrike(s);
}

function hurt(s, dmg, src) {
  s.hp -= dmg;
  s.hits++;
  if (s.drink >= 0 && s.drink < T.FLASK_AT) s.drink = -1; // the flask spills
  s.events.push({ t: 'hurt', src, dmg });
  if (s.hp <= 0) die(s, src);
}

function die(s, cause) {
  s.hp = 0;
  s.status = 'dead';
  s.cause = cause;
  s.events.push({ t: 'death', cause });
}

function resolveStrike(s) {
  const a = s.atk;
  const want = needed(a.kind, a.side);
  let ok = false, why = 'none';
  if (a.kind === 'final' && a.swing >= 0) {
    const lead = a.strike - a.swing;
    if (lead <= T.STRIKE_EARLY && lead >= T.STRIKE_LATE) { ok = true; why = 'cleave'; }
    else why = lead > T.STRIKE_EARLY ? 'early' : 'late';
  }
  if (!ok && s.roll >= 0) {
    if (s.rollWeak) why = 'stamina';
    else if (s.roll > T.IF1) why = 'early';
    else if (s.roll < T.IF0) why = 'late';
    else if (s.rollDir === 0 || (want !== 0 && s.rollDir !== want)) why = 'wrong';
    else { ok = true; why = 'dodge'; }
  }
  s.events.push({ t: 'strike', kind: a.kind, side: a.side, ok, why });
  s.atk = null;
  s.quiet = T.QUIET;

  if (a.kind === 'final') {
    if (why === 'cleave') { s.status = 'won'; s.events.push({ t: 'won' }); return; }
    if (!ok) hurt(s, T.FINAL_DMG, 'alpha');
    s.finalTries++;
    s.quiet = 50;
    return;
  }
  if (ok) {
    s.dodges++;
    // the dodge carries you down the road
    s.prog = Math.max(s.prog, (s.stage + 1) * T.STAGE_LEN);
  } else {
    hurt(s, a.kind === 'dog' ? T.DOG_DMG : T.CROW_DMG, a.kind);
  }
  if (a.kind === 'dog') s.gap = 22 + Math.floor(rand(s) * 30);
  else s.crowCd = lerpStage(s, T.CROW_EVERY) + Math.floor(rand(s) * 150);
}

// ----------------------------------------------------------------- step --
export function step(s, input) {
  s.events.length = 0;
  if (s.status !== 'play') return s;
  input &= IN_MASK;
  const pressed = input & ~s.prevIn;
  s.prevIn = input;
  s.phaseT++;

  // the roll
  if (s.roll >= 0) { s.roll++; if (s.roll >= T.ROLL_T) s.roll = -1; }
  const dir = (input & IN.LEFT) && !(input & IN.RIGHT) ? -1 : (input & IN.RIGHT) && !(input & IN.LEFT) ? 1 : 0;
  if ((pressed & IN.DODGE) && s.roll < 0 && s.drink < 0 && (s.phase === 'hunt' || s.phase === 'final')) {
    s.roll = 0;
    s.rollDir = dir;
    s.rollWeak = s.st < 1;
    s.st = Math.max(0, s.st - T.ROLL_COST);
    s.stIdle = T.ST_DELAY;
    s.events.push({ t: 'roll', dir, weak: s.rollWeak });
  }

  // the flask
  if (s.drink >= 0) {
    s.drink++;
    if (s.drink === T.FLASK_AT) { s.hp = Math.min(T.HP, s.hp + T.HEAL); s.events.push({ t: 'heal' }); }
    if (s.drink >= T.FLASK_T) s.drink = -1;
  } else if ((pressed & IN.FLASK) && s.flasks > 0 && s.roll < 0 && (s.phase === 'hunt' || s.phase === 'final')) {
    s.flasks--;
    s.drink = 0;
    s.events.push({ t: 'flask' });
  }

  if (s.phase === 'hunt') hunt(s, input);
  else if (s.phase === 'chest') chest(s, pressed);
  else if (s.phase === 'sword') {
    if (s.phaseT >= T.SWORD_SHOW) { s.phase = 'final'; s.phaseT = 0; s.quiet = 40; s.events.push({ t: 'final' }); }
  } else if (s.phase === 'final') final(s, pressed);

  s.tick++;
  if (s.status === 'play' && s.tick >= MAX_TICKS) die(s, 'night');
  return s;
}

function hunt(s, input) {
  s.looking = !!(input & IN.LOOK);
  const wantSprint = (input & IN.SPRINT) && !s.looking && s.roll < 0 && s.drink < 0;
  s.sprinting = false;
  if (wantSprint && s.st > 0 && !s.exhausted) {
    s.sprinting = true;
    s.st -= T.SPRINT_COST;
    s.stIdle = T.ST_DELAY;
    if (s.st <= 0) { s.st = 0; s.exhausted = true; s.events.push({ t: 'exhausted' }); }
  }
  if (s.stIdle > 0) s.stIdle--;
  else if (s.st < T.ST) s.st = Math.min(T.ST, s.st + T.ST_REGEN);
  if (s.exhausted && s.st >= T.EXHAUST_UNTIL) s.exhausted = false;

  s.prog += s.sprinting ? T.SPRINT_GAIN : (s.looking ? T.LOOK_GAIN : T.WALK_GAIN);
  if (!s.atk && s.quiet === 0) s.gap = Math.max(0, s.gap - (s.sprinting ? T.GAP_SPRINT : T.GAP_WALK));

  while (s.stage < T.STAGES && s.prog >= (s.stage + 1) * T.STAGE_LEN) {
    s.stage++;
    s.events.push({ t: 'stage', stage: s.stage });
  }

  if (s.atk) {
    tickAttack(s);
  } else if (s.quiet > 0) {
    s.quiet--;
  } else if (s.stage >= T.STAGES) {
    s.phase = 'chest'; s.phaseT = 0; s.mash = 0;
    s.roll = -1; s.drink = -1;
    s.events.push({ t: 'chest' });
  } else if (s.gap <= 0) {
    startAttack(s, 'dog');
  } else if (--s.crowCd <= 0) {
    startAttack(s, 'crow');
  }
}

function chest(s, pressed) {
  if (s.chestRest > 0) {          // the pack has bitten and fallen back; presses here do not count
    if (--s.chestRest === 0) {
      s.phaseT = 0; s.mash = 0;
      s.events.push({ t: 'chestAgain', tries: s.chestTries });
    }
    return;
  }
  if (pressed & IN.ACT) {
    s.mash++;
    s.events.push({ t: 'mash', n: s.mash });
    if (s.mash >= T.MASH_NEED) {
      s.phase = 'sword'; s.phaseT = 0;
      s.events.push({ t: 'sword' });
      return;
    }
  }
  if (s.phaseT >= T.CHEST_T) {
    s.events.push({ t: 'strike', kind: 'pack', side: 0, ok: false, why: 'slow' });
    s.chestTries++;
    hurt(s, T.DOG_DMG, 'pack');   // not a death sentence: the same bite as any hound's
    if (s.status === 'play') s.chestRest = T.CHEST_REST;
  }
}

function final(s, pressed) {
  if (s.atk) {
    if ((pressed & IN.ACT) && s.atk.swing < 0 && s.roll < 0 && s.drink < 0) {
      s.atk.swing = s.atk.t + 1;
      s.events.push({ t: 'swing' });
    }
    tickAttack(s);
  } else if (s.quiet > 0) {
    s.quiet--;
  } else {
    startAttack(s, 'final');
  }
}

// ------------------------------------------------------------- verifying --
export function stateHash(s) {
  const q = (v) => Math.round(v * 64);
  const parts = [s.tick, s.status, s.phase, s.stage, q(s.prog), q(s.gap), q(s.hp), q(s.st), s.mash, s.chestRest, s.chestTries, s.dodges, s.hits, s.rng];
  const str = parts.join(',');
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(16).padStart(8, '0');
}

export function replay(seed, inputs) {
  const s = createSim(seed);
  const n = Math.min(inputs.length, MAX_TICKS);
  for (let i = 0; i < n && s.status === 'play'; i++) step(s, inputs[i]);
  return {
    status: s.status, ticks: s.tick, cause: s.cause, phase: s.phase,
    hp: Math.max(0, Math.round(s.hp)), hash: stateHash(s),
  };
}

// ------------------------------------------------- input log (RLE+varint) --
function pushVar(out, v) {
  while (v >= 128) { out.push((v & 127) | 128); v = Math.floor(v / 128); }
  out.push(v);
}

export function encodeInputs(inputs, n = inputs.length) {
  const out = [];
  pushVar(out, n);
  let i = 0;
  while (i < n) {
    const v = inputs[i] & IN_MASK;
    let run = 1;
    while (i + run < n && (inputs[i + run] & IN_MASK) === v) run++;
    pushVar(out, v); pushVar(out, run);
    i += run;
  }
  let bin = '';
  for (let k = 0; k < out.length; k++) bin += String.fromCharCode(out[k]);
  return btoa(bin);
}

export function decodeInputs(b64) {
  if (typeof b64 !== 'string' || b64.length > 200000 || !/^[A-Za-z0-9+/]*={0,2}$/.test(b64)) throw new Error('bad log');
  const bin = atob(b64);
  let pos = 0;
  const readVar = () => {
    let v = 0, mul = 1;
    for (let k = 0; k < 4; k++) {
      if (pos >= bin.length) throw new Error('truncated');
      const b = bin.charCodeAt(pos++);
      v += (b & 127) * mul;
      if (b < 128) return v;
      mul *= 128;
    }
    throw new Error('varint');
  };
  const n = readVar();
  if (n < 1 || n > MAX_TICKS) throw new Error('length');
  const out = new Uint8Array(n);
  let i = 0;
  while (i < n) {
    const v = readVar(), run = readVar();
    if (v > IN_MASK || run < 1 || i + run > n) throw new Error('run');
    out.fill(v, i, i + run);
    i += run;
  }
  if (pos !== bin.length) throw new Error('trailing');
  return out;
}
