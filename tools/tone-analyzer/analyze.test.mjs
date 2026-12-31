// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
//
// node --test tools/tone-analyzer/analyze.test.mjs
// Runs the analysis block of index.html on synthesized tones. No recordings are kept in the repository.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

const html = readFileSync(new URL("./index.html", import.meta.url), "utf8");
export const engine = new Function(html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1] + "\nreturn ToneEngine;")();
const SR = 44100, RADIO = { steps: 10, total: 900, step: 900, hz: 10 };

let seed = 1;
const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 - .5; };
// [ms, [hz, dB], ...] steps with silence around them, mains hum and hiss
function clip(rows, { noise = .003, hum = .03, lead = 130 } = {}) {
	const x = [];
	const add = (ms, notes) => { const n = Math.round(ms * SR / 1000); for (let k = 0; k < n; k++) x.push(notes.reduce((s, [f, db]) => s + .4 * 10 ** (db / 20) * Math.sin(2 * Math.PI * f * k / SR + f), 0)); };
	add(lead, []); rows.forEach(([ms, ...notes]) => add(ms, notes)); add(lead, []);
	return Float32Array.from(x, (v, i) => v + noise * rnd() + hum * Math.sin(2 * Math.PI * 50 * i / SR));
}
const read = (x, o) => engine.analyze(x, SR, o).steps;
const short = (steps) => steps.map((s) => [Math.round(s.ms / 10) * 10, ...s.notes.map((n) => Math.round(n.f))]);
function check(rows, o) {
	const got = read(clip(rows, o));
	assert.equal(got.length, rows.length, JSON.stringify(short(got)));
	rows.forEach(([ms, ...notes], i) => {
		assert.ok(Math.abs(got[i].ms - ms) < 4, `step ${i + 1}: ${got[i].ms} ms, not ${ms}`);
		const want = notes.map((n) => n[0]).sort((a, b) => a - b);
		assert.equal(got[i].notes.length, want.length, `step ${i + 1}: ${JSON.stringify(short(got)[i])}`);
		want.forEach((f, k) => assert.ok(Math.abs(got[i].notes[k].f - f) < 3, `step ${i + 1}: ${got[i].notes[k].f} Hz, not ${f}`));
	});
	return got;
}

const POWER_UP = [[200, [262, -19]], [200, [784, -6], [392, -10]], [200, [660, -3], [990, -8], [330, -13]],
	[160, [524, 0], [1048, -9], [1572, -6], [2096, -4]], [2120], [100, [1047, -8], [3141, -12]], [80], [80, [1047, -8]], [80, [3141, -12]], [200],
	[60, [1047, -8]], [60, [1319, -6]], [60, [1568, -5]]];
const PERMIT = [[40, [784, -3], [1568, 0]], [40, [523, -3], [1046, 0]], [40, [784, -3], [1568, 0]], [40, [659, -3], [1318, 0]]];

test("a chime with several notes per step, a long pause and short beeps", () => {
	const got = check(POWER_UP);
	got.forEach((s) => s.notes.length && assert.ok(s.match > .95, `match ${s.match}`));
	assert.ok(Math.abs(got[1].notes[0].db + 10) < 1.5);
	const parts = engine.fitRadio(engine.oneNote(got), RADIO);
	assert.deepEqual(parts.map((p) => p.map((s) => [s.hz, s.ms])), [[[520, 200], [780, 200], [660, 200], [1050, 160]],
		[[1050, 100], [0, 80], [1050, 80], [3140, 80], [0, 200], [1050, 60], [1320, 60], [1570, 60]]]);
});

test("40 ms steps with an octave pair", () => {
	const got = check(PERMIT);
	assert.deepEqual(engine.fitRadio(engine.oneNote(got), RADIO)[0].map((s) => s.hz), [780, 520, 780, 660]);
	assert.deepEqual(engine.fitRadio(engine.oneNote(got, { pick: "high" }), RADIO)[0].map((s) => s.hz), [1570, 1050, 1570, 1320]);
});

test("a clip cut tight around its tones", () => check(PERMIT, { lead: 0, hum: 0 }));
test("a single beep", () => check([[50, [1600, 0]]]));
test("the same beep twice", () => check([[50, [1600, 0]], [30], [50, [1600, 0]]]));
test("dual tone dialing", () => check([[100, [697, 0], [1209, 0]], [50], [100, [941, 0], [1477, 0]]]));
test("neighboring notes a semitone apart", () => check([[120, [523, 0]], [120, [554, 0]], [120, [587, 0]]]));
test("a long steady tone stays one step", () => check([[3000, [1000, 0]]]));
test("faint leftovers after the tones are not steps", () => {
	const got = read(clip([...PERMIT, [20, [480, -48], [683, -41], [1332, -34]]], { lead: 0, hum: 0, noise: 0 }));
	assert.deepEqual(short(got), [[40, 784, 1568], [40, 523, 1046], [40, 784, 1568], [40, 659, 1318]]);
});
const BEEPS = (...after) => clip([[100, [1047, 0]], ...after, [80, [1047, 0]]], { hum: 0, noise: 0 });
test("a faint leftover just after a tone doesn't take the tone's end", () =>
	assert.deepEqual(short(read(BEEPS([10], [22, [3000, -32]], [58]))), [[100, 1047], [90], [80, 1047]]));
test("a tone's ringing is part of the pause after it", () =>
	assert.deepEqual(short(read(BEEPS([18, [1062, -18], [3110, -19]], [62]))), [[100, 1047], [80], [80, 1047]]));
test("a room's echo adds no notes and no steps", () => {
	const dry = clip([[300], ...PERMIT, [80], [80, [1047, 0]], [400]], { hum: 0, noise: 0 }), x = Float32Array.from(dry), taps = [];
	seed = 1;
	for (let i = 0; i < 120; i++) { const d = .002 + .24 * (rnd() + .5); taps.push([Math.round(d * SR), rnd() * 10 ** (-3 * d / .3)]); }
	const g = 10 ** (-15 / 20) / Math.sqrt(taps.reduce((n, [, a]) => n + a * a, 0));
	for (const [d, a] of taps) for (let i = d; i < x.length; i++) x[i] += g * a * dry[i - d];
	const got = short(read(x));
	assert.deepEqual(got.map((s) => s.length - 1), [2, 2, 2, 2, 0, 1], JSON.stringify(got));
	assert.deepEqual(got.map((s) => s[0]), [40, 40, 40, 40, 80, 80]);
});
test("hiss alone and silence give nothing", () => {
	assert.deepEqual(read(clip([[1000]], { noise: .3 })), []);
	assert.deepEqual(read(new Float32Array(SR)), []);
	assert.deepEqual(read(new Float32Array(0)), []);
});
test("a sliding pitch is marked as a poor match, or left out", () => {
	const x = clip([[400]], { noise: .001, hum: 0 }), a = Math.round(.13 * SR);
	for (let k = 0, p = 0; k < .4 * SR; k++) { p += 2 * Math.PI * (600 + 3000 * k / SR) / SR; x[a + k] += .4 * Math.sin(p); }
	assert.ok(read(x).filter((s) => s.notes.length && s.ms > 100).every((s) => s.match < .9));
});

test("fitting a radio's limits", () => {
	const list = [[1000, 50], [0, 2120], [2000, 50]].map(([hz, ms]) => ({ hz, ms }));
	assert.deepEqual(engine.fitRadio(list, { step: 900, hz: 10 })[0].map((s) => s.ms), [50, 900, 900, 320, 50]);
	assert.equal(engine.fitRadio(list, RADIO).length, 2);
	const long = Array.from({ length: 12 }, (_, i) => ({ hz: 500 + 50 * i, ms: 40 }));
	assert.deepEqual(engine.fitRadio(long, { steps: 5, hz: 10 }).map((p) => p.length), [5, 5, 2]);
	assert.deepEqual(engine.fitRadio([], RADIO), []);
});

test("the WAV file and the post", () => {
	const got = read(clip(POWER_UP)).map((s) => ({ ...s, ms: Math.round(s.ms / 10) * 10 })), x = engine.synth(got, SR), v = new DataView(engine.wav(x, SR));
	assert.equal(x.length, Math.round(3.6 * SR));
	assert.equal(v.getUint32(24, true), SR);
	assert.equal(v.byteLength, 44 + 2 * x.length);
	assert.deepEqual(short(read(x)), short(got));
	const text = engine.post("Test", got, engine.fitRadio(engine.oneNote(got), RADIO), true);
	assert.match(text, /10 steps with sound, 3\.6 seconds/);
	assert.match(text, /392 \+ 784 Hz +200 ms/);
	assert.match(text, /\*\*Part 2\*\*/);
	const as = (f) => engine.post("Test", got, engine.fitRadio(engine.oneNote(got), RADIO), true, f);
	assert.match(as("reddit"), /\n\n {4}262 Hz +200 ms\n {4}392/);
	assert.match(as("forum"), /^\[b\]Test\[\/b\][\s\S]*\[code\]\n262 Hz/);
	assert.match(as("plain"), /\n392 \+ 784 Hz, 200 ms\n/);
	assert.doesNotMatch(as("plain"), /[*`[\]]/);
});

test("steps written as text and read back", () => {
	const read = (t) => engine.fromText(t), flat = (r) => r.steps.map((s) => [s.ms, ...s.notes.map((n) => (n.db ? [n.f, n.db] : n.f))]);
	const text = "392 (-4) + 784 Hz, 200 ms\npause, 80 ms\n1570 Hz, 40 ms";
	assert.deepEqual(flat(read(text)), [[200, [392, -4], 784], [80], [40, 1570]]);
	assert.equal(engine.toText(read(text).steps), text);
	for (const t of ["1570Hz 40ms\n0 Hz 80 ms", "1570/40, 0/80", "- 1570 40\n- 0 80", "1. 1570 Hz: 40 ms\n2. Pause 80", "1570 hz | 40\r\n\r\n0, 80"]) assert.deepEqual(flat(read(t)), [[40, 1570], [80]], t);
	assert.deepEqual(flat(read("1568Hz + 784Hz 40ms")), [[40, 784, 1568]]);
	assert.match(read("1570 Hz, 40 ms\n1570 Hz").error, /^Line 2:/);
	for (const t of ["5 Hz, 40 ms", "30000 Hz, 40 ms", "1000 Hz, 0 ms", "1000 Hz, 20000 ms", "1000 (-90) Hz, 40 ms", "1.2.3 Hz, 40 ms", "1000 Hz, 9000 ms\n".repeat(7)]) assert.ok(read(t).error, t);
	assert.deepEqual(read("").steps, []);
});

test("a shared post becomes the same steps, without its second list", () => {
	const steps = engine.fromText("262 Hz, 200 ms\n392 + 784 Hz, 200 ms\npause, 1000 ms\n1047 + 3141 Hz, 100 ms").steps;
	const parts = engine.fitRadio(engine.oneNote(steps), RADIO);
	for (const f of ["discord", "reddit", "forum", "plain"]) assert.deepEqual(engine.fromText(engine.post("My 2nd tone", steps, parts, true, f)).steps, steps, f);
});

test("a post for hand-written single notes has one list and doesn't claim a recording", () => {
	const steps = engine.fromText("1570 Hz, 40 ms\n1050 Hz, 40 ms").steps, text = engine.post("Mine", steps, engine.fitRadio(engine.oneNote(steps), RADIO), false, "discord", false);
	assert.equal(text.match(/1570/g).length, 1);
	assert.doesNotMatch(text, /record/);
});

test("written tones, made into a sound and analyzed, come back", () => {
	const text = "784 (-3) + 1568 Hz, 40 ms\n523 (-3) + 1046 Hz, 40 ms\npause, 60 ms\n700 Hz, 120 ms\n900 Hz, 120 ms", steps = engine.fromText(text).steps;
	const got = read(engine.synth(steps, SR)).map((s) => ({ ...s, ms: Math.round(s.ms / 10) * 10 }));
	assert.deepEqual(short(got), short(steps));
});
