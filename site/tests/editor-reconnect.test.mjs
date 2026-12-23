// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// A radio changed somewhere else since the page last read or wrote it (its menus, another program), met again after a
// reconnect or a swap and back: the page never says that it holds a codeplug it doesn't. The whole page against the
// firmware's own code (editorpage.mjs), over the CPS and the fast protocol.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, addSystem, both } from "./editorpage.mjs";
import { setKind } from "../static/js/codeplug/channelmodes.js";
import { decode, encode } from "../static/js/codeplug/model.js";
import * as iddb from "../static/js/codeplug/iddb.js";
import { decodeArea, getValue, KV_ADDR, KV_SIZE } from "../static/js/codeplug/kv.js";

const CHANGED = /changed on the radio since/, KEPT = /differ from this codeplug/;
const key = async (r, k) => { const v = getValue((await r.area()).entries, k); return v && [...v]; };
const trunked = (keys = {}) => codeplug("Trunk", { make: (m) => {
	addSystem(m, "County", { channel: m.channels[0] }).tx = false;
	setKind(m, m.channels[1], 2);
	m.channels[1].params.rxNac = 0x293;
}, keys: { 1: 100, 0x7001: [1], ...keys } });

// The radio's memory as another program leaves it: its own codeplug with fn's changes
async function elsewhere(r, fn) {
	const m = decode(await r.image());
	fn(m);
	await r.replace(encode(m));
}
const back = {
	"a reconnect": (p, r) => p.cable.replug(r),
	"a swap and back": async (p, r, fast) => {
		p.cable.plug(new SimRadio({ image: codeplug("Between"), fast, uid: 0x77 }));
		await p.plan();
		if (p.dialogs().length) p.cancel();
		p.cable.plug(r);
	},
};

for (const [how, again] of Object.entries(back)) {
	both(`a channel renamed on the radio, then ${how}: its mode goes with the channel the page writes`, async (fast) => {
		const r = new SimRadio({ image: trunked(), fast }), p = await openEditor(r);
		await p.read();
		await elsewhere(r, (m) => (m.channels[1].name = "Menu"));
		await again(p, r, fast);
		p.rename(3, "Edited");
		assert.match(await p.write(), /now holds/);
		const m = await r.model();
		assert.deepEqual([m.channels[1].name, m.channels[1].kind, m.channels[1].params.rxNac, m.channels[3].name], ["Trunk 2", 2, 0x293, "Edited"]);
		assert.deepEqual(await key(r, 0x7001), [1]);
	});

	both(`a system set to transmit on the radio, then ${how}: written as the page shows it, and a kept setting is said`, async (fast) => {
		const r = new SimRadio({ image: trunked(), fast }), p = await openEditor(r);
		await p.read();
		await elsewhere(r, (m) => { m.systems[0].tx = true; m.general.arsServer = 200; });
		await again(p, r, fast);
		assert.match(await p.plan(), CHANGED);
		assert.match(await p.confirm(), CHANGED);
		const m = await r.model();
		assert.deepEqual([m.systems[0].tx, m.general.arsServer], [false, 200]);
		assert.match(await p.write(), /already holds.*differ from this codeplug/, "still said while it differs");
	});

	both(`another codeplug written by another program, then ${how}: the page's systems and modes replace it, and it says so`, async (fast) => {
		const r = new SimRadio({ image: codeplug("Radio"), fast }), p = await openEditor(r);
		await p.open("one.bin", trunked());
		await p.write();
		await r.replace(codeplug("Two", { make: (m) => addSystem(m, "Other", { sysid: 0x333, channel: m.channels[2] }), keys: { 1: 555 } }));
		await again(p, r, fast);
		p.rename(3, "Edited");
		const asked = await p.plan();
		assert.match(asked, /replaced by the systems in this codeplug/);
		assert.match(asked, CHANGED);
		assert.match(await p.confirm(), CHANGED);
		const m = await r.model();
		assert.deepEqual([m.systems.map((s) => s.name), m.channels.map((c) => c.kind), m.general.arsServer], [["County"], [3, 2, 0, 0], 555]);
	});

	both(`a setting changed on the radio, then ${how}, nothing to send: said, not hidden behind "already holds"`, async (fast) => {
		const r = new SimRadio({ image: trunked(), fast }), p = await openEditor(r);
		await p.read();
		await r.menu({ 1: 200 });
		await again(p, r, fast);
		assert.match(await p.write(), /already holds.*changed on the radio since/);
		assert.equal((await r.model()).general.arsServer, 200);
	});

	both(`systems the codeplug never had, then ${how}: they stay`, async (fast) => {
		const r = new SimRadio({ image: trunked(), fast }), p = await openEditor(r), was = await key(r, 0x0100);
		await p.create();
		p.edit((m) => (m.general.radioName = "New"));
		await p.write();
		await again(p, r, fast);
		p.edit((m) => (m.general.radioName = "Newer"));
		const asked = await p.plan();
		assert.doesNotMatch(asked, CHANGED);
		assert.doesNotMatch(asked, /replaced/);
		assert.match(await p.confirm(), KEPT);
		assert.deepEqual([await key(r, 0x0100), await key(r, 1), await key(r, 0x7001)], [was, [100, 0, 0, 0], [1]]);
	});
}

both("systems the codeplug never had, changed elsewhere, then a setting of another kind: they stay", async (fast) => {
	const r = new SimRadio({ image: trunked(), fast }), p = await openEditor(r);
	await p.create();
	p.edit((m) => (m.general.radioName = "New"));
	await p.write();
	await elsewhere(r, (m) => { m.systems = []; addSystem(m, "Other", { sysid: 0x333 }); });
	const was = await key(r, 0x0100);
	await p.cable.replug(r);
	p.edit((m) => (m.general.arsServer = 4001));
	assert.doesNotMatch(await p.plan(), /replaced by the systems/);
	await p.confirm();
	assert.deepEqual([await key(r, 0x0100), (await r.model()).general.arsServer], [was, 4001]);
});

both("a write cut short is no change made elsewhere: hidden systems stay, nothing is said", async (fast) => {
	for (const last of [false, true]) {
		const r = new SimRadio({ image: trunked(), fast, staging: false, uid: last ? 0x31 : 0x32 }), p = await openEditor(r), was = await key(r, 0x0100);
		await p.create();
		p.edit((m) => (m.general.radioName = "New"));
		await p.write();
		p.edit((m) => { m.general.ipGateway = 77; m.general.radioName = "Newer"; });
		await p.plan();
		let n = 0;
		p.cable.before = (d) => {
			const w = SimRadio.writes(d);
			if (w) n++;
			if (last ? n > 3 && !w : n === 2) p.cable.unplug();
		};
		assert.doesNotMatch(await p.confirm(), /now holds/);
		p.cable.before = null;
		await p.cable.replug(r);
		p.undo();
		const asked = await p.plan();
		assert.doesNotMatch(asked + p.message(), CHANGED);
		assert.doesNotMatch(asked, /replaced/);
		if (p.dialogs().length) await p.confirm();
		assert.deepEqual([await key(r, 0x0100), await key(r, 2)], [was, null], `cut ${last ? "after the last block" : "early"}`);
	}
});

both("a write cut short that kept the radio's IDs: what it wrote is no change made elsewhere", async (fast) => {
	const unit = (n) => (m) => (m.modeSettings[2].unitId = n);
	const r = new SimRadio({ image: codeplug("Radio", { id: 9990002, make: unit(5) }), fast, staging: false }), p = await openEditor(r);
	await p.open("file.bin", codeplug("File", { make: unit(9) }));
	p.S.model.general.arsServer = 40;
	p.local.set("rfoundry-editor-keep-identity", "1");
	await p.write();
	p.edit((m) => (m.modeSettings[2] = { ...m.modeSettings[2], unitId: 10 }));
	p.edit((m) => { m.general.arsServer = 41; m.general.radioName = "Later"; });
	await p.plan();
	let n = 0;
	p.cable.before = (d) => { if (SimRadio.writes(d)) n++; else if (n > 3) p.cable.unplug(); };
	assert.doesNotMatch(await p.confirm(), /now holds/);
	p.cable.before = null;
	await p.cable.replug(r);
	const asked = await p.plan();
	assert.doesNotMatch(asked + p.message(), CHANGED);
	if (p.dialogs().length) await p.confirm();
	const m = await r.model();
	assert.deepEqual([m.modeSettings[2].unitId, m.general.arsServer], [5, 41]);
});

both("a write cut short that left no settings area: the radio's own settings go back with the next one", async (fast) => {
	const r = new SimRadio({ image: trunked({ 0x1E00: [5, 5] }), fast, staging: false }), p = await openEditor(r), was = await key(r, 0x0100);
	await p.create();
	p.edit((m) => (m.general.radioName = "New"));
	await p.write();
	p.edit((m) => { m.general.ipGateway = 77; m.general.radioName = "Newer"; });
	await p.plan();
	p.cable.before = (d) => { if (SimRadio.sends(d)) p.cable.unplug(); };
	assert.doesNotMatch(await p.confirm(), /now holds/);
	p.cable.before = null;
	// the same radio (its chip UID), its power cut while that sector was erased
	const img = await r.image(), after = (img.bytes.fill(0xFF, KV_ADDR, KV_ADDR + KV_SIZE), new SimRadio({ image: img, fast }));
	await p.cable.replug(after);
	assert.equal((await after.area()).state, "empty");
	assert.match(await p.write(), /now holds/);
	assert.deepEqual([await key(after, 0x0100), await key(after, 0x1E00), await key(after, 0x7001), (await key(after, 2))?.[0]], [was, [5, 5], [1], 77]);
});

// --- What the write dialog and the result say ---

both("the first write of a codeplug says which of the radio's settings it replaces", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: { 1: 100, 2: 5, 0x1E00: [1] } }), fast }), p = await openEditor(r);
	await p.create();
	p.edit((m) => (m.general.batteryTone = true));
	assert.match(await p.plan(), /replaced or removed/);
	await p.confirm();
	assert.deepEqual([await key(r, 1), await key(r, 0x1E00)], [null, [1]]);
	p.edit((m) => (m.general.batteryTone = false));
	assert.doesNotMatch(await p.plan(), /replaced or removed/, "an edit of the user's own");
	p.cancel();
	const same = new SimRadio({ image: codeplug("Same", { keys: { 5: [0] } }), fast, uid: 0x22 });
	p.cable.plug(same);
	assert.doesNotMatch(await p.plan(), /replaced or removed/, "nothing of the radio's goes");
});

both("a radio without settings doesn't get another one's unknown keys, and the dialog says so", async (fast) => {
	const a = new SimRadio({ image: trunked({ 0x1E00: [5, 5] }), fast }), b = new SimRadio({ image: codeplug("Blank"), fast, uid: 0x22 });
	const p = await openEditor(a);
	await p.read();
	p.cable.plug(b);
	assert.match(await p.plan(), /left out/);
	await p.confirm();
	assert.deepEqual([await key(b, 0x1E00), await key(b, 0x7001), await key(b, 1)], [null, null, [100, 0, 0, 0]]);
	assert.equal((await b.model()).systems.length, 1);
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /left out/);
	await p.confirm();
	assert.equal(await key(b, 0x1E00), null);
});

both("another radio's unknown keys aren't written over a radio's own settings either, and the dialog says so", async (fast) => {
	const b = new SimRadio({ image: codeplug("Own", { keys: { 2: 5 } }), fast }), p = await openEditor(b);
	await p.open("file.bin", trunked({ 0x1E00: [5, 5] }));
	assert.match(await p.plan(), /left out/);
	await p.confirm();
	assert.deepEqual([await key(b, 0x1E00), await key(b, 0x7001)], [null, null]);
});

both("a newer settings area on the radio: the page says that the codeplug's settings are not written", async (fast) => {
	const img = codeplug("Newer", { keys: { 1: 9 } });
	img.bytes[KV_ADDR + 4] = 2;
	const r = new SimRadio({ image: img, fast }), p = await openEditor(r), was = [...(await r.image()).bytes.slice(KV_ADDR, KV_ADDR + KV_SIZE)];
	await p.open("file.bin", trunked());
	assert.match(await p.plan(), /are not written/);
	const said = await p.confirm();
	assert.match(said, /are not written/);
	assert.doesNotMatch(said, KEPT);
	assert.match(await p.write(), /already holds.*are not written/);
	assert.deepEqual([...(await r.image()).bytes.slice(KV_ADDR, KV_ADDR + KV_SIZE)], was);
});

both("nothing to write also says what the radio keeps, a system or a channel's mode alone too", async (fast) => {
	const hidden = {
		"a system": (m) => addSystem(m, "Hidden"),
		"a mode's setting": (m) => (m.modeSettings[2].unitId = 9),
		"a channel's mode": (m) => setKind(m, m.channels[1], 2),
	};
	let uid = 0x40;
	// channel 2 is receive only in both: what a channel of another mode is stored as (channel-modes.md 2.3)
	const same = (make) => codeplug("Same", { make: (m) => { Object.assign(m.channels[1], { mode: "dmr", rxOnly: true }); make?.(m); } });
	for (const [what, make] of Object.entries(hidden)) {
		const r = new SimRadio({ image: same(make), fast, uid: uid++ }), p = await openEditor(r);
		await p.open("same.bin", same());
		p.rename(3, "Edited");
		assert.match(await p.write(), KEPT, what);
		assert.match(await p.write(), /already holds.*differ from this codeplug/, what);
	}
	const plain = new SimRadio({ image: same(), fast }), p = await openEditor(plain);
	await p.open("same.bin", same());
	p.rename(3, "Edited");
	assert.doesNotMatch(await p.write(), KEPT);
	assert.doesNotMatch(await p.write(), KEPT);
});

both("nothing to write also says what of the codeplug was left out", async (fast) => {
	const r = new SimRadio({ image: codeplug("Same", { keys: { 1: 5 } }), fast }), p = await openEditor(r);
	await p.open("same.bin", codeplug("Same", { keys: { 1: 5, 0x1E00: [1] } }));
	assert.match(await p.write(), /already holds.*left out/);
});

both("records kept by number that the page doesn't show are said too", async (fast) => {
	for (const [i, k] of [0x0900, 0x1000, 0x1D00].entries()) {
		const r = new SimRadio({ image: codeplug("Same", { keys: { [k]: [1, 2] } }), fast, uid: 0x50 + i }), p = await openEditor(r);
		await p.open("same.bin", codeplug("Same"));
		assert.match(await p.write(), KEPT, k.toString(16));
	}
});

both("an ID database the codeplug doesn't have stays on the radio, and it is said", async (fast) => {
	const db = () => { const img = codeplug("Db"); iddb.write(img, Array.from({ length: 20 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 }); return img; };
	const a = new SimRadio({ image: db(), fast, compact: false }), b = new SimRadio({ image: db(), fast, compact: false, uid: 0x22 }), p = await openEditor(a);
	await p.open("bare.bin", codeplug("Db"));
	p.cable.plug(b);
	assert.match(await p.write(), /already holds.*ID database stays/);
	p.rename(0, "Edited");
	assert.match(await p.plan(), /ID database stays/);
	await p.confirm();
	assert.equal(iddb.read((await b.image(0x130000)).bytes).length, 20);
});

both("a write cut short that left no settings area, then a read: the next write still puts the radio's own back", async (fast) => {
	const r = new SimRadio({ image: trunked({ 0x1E00: [5, 5] }), fast, staging: false }), p = await openEditor(r), was = await key(r, 0x0100);
	await p.read();
	p.edit((m) => { m.general.ipGateway = 77; });
	await p.plan();
	p.cable.before = (d) => { if (SimRadio.sends(d)) p.cable.unplug(); };
	assert.doesNotMatch(await p.confirm(), /now holds/);
	p.cable.before = null;
	const img = await r.image(), after = (img.bytes.fill(0xFF, KV_ADDR, KV_ADDR + KV_SIZE), new SimRadio({ image: img, fast }));
	await p.cable.replug(after);
	await p.read();
	assert.match(await p.write(), /now holds/);
	assert.deepEqual([await key(after, 0x0100), await key(after, 0x1E00), await key(after, 0x7001)], [was, [5, 5], [1]]);
	assert.match(await p.write(), /already holds/);
});

both("a skipped ID database: another radio's own one stays, and it is said there only", async (fast) => {
	const withDb = (n) => { const img = codeplug("Db"); iddb.write(img, Array.from({ length: n }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 }); return img; };
	const a = new SimRadio({ image: withDb(14000), fast: false, compact: false }), b = new SimRadio({ image: withDb(40), fast, compact: false, uid: 0x22 }), p = await openEditor(a);
	await p.plan();
	p.cancel();
	p.S.conn.rate = 10;	// a slow link: the database is offered
	await p.read({ iddb: "Skip" });
	assert.ok(p.S.iddbSkipped);
	assert.doesNotMatch(await p.write(), /ID database stays/);
	p.cable.plug(b);
	assert.match(await p.write(), /already holds.*ID database stays/);
	p.cable.plug(a);
	assert.doesNotMatch(await p.write(), /ID database stays/);
});

for (const [what, read] of [["written again", false], ["read, then written", true]]) {
	both(`a setting and a pairing made since the read, then a write cut short that left no settings area, ${what}: both are put back`, async (fast) => {
		const r = new SimRadio({ image: codeplug("Cut", { keys: { 1: 100 } }), fast, staging: false }), p = await openEditor(r);
		await p.read();
		await r.menu({ 1: 200, 0x1E00: [7, 7, 7] });
		p.edit((m) => { m.general.ipGateway = 42; });
		await p.plan();
		p.cable.before = (d) => { if (SimRadio.sends(d)) p.cable.unplug(); };
		assert.doesNotMatch(await p.confirm(), /now holds/);
		p.cable.before = null;
		const img = await r.image(), after = (img.bytes.fill(0xFF, KV_ADDR, KV_ADDR + KV_SIZE), new SimRadio({ image: img, fast }));
		await p.cable.replug(after);
		if (read) await p.read();
		assert.match(await p.write(), /now holds/);
		assert.deepEqual([await key(after, 1), await key(after, 0x1E00)], [[200, 0, 0, 0], [7, 7, 7]]);
		if (!read) assert.deepEqual(await key(after, 2), [42, 0, 0, 0]);
	});
}

for (const second of ["cut short too", "stopped before it sent anything"]) both(`a write cut short that left no settings area, the next one ${second}: the radio's own are still put back`, async (fast) => {
	if (!fast && second.startsWith("stopped")) return;	// the CPS asks nothing there
	const r = new SimRadio({ image: codeplug("Cut", { keys: { 1: 100 } }), fast, staging: false }), p = await openEditor(r);
	await p.read();
	await r.menu({ 1: 200, 0x1E00: [7, 7, 7] });
	p.edit((m) => { m.general.ipGateway = 42; });
	const cutAt = async (stop = false) => {
		await p.plan();
		let done = false;
		p.cable.before = (d) => {
			if (!stop && SimRadio.sends(d)) p.cable.unplug();
			if (stop && !done && /^Writing/.test(p.title())) p.answer("Stop", done = true);
		};
		assert.match(await p.confirm(), stop ? /Nothing has been written/ : /lost|incomplete|answer/);
		p.cable.before = null;
	};
	await cutAt();
	const img = await r.image(), after = (img.bytes.fill(0xFF, KV_ADDR, KV_ADDR + KV_SIZE), new SimRadio({ image: img, fast, staging: false }));
	await p.cable.replug(after);
	await cutAt(second.startsWith("stopped"));
	await p.cable.replug(after);
	assert.match(await p.write(), /now holds/);
	assert.deepEqual([await key(after, 1), await key(after, 0x1E00), await key(after, 2)], [[200, 0, 0, 0], [7, 7, 7], [42, 0, 0, 0]]);
});
