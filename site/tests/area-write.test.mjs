// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The settings area a write sends (kv.js areaForWrite): every row of the rule table in docs/spec/codeplug-settings.md 7,
// with and without a baseline, and the baseline after a write that didn't finish.

import { test } from "node:test";
import assert from "node:assert/strict";
import { CodeplugImage } from "../static/js/codeplug/image.js";
import { KV_ADDR, KV_SIZE, decodeArea, encodeArea, areaForWrite, settledBase, settingsLost } from "../static/js/codeplug/kv.js";

const sector = (b) => b.slice(KV_ADDR, KV_ADDR + KV_SIZE);
const area = (keys) => {
	const { bytes } = CodeplugImage.blank();
	if (keys) bytes.set(encodeArea(Object.entries(keys).map(([k, v]) => ({ key: Number(k), value: Uint8Array.from(v) }))), KV_ADDR);
	return bytes;
};
const spoiled = (keys, at, v) => { const b = area(keys); b[KV_ADDR + at] = v; return b; };
const bad = (keys) => spoiled(keys, 17, 0xEE), newer = (keys) => spoiled(keys, 4, 2);
const keysOf = (b) => Object.fromEntries(decodeArea(b).entries.map((e) => [e.key, [...e.value]]).sort((x, y) => x[0] - y[0]));
const send = (file, radio, base) => { const out = file.slice(), r = areaForWrite(out, radio, base); return { ...r, keys: keysOf(out), sector: sector(out) }; };
const keys = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [Number(k), v]));

// A system record (channel-modes.md 7.1): type, flags, name, and an identity of the given octets
const sys = (type, id, name = "Sys", flags = 2) => {
	const v = new Uint8Array(28 + id.length + 2).fill(0);
	v.set([type, flags, 0, id.length]);
	v.set(new TextEncoder().encode(name), 12);
	v.set(id, 28);
	return [...v];
};
const entry = (n, x = 0) => [n, 0, 0xFF, 1, x, 0, 0, 0, 0, 0, 0, 0, 0, 0];
const SYS_A = { 0x0100: sys(3, [1, 1]), 0x0200: entry(0, 1), 0x0300: [9], 0x0800: [8], 0x1900: [0, 7] };
const SYS_B = { 0x0100: sys(3, [2, 2]), 0x0200: entry(0, 2) };
const BT = { 0x1E00: [1, 2] }, LATER = { 0x7001: [3] };

test("a radio's newer area, and a damaged or newer one in the file: the radio's own, byte for byte", () => {
	const radio = { 1: [9, 0, 0, 0], ...BT };
	for (const base of [null, area({ 1: [4, 0, 0, 0] })]) {
		for (const [f, r] of [[area({ 1: [5, 0, 0, 0] }), newer(radio)], [bad({ 1: [5, 0, 0, 0] }), area(radio)], [newer({ 1: [5, 0, 0, 0] }), area(radio)]])
			assert.deepEqual(send(f, r, base).sector, sector(r));
	}
});

test("a radio without a valid area takes the file's", () => {
	const f = area({ 1: [5, 0, 0, 0], ...SYS_A });
	for (const r of [area(null), bad({ 1: [9, 0, 0, 0] })]) {
		assert.deepEqual(send(f, r, null).sector, sector(f));
		assert.deepEqual(send(f, r, area({ 1: [4, 0, 0, 0] })).sector, sector(f));
		assert.deepEqual(send(area(null), r, null).sector, sector(r), "none in either");
		assert.deepEqual(send(area(null), r, area({ 1: [4, 0, 0, 0] })).sector, sector(r));
	}
});

test("no baseline: an erased file area leaves the radio's, a valid one sets what the editor shows and nothing else", () => {
	const r = area({ 1: [9, 0, 0, 0], 3: [1], 0x0A02: [1, 0, 0, 0], 0x0A63: [6], ...BT, ...LATER });
	assert.deepEqual(send(area(null), r, null).sector, sector(r));
	const f = area({ 1: [5, 0, 0, 0], 0x0A04: [2, 0], 0x1E01: [7], 0x7002: [7] });
	assert.deepEqual(send(f, r, null).keys, keys({ 1: [5, 0, 0, 0], 0x0A04: [2, 0], 0x0A63: [6], ...BT, ...LATER }));
	assert.deepEqual(send(area({}), r, null).keys, keys({ 0x0A63: [6], ...BT, ...LATER }), "a valid area without keys");
});

test("no baseline: the systems and what belongs to them are the file's as a whole", () => {
	const r = area({ ...SYS_A, 0x0101: sys(1, [4]), 0x0400: [1], 0x1000: [1], 0x1800: [1], 0x1D00: [1], ...BT });
	let s = send(area(SYS_B), r, null);
	assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_B, ...BT }), true]);
	s = send(area(SYS_A), area({ ...SYS_A, ...BT }), null);
	assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_A, ...BT }), false]);
});

test("a baseline: only the keys that differ from it go, and the radio's order and header stay", () => {
	const base = area({ 1: [4, 0, 0, 0], 2: [5, 0, 0, 0], ...LATER });
	const r = area({ ...BT, 1: [4, 0, 0, 0], 2: [6, 0, 0, 0], 5: [1] });
	r.set([1, 2, 3, 4], KV_ADDR + 12);
	assert.deepEqual(send(base, r, base).sector, sector(r), "nothing edited");
	const s = send(area({ 1: [7, 0, 0, 0], 2: [5, 0, 0, 0], 4: [0] }), r, base);
	assert.deepEqual(s.keys, keys({ 1: [7, 0, 0, 0], 2: [6, 0, 0, 0], 4: [0], 5: [1], ...BT }));
	assert.deepEqual([...s.sector.slice(12, 16)], [1, 2, 3, 4]);
});

test("a baseline: an erased file area holds no keys, so the ones the baseline had go", () => {
	const s = send(area(null), area({ 2: [5, 0, 0, 0], ...BT }), area({ 2: [5, 0, 0, 0] }));
	assert.deepEqual(s.keys, keys(BT));
	const last = send(area(null), area({ 2: [5, 0, 0, 0] }), area({ 2: [5, 0, 0, 0] }));
	assert.equal(decodeArea(Uint8Array.from([...new Uint8Array(KV_ADDR).fill(0xFF), ...last.sector])).state, "valid", "the radio keeps its own over an erased one");
	assert.deepEqual(last.keys, {});
});

test("a baseline with the radio's systems: merged key by key, a change made on the radio stays", () => {
	const base = area(SYS_A), r = area({ ...SYS_A, 0x0100: sys(3, [1, 1], "Sys", 0), 0x0400: [4], ...BT });
	const s = send(area({ ...SYS_A, 0x0300: [5], 0x0402: [1] }), r, base);
	assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_A, 0x0100: sys(3, [1, 1], "Sys", 0), 0x0300: [5], 0x0400: [4], 0x0402: [1], ...BT }), false]);
});

test("a baseline without the radio's systems: an edit of the group replaces it, another edit doesn't touch it", () => {
	const later = { 1: [1, 0, 0, 0], 0x0A02: [1, 0, 0, 0] };
	for (const [what, radio, base] of [
		["systems the codeplug never had", SYS_A, {}], ["another identity at the number", SYS_A, SYS_B],
		["another type", { 0x0100: sys(1, [2, 2]), 0x0200: entry(0, 2) }, SYS_B],
		["another name, without an identity", { 0x0100: sys(4, [], "One") }, { 0x0100: sys(4, [], "Two") }],
		["one system more", { ...SYS_B, 0x0105: sys(3, [6]) }, SYS_B],
	]) {
		const r = area({ ...radio, 0x0410: [1], ...BT }), b = area(base);
		let s = send(area({ ...base, ...later }), r, b);
		assert.deepEqual([s.keys, s.replaced], [keys({ ...radio, 0x0410: [1], ...later, ...BT }), false], what);
		s = send(area({ ...base, 0x0401: [2] }), r, b);
		assert.deepEqual([s.keys, s.replaced], [keys({ ...base, 0x0401: [2], ...BT }), true], what);
	}
	// an entry or a traffic key the baseline doesn't have: replaced, and no system is lost by it
	for (const k of [0x0205, 0x1905]) {
		const s = send(area({ ...SYS_B, 0x0401: [2] }), area({ ...SYS_B, [k]: entry(0) }), area(SYS_B));
		assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_B, 0x0401: [2] }), false]);
	}
});

test("what doesn't fit together is refused, with the file's bytes as they were", () => {
	const r = area({ 0x7001: new Array(KV_SIZE - 16 - 4 - 6).fill(1) }), f = area({ 1: [5, 0, 0, 0] }), was = f.slice();
	assert.throws(() => areaForWrite(f, r, area(null)), RangeError);
	assert.throws(() => areaForWrite(f, r, null), RangeError);
	assert.deepEqual(sector(f), sector(was));
});

test("the baseline after a write that didn't finish: the keys it did write, not the radio's own", () => {
	const base = area({ 1: [1, 0, 0, 0], 2: [2, 0, 0, 0], 3: [1] }), tried = area({ 1: [9, 0, 0, 0], 3: [1], 4: [1] });
	assert.deepEqual(keysOf(settledBase(base, tried, area({ 1: [9, 0, 0, 0], 3: [0], 4: [1], ...BT }))), keys({ 1: [9, 0, 0, 0], 3: [1], 4: [1] }));
	assert.deepEqual(sector(settledBase(base, tried, area({ 1: [1, 0, 0, 0], 2: [2, 0, 0, 0], 3: [1] }))), sector(base), "nothing written");
	assert.deepEqual(keysOf(settledBase(area(null), tried, area({ 1: [9, 0, 0, 0], ...BT }))), keys({ 1: [9, 0, 0, 0] }));
});

// --- A radio changed since the page last read or wrote it (held: its area then) ---

const sendHeld = (file, radio, base, held) => { const out = file.slice(), r = areaForWrite(out, radio, base, held); return { ...r, keys: keysOf(out) }; };

test("the radio's area as it was held: the rules above, whatever it has that the baseline doesn't", () => {
	const base = area(SYS_B), r = area({ ...SYS_A, 1: [7, 0, 0, 0], ...BT });
	const s = sendHeld(area({ ...SYS_B, 2: [5, 0, 0, 0] }), r, base, r);
	assert.deepEqual([s.keys, s.replaced, s.changed], [keys({ ...SYS_A, 1: [7, 0, 0, 0], 2: [5, 0, 0, 0], ...BT }), false, false]);
});

test("changed since, the same systems: a system's or channel's key as the codeplug has it, a hidden one as the radio has it", () => {
	const file = area({ ...SYS_A, 0x0401: [1] }), held = area({ ...SYS_A, 0x0401: [1], 0x0301: [1], ...BT });
	const tx = { 0x0100: sys(3, [1, 1], "Sys", 0) };
	let s = sendHeld(file, area({ ...SYS_A, ...tx, 0x0401: [9], 0x0402: [3], 0x0301: [2], 0x1E00: [7] }), file, held);
	assert.deepEqual([s.keys, s.replaced, s.changed], [keys({ ...SYS_A, 0x0401: [1], 0x0301: [2], 0x1E00: [7] }), false, false]);
	s = sendHeld(file, area({ 0x0100: SYS_A[0x0100], 0x0200: SYS_A[0x0200], 0x1900: SYS_A[0x1900] }), file, held);
	assert.deepEqual(s.keys, keys({ ...SYS_A, 0x0401: [1] }), "removed on the radio");
	// a hidden system changed on the radio stays whole
	s = sendHeld(area({}), area({ ...SYS_A, ...tx }), area({}), area(SYS_A));
	assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_A, ...tx }), false]);
});

test("changed since, other systems: the codeplug's as a whole", () => {
	const s = sendHeld(area(SYS_A), area({ ...SYS_B, 0x0401: [1], ...BT }), area(SYS_A), area(SYS_A));
	assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_A, ...BT }), true]);
});

test("changed since, a single setting: the radio's stays and is reported, unless it was edited or is the same", () => {
	const base = area({ 1: [1, 0, 0, 0], 0x0A02: [1, 0, 0, 0] }), r = area({ 1: [2, 0, 0, 0], 0x0A02: [2, 0, 0, 0] });
	let s = sendHeld(base, r, base, base);
	assert.deepEqual([s.keys, s.changed], [keysOf(r), true]);
	s = sendHeld(area({ 1: [3, 0, 0, 0], 0x0A02: [2, 0, 0, 0] }), r, base, base);
	assert.deepEqual([s.keys, s.changed], [keys({ 1: [3, 0, 0, 0], 0x0A02: [2, 0, 0, 0] }), false]);
	s = sendHeld(base, area({ ...keysOf(base), ...BT }), base, base);
	assert.equal(s.changed, false, "a key the editor doesn't show");
});

test("no valid area on the radio: unknown keys go only back to the radio that held them", () => {
	const f = area({ 1: [5, 0, 0, 0], ...BT, ...LATER });
	let s = sendHeld(f, area(null), null, null);
	assert.deepEqual([s.keys, s.left], [keys({ 1: [5, 0, 0, 0] }), true]);
	s = sendHeld(f, area(null), area({ 1: [4, 0, 0, 0] }), null);
	assert.deepEqual([s.keys, s.left], [keysOf(f), false]);
	s = sendHeld(f, area(null), f, f);
	assert.deepEqual([s.keys, s.left], [keysOf(f), false], "reset since: it gets its own back");
	s = sendHeld(f, area(null), f, area({ 1: [5, 0, 0, 0], 0x1E00: [8, 8], 0x7009: [1] }));
	assert.deepEqual([s.keys, s.left], [keys({ 1: [5, 0, 0, 0] }), true], "neither another value nor one the codeplug doesn't have");
});

test("a newer area on the radio is reported when the codeplug has settings", () => {
	assert.equal(send(area({ 1: [5, 0, 0, 0] }), newer({}), null).blocked, true);
	assert.equal(send(area({}), newer({}), null).blocked, false);
	assert.equal(send(area(null), newer({}), null).blocked, false);
	assert.equal(send(area({ 1: [5, 0, 0, 0] }), area({}), null).blocked, false);
});

test("what a write replaces or removes of the radio's settings", () => {
	const r = area({ 1: [5, 0, 0, 0], ...SYS_A, 0x0401: [1], ...BT });
	for (const [want, systems, lost] of [
		[r, true, false], [area({ 1: [5, 0, 0, 0], ...SYS_A, 0x0401: [1], 2: [1, 0, 0, 0] }), true, false], [area({ ...SYS_A }), true, true],
		[area({ 1: [6, 0, 0, 0], ...SYS_A }), true, true], [area({ 1: [5, 0, 0, 0] }), true, true], [area({ 1: [5, 0, 0, 0] }), false, false],
	]) assert.equal(settingsLost(r, want, systems), lost);
	assert.equal(settingsLost(area(null), area({}), true), false);
});

test("a write cut short left no valid area: the radio's own as it was held before", () => {
	const held = area({ 1: [5, 0, 0, 0], ...SYS_A, ...BT }), base = area({}), file = area({ 2: [7, 0, 0, 0] });
	for (const gone of [area(null), bad({ 1: [5, 0, 0, 0] })]) {
		const out = file.slice(), s = areaForWrite(out, gone, base, held, held);
		assert.deepEqual([keysOf(out), s.changed, s.replaced], [keys({ 1: [5, 0, 0, 0], ...SYS_A, ...BT, 2: [7, 0, 0, 0] }), false, false]);
		const first = file.slice();
		areaForWrite(first, gone, null, held, held);
		assert.deepEqual(keysOf(first), keys({ ...BT, 2: [7, 0, 0, 0] }), "no baseline");
	}
	const kept = area({ 1: [5, 0, 0, 0] });
	assert.deepEqual(keysOf(settledBase(kept, area({}), area(null))), keysOf(kept), "nothing was written there");
});

test("changed since, a codeplug and a baseline without an area: the radio's systems stay", () => {
	const s = sendHeld(area(null), area({ ...SYS_A, 0x0402: [3] }), area(null), area(SYS_B));
	assert.deepEqual([s.keys, s.replaced], [keys({ ...SYS_A, 0x0402: [3] }), false]);
});

test("changed since, a codeplug and a baseline without any systems: the radio's stay, whatever else is set", () => {
	const s = sendHeld(area({ 1: [5, 0, 0, 0] }), area({ ...SYS_A, 0x0401: [1] }), area(null), area(SYS_B));
	assert.deepEqual([s.keys, s.replaced], [keys({ 1: [5, 0, 0, 0], ...SYS_A, 0x0401: [1] }), false]);
});

test("no baseline, both areas valid: keys the editor doesn't know that don't go are reported", () => {
	const f = area({ 1: [5, 0, 0, 0], ...BT });
	assert.equal(send(f, area({ 1: [4, 0, 0, 0] }), null).left, true);
	assert.equal(send(f, area({ 0x1E00: [9] }), null).left, true, "another value");
	assert.equal(send(f, area(BT), null).left, false, "the radio has it");
	assert.equal(send(f, area({ 1: [4, 0, 0, 0] }), f).left, false, "said when it was first written");
});

test("a key the editor doesn't know is never copied over a radio's or removed from it, whatever the baseline says", () => {
	const r = area({ 1: [4, 0, 0, 0], 0x7001: [1] }), base = area({ 0x7001: [1] });
	assert.deepEqual(send(area({ 0x7001: [9], 0x7002: [2], 2: [5, 0, 0, 0] }), r, base).keys, keys({ 1: [4, 0, 0, 0], 2: [5, 0, 0, 0], 0x7001: [1] }));
	assert.deepEqual(send(area(null), r, base).keys, keysOf(r));
	assert.deepEqual(send(area({ 0x7001: [9] }), r, base).sector, sector(r));
});

test("records of a system changed on the radio that go are reported", () => {
	const base = area(SYS_A), r = area({ ...SYS_A, 0x0300: [7], 0x0900: [1] });
	assert.equal(sendHeld(base, r, base, base).undone, true);
	assert.equal(sendHeld(base, area({ ...SYS_A, 0x1901: [0, 1] }), base, base).undone, true, "a traffic key added");
	assert.equal(sendHeld(base, base, base, base).undone, false);
	assert.equal(sendHeld(area({ ...SYS_A, 0x0300: [8] }), base, base, base).undone, false, "the user's own edit");
	assert.equal(sendHeld(base, area({ ...SYS_B }), base, base).undone, false, "said as replaced systems");
});

test("records of a system removed on the radio that come back are reported", () => {
	const base = area({ ...SYS_A, 0x0401: [1], 1: [4, 0, 0, 0] });
	assert.equal(sendHeld(base, area({ ...SYS_A, 1: [4, 0, 0, 0] }), base, base).undone, true, "a channel tag");
	assert.equal(sendHeld(base, area({ 1: [4, 0, 0, 0] }), base, base).undone, true, "the system");
	assert.equal(sendHeld(area({ ...SYS_A, 1: [4, 0, 0, 0] }), area({ ...SYS_A, 1: [4, 0, 0, 0] }), base, base).undone, false, "gone from the codeplug too");
	assert.equal(sendHeld(base, area({ ...SYS_A, 0x0401: [1] }), base, base).undone, false, "a single setting stays removed");
});
