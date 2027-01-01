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

// Made up for these tests: chords with harmonics, a long pause, short beeps, and quick octave pairs
const CHIME = [[180, [340, -19]], [220, [1000, -6], [500, -10]], [200, [580, -3], [870, -8], [290, -13]],
	[150, [450, 0], [900, -9], [1350, -6], [1800, -4]], [1900], [100, [1230, -8], [2900, -12]], [80], [80, [1230, -8]], [80, [2900, -12]], [200],
	[60, [1740, -5]], [60, [1500, -6]], [60, [1230, -8]]];
const PAIRS = [[40, [600, -3], [1200, 0]], [40, [810, -3], [1620, 0]], [40, [690, -3], [1380, 0]], [40, [810, -3], [1620, 0]]];

test("a chime with several notes per step, a long pause and short beeps", () => {
	const got = check(CHIME);
	got.forEach((s) => s.notes.length && assert.ok(s.match > .95, `match ${s.match}`));
	assert.ok(Math.abs(got[1].notes[0].db + 10) < 1.5);
	const parts = engine.fitRadio(engine.oneNote(got), RADIO);
	assert.deepEqual(parts.map((p) => p.map((s) => [s.hz, s.ms])), [[[680, 180], [1000, 220], [580, 200], [900, 150]],
		[[1230, 100], [0, 80], [1230, 80], [2900, 80], [0, 200], [1740, 60], [1500, 60], [1230, 60]]]);
});

test("40 ms steps with an octave pair", () => {
	const got = check(PAIRS);
	assert.deepEqual(engine.fitRadio(engine.oneNote(got), RADIO)[0].map((s) => s.hz), [600, 810, 690, 810]);
	assert.deepEqual(engine.fitRadio(engine.oneNote(got, { pick: "high" }), RADIO)[0].map((s) => s.hz), [1200, 1620, 1380, 1620]);
});

test("a clip cut tight around its tones", () => check(PAIRS, { lead: 0, hum: 0 }));
test("a single beep", () => check([[50, [1600, 0]]]));
test("the same beep twice", () => check([[50, [1600, 0]], [30], [50, [1600, 0]]]));
test("dual tone dialing", () => check([[100, [697, 0], [1209, 0]], [50], [100, [941, 0], [1477, 0]]]));
test("neighboring notes a semitone apart", () => check([[120, [520, 0]], [120, [551, 0]], [120, [584, 0]]]));
test("a long steady tone stays one step", () => check([[3000, [1000, 0]]]));
test("faint leftovers after the tones are not steps", () => {
	const got = read(clip([...PAIRS, [20, [480, -48], [683, -41], [1332, -34]]], { lead: 0, hum: 0, noise: 0 }));
	assert.deepEqual(short(got), [[40, 600, 1200], [40, 810, 1620], [40, 690, 1380], [40, 810, 1620]]);
});
const BEEPS = (...after) => clip([[100, [1030, 0]], ...after, [80, [1030, 0]]], { hum: 0, noise: 0 });
test("a faint leftover just after a tone doesn't take the tone's end", () =>
	assert.deepEqual(short(read(BEEPS([10], [22, [3000, -32]], [58]))), [[100, 1030], [90], [80, 1030]]));
test("a tone's ringing is part of the pause after it", () =>
	assert.deepEqual(short(read(BEEPS([18, [1045, -18], [3110, -19]], [62]))), [[100, 1030], [80], [80, 1030]]));
test("a room's echo adds no notes and no steps", () => {
	const dry = clip([[300], ...PAIRS, [80], [80, [1030, 0]], [400]], { hum: 0, noise: 0 }), x = Float32Array.from(dry), taps = [];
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
	const got = read(clip(CHIME)).map((s) => ({ ...s, ms: Math.round(s.ms / 10) * 10 })), x = engine.synth(got, SR), v = new DataView(engine.wav(x, SR));
	assert.equal(x.length, Math.round(3.37 * SR));
	assert.equal(v.getUint32(24, true), SR);
	assert.equal(v.byteLength, 44 + 2 * x.length);
	assert.deepEqual(short(read(x)), short(got));
	const text = engine.post("Test", got, engine.fitRadio(engine.oneNote(got), RADIO), true);
	assert.match(text, /10 steps with sound, 3\.37 seconds/);
	assert.match(text, /500 \+ 1000 Hz +220 ms/);
	assert.match(text, /\*\*Part 2\*\*/);
	const as = (f) => engine.post("Test", got, engine.fitRadio(engine.oneNote(got), RADIO), true, f);
	assert.match(as("reddit"), /\n\n {4}340 Hz +180 ms\n {4}500/);
	assert.match(as("forum"), /^\[b\]Test\[\/b\][\s\S]*\[code\]\n340 Hz/);
	assert.match(as("plain"), /\n500 \+ 1000 Hz, 220 ms\n/);
	assert.doesNotMatch(as("plain"), /[*`[\]]/);
});

test("steps written as text and read back", () => {
	const read = (t) => engine.fromText(t), flat = (r) => r.steps.map((s) => [s.ms, ...s.notes.map((n) => (n.db ? [n.f, n.db] : n.f))]);
	const text = "410 (-4) + 900 Hz, 200 ms\npause, 80 ms\n1470 Hz, 40 ms";
	assert.deepEqual(flat(read(text)), [[200, [410, -4], 900], [80], [40, 1470]]);
	assert.equal(engine.toText(read(text).steps), text);
	for (const t of ["1470Hz 40ms\n0 Hz 80 ms", "1470/40, 0/80", "- 1470 40\n- 0 80", "1. 1470 Hz: 40 ms\n2. Pause 80", "1470 hz | 40\r\n\r\n0, 80"]) assert.deepEqual(flat(read(t)), [[40, 1470], [80]], t);
	assert.deepEqual(flat(read("1200Hz + 600Hz 40ms")), [[40, 600, 1200]]);
	assert.match(read("1470 Hz, 40 ms\n1470 Hz").error, /^Line 2:/);
	for (const t of ["5 Hz, 40 ms", "30000 Hz, 40 ms", "1000 Hz, 0 ms", "1000 Hz, 20000 ms", "1000 (-90) Hz, 40 ms", "1.2.3 Hz, 40 ms", "1000 Hz, 9000 ms\n".repeat(7)]) assert.ok(read(t).error, t);
	assert.deepEqual(read("").steps, []);
});

test("a shared post becomes the same steps, without its second list", () => {
	const steps = engine.fromText("290 Hz, 180 ms\n500 + 1000 Hz, 220 ms\npause, 1000 ms\n1230 + 2900 Hz, 100 ms").steps;
	const parts = engine.fitRadio(engine.oneNote(steps), RADIO);
	for (const f of ["discord", "reddit", "forum", "plain"]) assert.deepEqual(engine.fromText(engine.post("My 2nd tone", steps, parts, true, f)).steps, steps, f);
});

test("a post for hand-written single notes has one list and doesn't claim a recording", () => {
	const steps = engine.fromText("1470 Hz, 40 ms\n1130 Hz, 40 ms").steps, text = engine.post("Mine", steps, engine.fitRadio(engine.oneNote(steps), RADIO), false, "discord", false);
	assert.equal(text.match(/1470/g).length, 1);
	assert.doesNotMatch(text, /record/);
});

test("written tones, made into a sound and analyzed, come back", () => {
	const text = "600 (-3) + 1200 Hz, 40 ms\n810 (-3) + 1620 Hz, 40 ms\npause, 60 ms\n700 Hz, 120 ms\n900 Hz, 120 ms", steps = engine.fromText(text).steps;
	const got = read(engine.synth(steps, SR)).map((s) => ({ ...s, ms: Math.round(s.ms / 10) * 10 }));
	assert.deepEqual(short(got), short(steps));
});

test("a link holds the steps and the name, and survives a chat app", () => {
	const steps = engine.fromText("410 (-4) + 900 Hz, 200 ms\npause, 80 ms\n1470 Hz, 40 ms").steps, name = "Bob's (new) *tone*_1~ | 50% [a] é";
	const hash = engine.toLink(steps, name);
	assert.match(hash, /^#t=410-4a900x200\.0x80\.1470x40&n=[\w.%-]+$/);
	assert.doesNotMatch(hash, /[_*~()'|[\]]/);
	assert.deepEqual(engine.fromLink(hash), { steps, name });
	assert.deepEqual(engine.fromLink(hash.split("&")[0]), { steps, name: "" });
	const many = read(clip(CHIME)).map((s) => ({ ms: Math.round(s.ms / 10) * 10, notes: s.notes.map((n) => ({ f: Math.round(n.f), db: Math.round(n.db) })) }));
	assert.deepEqual(engine.fromLink(engine.toLink(many, "x")).steps.map((s) => [s.ms, ...s.notes.map((n) => [n.f, n.db + 0])]), many.map((s) => [s.ms, ...s.notes.map((n) => [n.f, n.db + 0])]));
});

test("a damaged link is refused, and none is made for steps that it couldn't bring back", () => {
	for (const h of ["#t=", "#t=&n=x", "#t=1000", "#t=1000x", "#t=1000x40.", "#t=1000x40.zz", "#t=1000x40 hello", "#t=5x40", "#t=1000x0", "#t=1000x20000", "#t=1000-90x40", "#t=1000a0x40", "#t=<b>x40",
		"#t=1000x9000" + ".1000x9000".repeat(6), "#t=1000x1" + ".1000x1".repeat(9000)]) assert.ok(engine.fromLink(h).error, h.slice(0, 40));
	assert.equal(engine.fromLink("#t=1000x40&n=%E0%A4%A").steps.length, 1);
	assert.equal(engine.fromLink("#t=1000x40&n=a%0A%00b" + "c".repeat(500)).name.length, 80);
	assert.equal(engine.toLink([], "x"), "");
	assert.equal(engine.toLink(Array.from({ length: 7 }, () => ({ ms: 9000, notes: [{ f: 1000, db: 0 }] })), "x"), "");
});

test("a post with a link still reads back as the same steps", () => {
	const url = "https://example.org/tones/#t=1000x40&n=a%28b%29";
	for (const [text, lists] of [["290 Hz, 180 ms\n500 + 1000 Hz, 220 ms", 2], ["1470 Hz, 40 ms\n1130 Hz, 40 ms", 1]]) {
		const steps = engine.fromText(text).steps, parts = engine.fitRadio(engine.oneNote(steps), RADIO);
		for (const f of ["discord", "reddit", "forum", "plain"]) {
			const post = engine.post("Mine", steps, parts, false, f, false, url);
			assert.deepEqual(engine.fromText(post).steps, steps, f);
			assert.equal(post.split(url).length, 2, f);
			assert.equal(/one note per step/.test(post), lists === 2, f);
		}
	}
});

test("the page's examples fit a RadioFoundry tone without a change, and each lasts a quarter of a second in steps of 30 ms or more", () => {
	const examples = [...html.matchAll(/data-tones="([^"]+)"/g)].map((m) => engine.fromLink(m[1].replace(/&amp;/g, "&")));
	assert.equal(examples.length, 22);
	assert.equal(new Set(examples.map((e) => e.name)).size, 22);
	for (const { steps, name, error } of examples) {
		assert.ok(!error && name, error);
		assert.equal(steps.reduce((n, s) => n + s.ms, 0), 250, name);
		// The radio changes an FM tone's step every 25 ms at most (RADIO_POLL_MS): a shorter one can be skipped
		assert.ok(steps.every((s) => s.ms >= 30), name);
		const list = engine.oneNote(steps, { octave: 0 }), parts = engine.fitRadio(list, RADIO);
		assert.ok(steps.every((s) => s.notes.every((n) => n.f <= 3400)));
		assert.deepEqual(parts, [list], name);
	}
});

test("clicks and bumps in the room around a beep are not steps, but a quiet long note and a quiet rest of a chord are", () => {
	// measured with a phone beside a radio: the two tones, and what the room added
	const room = "#t=167-24a360-38x10.0x120.800x150.0x100.600-4x200.0x110.183-29a369-38a1298-47x10.0x40.176-26a437-43x20.0x50.157-28a1236-46x20.0x310.194-24a387-42x10.193-28a365-39a545-46a680-47a1270-44x10.0x980.176-28a243-38a310-41a389-45a474-47x30";
	const steps = [{ ms: 300, notes: [] }, ...engine.fromLink(room).steps, { ms: 300, notes: [] }];
	const got = engine.analyze(Float32Array.from(engine.synth(steps, SR), (v) => v + .0005 * rnd()), SR);
	assert.deepEqual(short(got.steps), [[150, 800], [100], [200, 600]]);
	assert.ok(got.left >= 3);
	const bump = [{ ms: 300, notes: [] }, ...engine.fromLink("#t=156-27x40.0x700.800a2400-14x150.0x100.600-4a1800-17a3000-24x200").steps, { ms: 300, notes: [] }];
	assert.deepEqual(short(read(Float32Array.from(engine.synth(bump, SR), (v) => v + .0005 * rnd()))).map((v) => v.slice(0, 2)), [[150, 800], [100], [200, 600]]);
	check([[150, [800, 0]], [100], [150, [500, -24]]], { hum: 0, noise: .001 });
	check([[20, [800, 0]], [100], [20, [500, -12]], [50], [20, [900, -15]]], { hum: 0, noise: .001 });
	// the setting for quiet notes holds for whole steps too
	const quiet = clip([[150, [800, 0]], [100], [150, [500, -24]]], { hum: 0, noise: .001 });
	assert.deepEqual(short(read(quiet, { rel: -10 })), [[150, 800]]);
});
