import * as G from './caelid-sim.mjs';
const { IN, T } = G;

function solve(seed) {
  const s = G.createSim(seed);
  const inputs = new Uint8Array(G.MAX_TICKS + 8);
  let n = 0;
  let prev = 0;
  let didDodge = false;
  while (s.status === 'play' && n < G.MAX_TICKS) {
    let input = 0;
    const pressed = (bits) => bits & ~prev;
    if (s.phase === 'hunt') {
      if (s.atk) {
        // schedule roll so it resolves with ~7 ticks of roll elapsed
        if (!didDodge && s.atk.kind !== 'final' && s.atk.t === s.atk.strike - 8 && s.roll < 0 && s.st >= 1) {
          const want = G.needed(s.atk.kind, s.atk.side);
          input = IN.DODGE | (want < 0 ? IN.LEFT : IN.RIGHT);
          didDodge = true;
        } else {
          if (s.st > 45) input |= IN.SPRINT;
        }
      } else {
        if (s.st > 45 && s.stage < T.STAGES) input |= IN.SPRINT;
      }
    } else if (s.phase === 'chest') {
      // alternate ACT so each press is a rising edge
      if (s.chestRest <= 0 && (s.mash % 2 === 0 ? (prev & IN.ACT) === 0 : true)) {
        // simpler: toggle ACT based on prev
        input = (prev & IN.ACT) ? 0 : IN.ACT;
      } else {
        input = (prev & IN.ACT) ? 0 : IN.ACT;
      }
    } else if (s.phase === 'sword') {
      input = 0;
    } else if (s.phase === 'final') {
      if (s.atk) {
        if (s.atk.swing < 0 && s.atk.t === s.atk.leap + 4) {
          input = IN.ACT;
        }
      }
    }
    if (!(input & IN.DODGE)) didDodge = false;
    inputs[n++] = input;
    const prevPhase = s.phase;
    G.step(s, input);
    // reset didDodge after roll input used
    if (input & IN.DODGE) didDodge = true;
    prev = input;
  }
  return { s, inputs, n };
}
const seed = Number(process.argv[2] || 12345) >>> 0;
const { s, inputs, n } = solve(seed);
console.log(JSON.stringify({ seed, status: s.status, cause: s.cause, ticks: s.tick, n, hp: s.hp, phase: s.phase, hash: G.stateHash(s), log: G.encodeInputs(inputs, n) }));
