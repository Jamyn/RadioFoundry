// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Writing one codeplug more than once, and to more than one radio: what the radio holds that the codeplug doesn't show
// stays, and what was deleted in the editor goes (docs/spec/codeplug-settings.md 7). The whole page against the
// firmware's own code (editorpage.mjs), over the CPS and the fast protocol.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, addSystem, both, pageTest, sameBytes } from "./editorpage.mjs";
import { decodeArea, getValue, KV_ADDR, KV_SIZE } from "../static/js/codeplug/kv.js";
import { parseFrames } from "../static/js/flasher/link.js";
import { decode, newChannel } from "../static/js/codeplug/model.js";
import { exportTable } from "../static/js/codeplug/csv.js";
import { exportQdmr } from "../static/js/codeplug/qdmr.js";
import { decodeEntryRecord } from "../static/js/codeplug/channelmodes.js";

const val = async (r, key) => { const v = getValue((await r.area()).entries, key); return v && [...v]; };
const op = (d) => (d[0] === 0xA5 ? parseFrames(d)[0]?.payload[0] : null);
const names = async (r) => (await r.model()).channels.map((c) => c.name);

// What the radio's own menus and pairings left in its settings area: server IDs, tones, a unit ID, Bluetooth, and a
// key of a later firmware
const OWN = { 1: 4001, 2: 4002, 3: [0], 4: [1], 0x0A02: [0x21, 0x03, 0, 0], 0x1E00: [1, 2, 3, 4], 0x7001: [9, 8] };
const intact = async (r, keys = OWN) => {
	for (const [k, v] of Object.entries(keys)) assert.deepEqual((await val(r, Number(k)))?.slice(0, 3), typeof v === "number" ? [v & 0xFF, v >> 8, 0] : v.slice(0, 3), `key 0x${Number(k).toString(16)}`);
};

const starts = {
	"New and a channel": async (p) => {
		await p.create();
		p.edit((m) => m.channels.push(newChannel({ name: "Made 1", rxHz: 446006250, txHz: 446006250 })));
	},
	"a CSV import": async (p) => {
		await p.create();
		await p.open("channels.csv", exportTable(decode(codeplug("Made")), "channels"));
	},
	"a qdmr YAML import": async (p) => {
		await p.create();
		await p.open("made.yaml", exportQdmr(decode(codeplug("Made"))).text);
	},
};
for (const [what, start] of Object.entries(starts)) {
	both(`${what}, written three times, leaves the radio's own settings`, async (fast) => {
		const r = new SimRadio({ image: codeplug("Radio", { keys: OWN }), fast });
		const p = await openEditor(r);
		await start(p);
		assert.match(await p.write(), /now holds this codeplug/);
		await intact(r);
		const sent = r.written.length;
		await p.write();
		assert.equal(r.written.length, sent, "the same codeplug again: nothing to send");
		await intact(r);
		p.rename(0, "Changed");
		assert.match(await p.write(), /now holds this codeplug/);
		await intact(r);
		assert.equal((await names(r))[0], "Changed");
	});
}

both("the page says what it kept and doesn't show, and only then", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: OWN }), fast }), bare = new SimRadio({ image: codeplug("Bare"), fast, uid: 0x22 });
	const p = await openEditor(r);
	await starts["New and a channel"](p);
	assert.match(await p.write(), /Read from Radio/);
	p.cable.plug(bare);
	const said = await p.write();
	assert.match(said, /now holds this codeplug/);
	assert.doesNotMatch(said, /Read from Radio/);
	// read: everything the radio holds shows, so nothing is kept unseen
	p.cable.plug(r);
	await p.read();
	p.rename(0, "Seen");
	assert.doesNotMatch(await p.write(), /Read from Radio/);
	await intact(r);
});

both("one codeplug into three radios: each keeps its own, none gets another's", async (fast) => {
	const a = new SimRadio({ image: codeplug("A", { keys: { 1: 100, 0x1E00: [0xA, 0xA, 0xA], 0x7001: [0xA] } }), fast, uid: 0x11 });
	const b = new SimRadio({ image: codeplug("B", { keys: { 1: 200, 0x1E00: [0xB, 0xB, 0xB], 0x7002: [0xB] } }), fast, uid: 0x22 });
	const c = new SimRadio({ image: codeplug("C"), fast, uid: 0x33 });
	const p = await openEditor(a);
	await p.read();
	p.rename(0, "Shared");
	for (const round of [1, 2]) {
		for (const r of [a, b, c]) {
			p.cable.plug(r);
			await p.write();
			assert.equal((await names(r))[0], "Shared", `round ${round}`);
		}
		p.rename(1, `Round ${round}`);
		for (const r of [c, a, b]) {
			p.cable.plug(r);
			await p.write();
		}
	}
	assert.deepEqual([await val(a, 0x1E00), await val(a, 0x7001), await val(a, 0x7002)], [[10, 10, 10], [10], null]);
	assert.deepEqual([await val(b, 0x1E00), await val(b, 0x7001), await val(b, 0x7002)], [[11, 11, 11], null, [11]]);
	assert.deepEqual((await val(a, 1)).slice(0, 2), [100, 0]);
	assert.deepEqual((await val(b, 1)).slice(0, 2), [100, 0], "a setting the codeplug shows is the codeplug's");
	assert.equal((await names(b))[1], "Round 2");
});

both("a setting deleted in the editor goes from the radio, the last key too", async (fast) => {
	const r = new SimRadio({ image: codeplug("A", { keys: { 1: 100, 2: 5, 0x7001: [1] } }), fast });
	const p = await openEditor(r);
	await p.read();
	p.edit((m) => (m.general.arsServer = null));
	await p.write();
	assert.deepEqual([await val(r, 1), await val(r, 0x7001)], [null, [1]]);
	assert.deepEqual((await val(r, 2))[0], 5);
	// the only key this codeplug ever had: added, written, undone, written
	const bare = new SimRadio({ image: codeplug("Bare", { keys: { 0x7001: [7] } }), fast, uid: 0x44 });
	p.cable.plug(bare);
	await p.create();
	p.edit((m) => (m.general.ipGateway = 77));
	await p.write();
	assert.equal((await val(bare, 2))[0], 77);
	p.undo();
	await p.write();
	assert.deepEqual([await val(bare, 2), await val(bare, 0x7001)], [null, [7]]);
});

both("an opened codeplug with settings of its own, written twice", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: OWN }), fast });
	const p = await openEditor(r);
	await p.open("file.bin", codeplug("File", { keys: { 1: 55, 0x7003: [3] } }));
	await p.write();
	await intact(r, { 0x1E00: OWN[0x1E00], 0x7001: OWN[0x7001] });
	assert.equal((await val(r, 1))[0], 55);
	assert.equal(await val(r, 0x7003), null, "a key the editor can't show isn't copied into a radio");
	p.rename(0, "Again");
	await p.write();
	await intact(r, { 1: 55, 0x1E00: OWN[0x1E00], 0x7001: OWN[0x7001] });
	assert.equal(await val(r, 2), null, "the codeplug has no gateway");
});

both("a damaged or newer settings area, on either side", async (fast) => {
	const broken = (img) => { img.bytes[KV_ADDR + 20] ^= 0xFF; return img; };
	const newer = (img) => { img.bytes[KV_ADDR + 4] = 9; return img; };
	const sector = async (r) => (await r.image()).bytes.slice(KV_ADDR, KV_ADDR + KV_SIZE);
	for (const make of [broken, newer]) {
		// the file's: the radio's own stays, twice
		const r = new SimRadio({ image: codeplug("Radio", { keys: OWN }), fast });
		const p = await openEditor(r);
		await p.open("file.bin", make(codeplug("File", { keys: { 1: 55 } })));
		for (const name of ["One", "Two"]) {
			p.rename(0, name);
			await p.write();
			await intact(r);
		}
		assert.equal((await names(r))[0], "Two");
	}
	const later = newer(codeplug("Radio", { keys: OWN })), r = new SimRadio({ image: later, fast });
	const p = await openEditor(r);
	await p.open("file.bin", codeplug("File", { keys: { 1: 55 } }));
	for (const name of ["One", "Two"]) {
		p.rename(0, name);
		await p.write();
		sameBytes(await sector(r), later.bytes.slice(KV_ADDR, KV_ADDR + KV_SIZE), "a later version's area stays as it is");
	}
	const bad = new SimRadio({ image: broken(codeplug("Radio", { keys: OWN })), fast, uid: 0x22 });
	p.cable.plug(bad);
	await p.write();
	assert.equal((await val(bad, 1))[0], 55, "a damaged area is replaced by the codeplug's");
});

both("Keep this radio's IDs, then a write without it: the unit IDs follow the box", async (fast) => {
	const unit = (n) => (m) => { m.modeSettings[2].unitId = n; };
	const a = new SimRadio({ image: codeplug("A", { make: unit(1111), id: 9990001 }), fast, uid: 0x11 });
	const b = new SimRadio({ image: codeplug("B", { make: unit(3333), id: 9990002 }), fast, uid: 0x22 });
	const p = await openEditor(a);
	await p.read();
	p.cable.plug(b);
	p.keep(true);
	await p.write();
	assert.deepEqual([(await b.model()).modeSettings[2].unitId, (await b.model()).general.dmrId], [3333, 9990002]);
	p.keep(false);
	await p.write();
	assert.deepEqual([(await b.model()).modeSettings[2].unitId, (await b.model()).general.dmrId], [1111, 9990001]);
});

both("a system added to a codeplug doesn't pick up what belongs to a system the radio had", async (fast) => {
	const old = codeplug("Radio", { make: (m) => {
		addSystem(m, "Old one", { hz: 442000000, channel: m.channels[0] });
		addSystem(m, "Old two", { sysid: 0x111, hz: 443000000 });
	}, keys: { 0x0300: new Array(20).fill(5), 0x0800: [1, 1], 0x1900: [0, 1, 2, 3, 4, 5, 6, 7], 0x1E00: [4, 4] } });
	const r = new SimRadio({ image: old, fast });
	const p = await openEditor(r);
	await starts["New and a channel"](p);
	await p.write();
	assert.deepEqual((await r.model()).systems.map((s) => s.name), ["Old one", "Old two"], "not touched by a codeplug without systems");
	p.edit((m) => addSystem(m, "Mine", { sysid: 0x2BB, hz: 441000000, channel: m.channels[0] }));
	assert.match(await p.plan(), /systems/i, "said before the write");
	await p.confirm();
	const m = await r.model();
	assert.deepEqual(m.systems.map((s) => [s.name, s.entries.map((e) => e.rxHz), s.secret]), [["Mine", [441000000], null]]);
	const keys = (await r.area()).entries;
	assert.deepEqual(keys.filter((e) => e.key >= 0x0200 && e.key < 0x0300).map((e) => decodeEntryRecord(e.value).system), [0]);
	assert.deepEqual(keys.filter((e) => [0x0300, 0x0800, 0x1900].includes(e.key)), []);
	assert.deepEqual(keys.filter((e) => e.key >= 0x0400 && e.key < 0x0800).map((e) => e.key), [0x0400]);
	assert.deepEqual(await val(r, 0x1E00), [4, 4]);
	// the radio's systems are the codeplug's now: later edits merge again
	await r.menu({ 1: 321 });
	await p.cable.replug(r);
	p.edit((x) => (x.systems[0].tx = !x.systems[0].tx));
	assert.doesNotMatch(await p.plan(), /systems/i);
	await p.confirm();
	assert.deepEqual((await val(r, 1)).slice(0, 2), [65, 1]);
});

both("a write that is cancelled, fails or is cut short, then a reconnect", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: { ...OWN, 5: [1] } }), fast });
	const p = await openEditor(r);
	await starts["New and a channel"](p);
	await p.write();
	p.edit((m) => { m.general.batteryTone = false; m.channels[0].name = "Second"; });
	await p.plan();
	p.cancel();
	assert.equal((await names(r))[0], "Made 1");
	// cut at the first write request, then after a few
	for (const after of [1, 4]) {
		let n = 0;
		p.cable.before = (d) => { if (SimRadio.writes(d) && ++n === after) p.cable.unplug(); };
		await p.plan();
		assert.doesNotMatch(await p.confirm(), /now holds this codeplug/);
		assert.equal(p.S.dirty, true);
		p.cable.before = null;
		await p.cable.replug(r);
	}
	await p.write();
	assert.equal((await names(r))[0], "Second");
	assert.deepEqual(await val(r, 5), [0]);
	await intact(r);
});

both("a radio that doesn't give its chip UID keeps its settings through a second write", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: OWN }), fast, uid: null });
	const p = await openEditor(r);
	await starts["New and a channel"](p);
	p.edit((m) => (m.general.ipGateway = 77));
	await p.write();
	await intact(r, { 0x1E00: OWN[0x1E00], 0x7001: OWN[0x7001] });
	p.undo();
	await p.write();
	assert.equal(await val(r, 2), null, "the same radio still: a removed key goes");
	await intact(r, { 0x1E00: OWN[0x1E00], 0x7001: OWN[0x7001] });
	// another one on the cable: no baseline of the first applies
	const b = new SimRadio({ image: codeplug("Other", { keys: { 2: 99, 0x1E00: [7, 7, 7] } }), fast, uid: null });
	p.cable.plug(b);
	await p.write();
	assert.deepEqual([(await val(b, 2))[0], await val(b, 0x1E00)], [99, [7, 7, 7]]);
	assert.equal((await names(b))[0], "Made 1");
});

pageTest("a write doesn't bring the radio's own settings into the codeplug or its file", async () => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: OWN }) });
	const p = await openEditor(r);
	await starts["New and a channel"](p);
	await p.write();
	assert.equal(p.model.general.arsServer, null);
	p.press("Codeplug File (.bin)");
	assert.equal(decodeArea((await p.savedImage()).bytes).entries.length, 0);
});

pageTest("a file opened while a stopped write is still being checked isn't taken for the one written", async () => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: { 0x7001: [1] } }) });
	const p = await openEditor(r);
	await p.open("one.bin", codeplug("One", { keys: { 1: 11 } }));
	await p.plan();
	let hold, held = new Promise((ok) => { hold = ok; }), wrote = false, reached;
	const checking = new Promise((ok) => { reached = ok; });
	p.cable.before = async (d) => {
		if (SimRadio.writes(d)) wrote = op(d) === 7 || wrote;
		else if (wrote && d[0] === 0xA5 && op(d) === 1) { reached(); await held; }
	};
	p.answer("Write to Radio");
	await checking;
	p.answer("Stop");
	await p.open("two.bin", codeplug("Two", { keys: { 2: 22 } }));
	p.rename(0, "Edited");
	hold();
	p.cable.before = null;
	await new Promise((ok) => setTimeout(ok, 300));
	assert.equal(p.S.dirty, true, "the file opened since isn't saved anywhere");
	await p.write();
	assert.equal((await names(r))[0], "Edited");
	assert.deepEqual([await val(r, 1), (await val(r, 2))[0], await val(r, 0x7001)], [null, 22, [1]]);
});
