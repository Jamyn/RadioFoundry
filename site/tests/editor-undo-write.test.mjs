// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Undo and redo after a write: the next write takes them to the radio, read back from its flash. The whole page against
// the firmware's own code (editorpage.mjs), over the CPS and the fast protocol.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, addSystem, both, smallRoom } from "./editorpage.mjs";
import { setKind } from "../static/js/codeplug/channelmodes.js";
import { getValue } from "../static/js/codeplug/kv.js";
import * as iddb from "../static/js/codeplug/iddb.js";

const DB_SPAN = 0x130000;
const db = async (r) => iddb.read((await r.image(DB_SPAN)).bytes)?.map((x) => x.text) ?? null;
const withDb = (tag, n, format = "N") => {
	const img = codeplug("Db");
	iddb.write(img, Array.from({ length: n }, (_, i) => ({ id: 9900000 + i, text: `${tag}${i}` })), { format, textLen: 16 });
	return img;
};
const trunked = () => codeplug("Trunk", { make: (m) => {
	addSystem(m, "County", { channel: m.channels[0] }).tx = false;
	setKind(m, m.channels[1], 2);
	m.channels[1].params.rxNac = 0x293;
	m.modeSettings[2].unitId = 1234;
}, keys: { 1: 100, 0x7001: [1] } });

// Each: the edit, and what the radio then says
const edits = {
	"a system's transmit permission": [(m) => (m.systems[0].tx = true), (m) => m.systems[0].tx, false, true],
	"a P25 channel": [(m) => (m.channels[1].params = { ...m.channels[1].params, rxNac: 0x111 }), (m) => m.channels[1].params.rxNac, 0x293, 0x111],
	"a mode's settings": [(m) => (m.modeSettings[2] = { ...m.modeSettings[2], unitId: 777 }), (m) => m.modeSettings[2].unitId, 1234, 777],
	"a general setting": [(m) => (m.general.arsServer = 200), (m) => m.general.arsServer, 100, 200],
	"a new general setting": [(m) => (m.general.txDenyTone = false), (m) => m.general.txDenyTone, null, false],
	"a system added": [(m) => addSystem(m, "Second", { sysid: 0x222 }), (m) => m.systems.length, 1, 2],
	"a system deleted": [(m) => { setKind(m, m.channels[0], 0); m.systems = []; }, (m) => m.systems.length, 1, 0],
	"a channel's name": [(m) => (m.channels[2].name = "Other"), (m) => m.channels[2].name, "Trunk 3", "Other"],
};
for (const [what, [edit, get, was, now]] of Object.entries(edits)) {
	both(`${what}: write, undo, write, redo, write`, async (fast) => {
		const r = new SimRadio({ image: trunked(), fast });
		const p = await openEditor(r);
		await p.read();
		p.edit(edit);
		await p.write();
		assert.equal(get(await r.model()), now);
		for (let round = 0; round < 2; round++) {
			p.undo();
			assert.equal(get(p.model), was);
			await p.write();
			assert.equal(get(await r.model()), was, `undone, round ${round}`);
			p.redo();
			await p.write();
			assert.equal(get(await r.model()), now, `redone, round ${round}`);
		}
		assert.deepEqual([...getValue((await r.area()).entries, 0x7001)], [1]);
	});
}

both("several edits, writes and undos in a row, and a setting changed on the radio between them", async (fast) => {
	const r = new SimRadio({ image: trunked(), fast });
	const p = await openEditor(r);
	await p.read();
	for (const v of [201, 202, 203]) {
		p.edit((m) => (m.general.arsServer = v));
		await p.write();
	}
	await r.menu({ 2: 42 });
	await p.cable.replug(r);
	for (const v of [202, 201, 100]) {
		p.undo();
		await p.write();
		const g = (await r.model()).general;
		assert.deepEqual([g.arsServer, g.ipGateway], [v, 42]);
	}
	await p.write();
	assert.match(p.message(), /already holds/);
});

both("an edited ID database", async (fast) => {
	const r = new SimRadio({ image: withDb("OLD", 40), fast, compact: false });
	const p = await openEditor(r);
	await p.read();
	assert.equal(p.model.iddb.count, 40);
	p.database(60, "NEW");
	await p.write();
	assert.equal((await db(r)).length, 60);
	p.undo();
	await p.write();
	assert.deepEqual((await db(r)).slice(0, 2), ["OLD0", "OLD1"]);
	assert.equal((await db(r)).length, 40);
	p.redo();
	await p.write();
	assert.equal((await db(r)).length, 60);
	const sent = r.written.length;
	assert.match(await p.write(), /already holds/);
	assert.equal(r.written.length, sent);
});

both("a format C database written to a radio that reads only format N stays format C in the codeplug", async (fast) => {
	const r = new SimRadio({ image: codeplug("Bare"), fast, compact: false });
	const p = await openEditor(r);
	await p.open("c.bin", withDb("C", 30, "C"));
	assert.match(await p.write(), /now holds/);
	assert.equal((await db(r)).length, 30);
	assert.equal(p.model.iddb.format, "C");
	assert.match(await p.write(), /already holds/);
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	assert.equal((await db(r)).length, 30);
});

both("a database whose read was skipped is never erased or sent by a write", async (fast) => {
	const r = new SimRadio({ image: withDb("OLD", 40), fast, compact: false });
	const p = await openEditor(r);
	await skipRead(p);
	assert.equal(p.model.iddb, null);
	p.rename(0, "Edited");
	await p.write();
	assert.equal((await db(r)).length, 40);
	p.undo();
	await p.write();
	assert.equal((await db(r)).length, 40);
	// read after all: the codeplug and what the radio is known to hold both get it
	p.tab("DMR ID Database");
	p.press("Read ID Database");
	await new Promise((ok) => setTimeout(ok, 400));
	assert.equal(p.model.iddb.count, 40);
	p.rename(0, "More");
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	assert.equal((await db(r)).length, 40);
});

both("undoing a database built over a skipped one leaves the radio's after a write", async (fast) => {
	const r = new SimRadio({ image: withDb("OLD", 40), fast, compact: false });
	const p = await openEditor(r);
	await skipRead(p);
	p.database(10, "NEW");
	await p.write();
	assert.equal((await db(r)).length, 10);
	p.undo();
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /erased/);
	await p.confirm();
	assert.equal((await db(r)).length, 10);
});

both("a database skipped on one radio, then a swap at the open dialog: both radios keep theirs", async (fast) => {
	const a = new SimRadio({ image: withDb("ONE", 40), fast, compact: false, uid: 0x11 });
	const b = new SimRadio({ image: withDb("TWO", 25), fast, compact: false, uid: 0x22 });
	const p = await openEditor(a);
	await skipRead(p);
	p.rename(0, "Edited");
	await p.plan();
	p.cable.plug(b);
	await p.confirm();
	assert.equal(b.written.length, 0);
	assert.deepEqual(p.dialogText().match(/[^.]*ID database[^.]*\./g), [" The radio's DMR ID database stays as it is."], "said, and nothing else about it");
	await p.confirm();
	assert.equal((await b.model()).channels[0].name, "Edited");
	assert.deepEqual([(await db(a)).length, (await db(b)).length], [40, 25]);
});

both("a database never read is offered at every read, after a write and after it was skipped", async (fast) => {
	const r = new SimRadio({ image: withDb("OLD", 40), fast, compact: false });
	const p = await openEditor(r);
	await p.create();
	p.edit((m) => (m.general.radioName = "New"));
	await p.write();
	for (const when of ["after a write", "after Skip"]) {
		p.S.conn.rate = 10;
		let asked = false;
		p.press("Read from Radio");
		await new Promise((ok) => setTimeout(ok, 400));
		if (p.title() === "Read the DMR ID Database Too?") {
			asked = true;
			p.answer("Skip");
		}
		await new Promise((ok) => setTimeout(ok, 400));
		assert.ok(asked, when);
		assert.equal(p.model.iddb, null, when);
	}
	assert.equal((await db(r)).length, 40);
});

both("a database skipped, a write that failed, then the database read: it isn't sent back", async (fast) => {
	const r = new SimRadio({ image: withDb("OLD", 40), fast, compact: false }), p = await openEditor(r);
	await skipRead(p);
	p.rename(0, "Edited");
	await cut(p, r, (d, n) => n === 1);
	assert.match(await p.write(), /now holds/);
	p.rename(0, "Again");
	await cut(p, r, (d, n) => n === 1);
	await p.plan();
	p.cancel();
	p.tab("DMR ID Database");
	p.press("Read ID Database");
	await new Promise((ok) => setTimeout(ok, 400));
	assert.equal(p.model.iddb.count, 40);
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	assert.equal((await db(r)).length, 40);
});

// Read from Radio with the database offered (a slow link's rate) and skipped
async function skipRead(p) {
	await p.plan();
	if (p.dialogs().length) p.cancel();
	p.S.conn.rate = 10;
	await p.read({ iddb: "Skip" });
}

both("a write that failed, was cancelled or lost its radio while checked, then undone", async (fast) => {
	const r = new SimRadio({ image: trunked(), fast });
	const p = await openEditor(r);
	await p.read();
	const steps = [
		async () => { await p.plan(); p.cancel(); },
		// gone at the third write request, and once everything was sent
		async () => cut(p, r, (d, n) => n === 3),
		async () => cut(p, r, (d, n) => n > 3 && !SimRadio.writes(d)),
	];
	for (const [i, step] of steps.entries()) {
		p.edit((m) => { m.systems[0].tx = true; m.general.arsServer = 500 + i; m.general.batteryTone = true; m.channels[2].name = `Try ${i}`; });
		await step();
		p.undo();
		await p.write();
		const m = await r.model();
		assert.deepEqual([m.systems[0].tx, m.general.arsServer, m.general.batteryTone, m.channels[2].name], [false, 100, null, "Trunk 3"], `step ${i}`);
	}
	p.redo();
	await p.write();
	assert.equal((await r.model()).general.arsServer, 502);
});

both("a first write cut short, then undone: the settings it left on the radio go", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: { 0x7001: [1] } }), fast, staging: false });
	const p = await openEditor(r);
	await p.create();
	p.edit((m) => (m.general.ipGateway = 77));
	await cut(p, r, (d, n) => n > 3 && !SimRadio.writes(d));
	assert.equal((await r.model()).general.ipGateway, 77, "written before the cut");
	p.undo();
	await p.write();
	assert.equal((await r.model()).general.ipGateway, null);
	assert.deepEqual([...getValue((await r.area()).entries, 0x7001)], [1]);
});

both("a database cut to one radio's room stays whole in the codeplug for the next", async (fast) => {
	const small = new SimRadio({ image: codeplug("Small"), fast, compact: false, ...smallRoom, uid: 0x11 });
	const p = await openEditor(small);
	await p.open("c.bin", withDb("C", 30000, "C"));
	assert.match(await p.plan(), /don't fit|do not fit|left out/);
	await p.confirm();
	assert.ok((await db(small)).length < 30000);
	const big = new SimRadio({ image: codeplug("Big"), fast, uid: 0x22 });
	p.cable.plug(big);
	await p.write();
	assert.equal(p.model.iddb.count, 30000);
	assert.equal(iddb.readHeader((await big.image(0x200000)).bytes).count, 30000);
});

both("settings that don't fit into the radio's area: said, and nothing written", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: { 0x7001: new Array(4070).fill(1) } }), fast });
	const p = await openEditor(r);
	await p.open("file.bin", codeplug("File", { keys: { 1: 5 } }));
	assert.equal(await p.plan(), "");
	assert.match(p.message(), /do not fit/);
	assert.equal(r.written.length, 0);
});

async function cut(p, r, when) {
	let n = 0;
	p.cable.before = (d) => {
		if (SimRadio.writes(d)) n++;
		if (when(d, n)) p.cable.unplug();
	};
	await p.plan();
	assert.doesNotMatch(await p.confirm(), /now holds/);
	p.cable.before = null;
	await p.cable.replug(r);
}
