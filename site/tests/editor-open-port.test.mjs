// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// A radio changed by its menus, a Bluetooth pairing or another program while the page keeps its port open: the page
// reads the radio again before it plans a write and before it sends one. The whole page against the firmware's own code
// (editorpage.mjs), over the CPS and the fast protocol.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, addSystem, both, pageTest, sameBytes } from "./editorpage.mjs";
import { decode, encode, newContact } from "../static/js/codeplug/model.js";
import { getValue } from "../static/js/codeplug/kv.js";
import * as iddb from "../static/js/codeplug/iddb.js";
import { IDDB_HEADER } from "../static/js/codeplug/image.js";
import { VFOS } from "../static/js/codeplug/transport.js";

const CHANGED = /settings were changed on the radio since/, REPLACED = /This write replaces them/, PAIRING = [7, 7, 7];
const key = async (r, k) => { const v = getValue((await r.area()).entries, k); return v && [...v]; };
const image = (o = {}) => codeplug("Port", { keys: { 1: 100 }, ...o });
const changeRadio = (r) => r.menu({ 1: 200, 0x1E00: PAIRING });
const has = async (r, gateway) => assert.deepEqual([await key(r, 1), await key(r, 0x1E00), await key(r, 2)],
	[[200, 0, 0, 0], PAIRING, gateway ? [gateway, 0, 0, 0] : null]);
const setGateway = (p) => p.edit((m) => (m.general.ipGateway = 42));

const edits = {
	"no edit": [() => {}, /already holds/, null],
	"a channel renamed": [(p) => p.rename(3, "Edited"), /now holds/, null],
	"another setting edited": [setGateway, /now holds/, 42],
};
for (const [what, [edit, says, gateway]] of Object.entries(edits)) {
	both(`a setting and a pairing changed on the radio, ${what}: they stay, and it is said`, async (fast) => {
		const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
		await p.read();
		await changeRadio(r);
		edit(p);
		const said = await p.write();
		assert.match(said, says);
		assert.match(said, CHANGED);
		await has(r, gateway);
		assert.equal((await r.model()).channels[3].name, p.model.channels[3].name);
	});
}

both("a write, then a change on the radio and an edit: both are there", async (fast) => {
	const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
	await p.read();
	p.rename(0, "First");
	await p.write();
	await changeRadio(r);
	setGateway(p);
	assert.match(await p.write(), /now holds.*changed on the radio since/);
	await has(r, 42);
});

both("a change on the radio while the write dialog is open: nothing is sent, and the page asks again", async (fast) => {
	const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
	await p.read();
	setGateway(p);
	assert.doesNotMatch(await p.plan(), CHANGED);
	await changeRadio(r);
	const sent = r.written.length;
	await p.confirm();
	assert.equal(r.written.length, sent);
	assert.match(p.dialogText(), /has changed since you were asked/);
	assert.match(p.dialogText(), CHANGED);
	assert.match(await p.confirm(), /now holds/);
	await has(r, 42);
});

both("a channel renamed on the radio, another one edited: the radio then holds the page's codeplug", async (fast) => {
	const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
	await p.read();
	const m = decode(await r.image());
	m.channels[1].name = "Menu";
	await r.replace(encode(m));
	assert.doesNotMatch(await p.write(), /already holds/);
	p.rename(3, "Edited");
	await r.replace(encode(m));
	assert.match(await p.plan(), REPLACED, "the user is told");
	assert.match(await p.confirm(), /now holds/);
	assert.deepEqual((await r.model()).channels.map((c) => c.name), p.model.channels.map((c) => c.name));
});

both("the frequency tuned on the radio since stays, and is no reason to write", async (fast) => {
	const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
	await p.read();
	const vfos = async () => [...(await r.image()).bytes.slice(...VFOS)], untuned = await vfos();
	await r.store(VFOS[0] + 0x10, new Uint8Array(16).fill(0x11));
	const tuned = await vfos();	// as the radio gives it
	assert.notDeepEqual(tuned, untuned);
	assert.match(await p.write(), /already holds/);
	p.rename(0, "Edited");
	assert.match(await p.write(), /now holds/);
	assert.deepEqual(await vfos(), tuned);
});

both("the ID database is not read or written again for the check", async (fast) => {
	const img = image();
	iddb.write(img, Array.from({ length: 60 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
	const r = new SimRadio({ image: img, fast, compact: false }), p = await openEditor(r);
	await p.read();
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	assert.match(await p.write(), /already holds/);
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 60);
});

both("an ID database replaced on the radio meanwhile: the write sends the codeplug's again", async (fast) => {
	const withDb = (tag) => {
		const img = image();
		iddb.write(img, Array.from({ length: tag }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
		return img;
	};
	const r = new SimRadio({ image: withDb(60), fast, compact: false }), p = await openEditor(r);
	await p.read();
	await r.store(IDDB_HEADER[0], withDb(25).bytes.slice(IDDB_HEADER[0], IDDB_HEADER[0] + 0x1000));
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 25);
	assert.match(await p.write(), /now holds/);
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 60);
	assert.match(await p.write(), /already holds/);
});

both("keys and records of a system changed on the radio go: the dialog says so", async (fast) => {
	const r = new SimRadio({ image: image({ make: (m) => addSystem(m, "County") }), fast }), p = await openEditor(r);
	await p.read();
	await r.menu({ 0x0300: [1, 2, 3], 0x1900: [0, 1, 1, 0, 0, 9, 9] });
	p.rename(0, "Edited");
	assert.match(await p.plan(), /replaced or removed/);
	await p.confirm();
	assert.deepEqual([await key(r, 0x0300), await key(r, 0x1900)], [null, null]);
	p.rename(0, "Again");
	assert.doesNotMatch(await p.plan(), /replaced or removed/);
});

for (const [what, change] of Object.entries({
	"a contact": (m) => (m.contacts[0].name = "Menu"),
	"the radio's name": (m) => (m.general.radioName = "MENU"),
})) {
	both(`${what} changed on the radio, with the port open or after a reconnect: said before it is replaced, and only then`, async (fast) => {
		const r = new SimRadio({ image: image({ make: (m) => m.contacts.length || m.contacts.push(newContact(m)) }), fast }), p = await openEditor(r);
		await p.read();
		p.rename(3, "Edited");
		assert.doesNotMatch(await p.plan(), REPLACED, "nothing changed on the radio");
		p.cancel();
		const m = decode(await r.image());
		change(m);
		await r.replace(encode(m));
		assert.match(await p.plan(), REPLACED);
		p.cancel();
		await p.cable.replug(r);
		assert.match(await p.plan(), REPLACED);
		assert.match(await p.confirm(), /now holds/);
		p.rename(3, "Again");
		assert.doesNotMatch(await p.plan(), REPLACED, "said once");
	});
}

both("a write cut short isn't taken for a change on the radio", async (fast) => {
	const r = new SimRadio({ image: image(), fast, staging: false }), p = await openEditor(r);
	await p.read();
	p.rename(3, "Edited");
	p.edit((m) => (m.contacts.length ? (m.contacts[0].name = "Edited") : m.contacts.push(newContact(m))));
	await p.plan();
	let writes = 0;
	p.cable.before = (d) => { if (SimRadio.writes(d) && ++writes > (fast ? 4 : 3)) p.cable.unplug(); };
	assert.doesNotMatch(await p.confirm(), /now holds/);
	p.cable.before = null;
	await p.cable.replug(r);
	assert.equal((await r.model()).channels[3].name, "Edited", "one part was written");
	p.undo();
	p.undo();
	assert.doesNotMatch(await p.plan(), REPLACED);
	assert.match(await p.confirm(), /now holds/);
});

// A VFO as the radio stores one: a channel's record, tuned to another frequency
async function tunable(fast, o = {}) {
	const img = o.image ?? image(), at = Buffer.from(img.bytes).indexOf(decode(img).channels[0].name), rec = img.bytes.slice(at, at + 56);
	const r = new SimRadio({ image: img, fast, ...o });
	await r.store(VFOS[0], rec);
	return { r, vfos: async () => [...(await r.image()).bytes.slice(...VFOS)], tune: (mhz) => {
		const t = rec.slice();
		for (const x of [16, 20]) t.set([0x00, 0x50, mhz, 0x43], x);
		return r.store(VFOS[0], t);
	} };
}

both("tuned on the radio while the write dialog is open: it stays tuned", async (fast) => {
	const { r, vfos, tune } = await tunable(fast), p = await openEditor(r);
	await p.read();
	p.rename(0, "Edited");
	await p.plan();
	const planned = await vfos();
	await tune(0x12);
	const tuned = await vfos();
	assert.notDeepEqual(tuned, planned);
	assert.match(await p.confirm(), /now holds/);
	assert.deepEqual(await vfos(), tuned);
	assert.match(await p.write(), /already holds/);
});

both("tuned while the dialog is open, and the ID database goes too: it stays tuned", async (fast) => {
	const { r, vfos, tune } = await tunable(fast, { compact: false }), p = await openEditor(r);
	await p.read();
	const db = image();
	iddb.write(db, Array.from({ length: 20 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
	p.edit((m) => {
		m.base = db;
		m.iddb = iddb.readHeader(db.bytes);
	});
	p.S.iddbChanged = true;
	await p.plan();
	await tune(0x13);
	const tuned = await vfos();
	assert.match(await p.confirm(), /now holds/);
	assert.deepEqual(await vfos(), tuned);
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 20);
});

for (const at of [0xE000, 0x20000, 0x9B000]) {
	pageTest(`CPS, two radios with one codeplug, swapped at 0x${at.toString(16)} of the reading after the dialog: nothing is written`, async () => {
		const [a, b] = [0x11, 0x22].map((uid) => new SimRadio({ image: image({ keys: { 1: 100, 0x1E00: [uid] } }), fast: false, uid }));
		const p = await openEditor(a);
		await p.read();
		p.rename(0, "Edited");
		setGateway(p);
		await p.plan();
		const before = [await a.image(), await b.image()];
		let done = false;
		p.cable.before = (d) => {
			if (done || d[0] !== 0x52 || d[1] !== 1 || new DataView(Uint8Array.from(d).buffer).getUint32(2) !== at) return;
			done = true;
			p.cable.plug(b);
		};
		await p.confirm();
		p.cable.before = null;
		assert.ok(done, "swapped");
		assert.deepEqual([a.written.length, b.written.length], [0, 0]);
		assert.match(`${p.message()} ${p.dialogText()}`, /another radio/i);
		for (const [i, r] of [a, b].entries()) sameBytes((await r.image()).bytes, before[i].bytes);
	});
}

for (const when of ["while the radio is read for the plan", "while it is read again after the dialog", "before the first block"]) {
	both(`Stop ${when}: nothing has been written, and the page says so`, async (fast) => {
		const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
		await p.read();
		p.rename(3, "Edited");
		let done = false, sent = false;
		const title = when === "before the first block" ? /^Writing/ : /^Comparing/;
		const stopAt = () => { p.cable.before = (d) => {
			sent ||= d[0] === 0x58;
			if (done || sent || !title.test(p.title() ?? "")) return;
			done = true;
			p.answer("Stop");
		}; };
		if (when.includes("plan")) {
			stopAt();
			await p.plan();
		} else {
			await p.plan();
			stopAt();
			await p.confirm();
		}
		p.cable.before = null;
		assert.ok(done);
		assert.match(p.message(), /Nothing has been written/);
		assert.doesNotMatch(p.message(), /incomplete|failed/);
		assert.equal((await r.model()).channels[3].name === "Edited", false);
	});
}

both("Stop once something was sent: the codeplug may be incomplete", async (fast) => {
	const r = new SimRadio({ image: image(), fast, staging: false }), p = await openEditor(r);
	await p.open("other.bin", codeplug("Other", { channels: 40 }));
	await p.plan();
	let done = false;
	p.cable.before = (d) => { if (!done && (fast ? d[2] === 0x1C && d[6] === 4 : d[0] === 0x58)) { done = true; p.answer("Stop"); } };
	const said = await p.confirm();
	assert.ok(done);
	assert.match(said, /may be incomplete/);
});

both("Stop at the last request of the reading before the write: nothing is sent", async (fast) => {
	const r = new SimRadio({ image: image(), fast }), p = await openEditor(r);
	await p.read();
	p.rename(3, "Edited");
	await p.plan();
	let all = 0, n = 0;
	const comparing = () => /^Comparing/.test(p.title() ?? "");
	p.cable.before = () => { if (comparing()) all++; };
	await p.confirm();
	p.cable.before = null;
	p.rename(3, "Again");
	await p.plan();
	p.cable.before = () => { if (comparing() && ++n === all) p.answer("Stop"); };
	assert.match(await p.confirm(), /Nothing has been written/);
	assert.equal((await r.model()).channels[3].name, "Edited");
});

both("the ID database replaced while the write dialog is open: nothing is sent, and the page asks again with it", async (fast) => {
	const withDb = (n) => {
		const img = image();
		iddb.write(img, Array.from({ length: n }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
		return img;
	};
	const r = new SimRadio({ image: withDb(60), fast, compact: false }), p = await openEditor(r);
	await p.read();
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /ID database/);
	await r.store(IDDB_HEADER[0], withDb(25).bytes.slice(IDDB_HEADER[0], IDDB_HEADER[0] + 0x1000));
	const sent = r.written.length;
	await p.confirm();
	assert.equal(r.written.length, sent);
	assert.match(p.dialogText(), /has changed since you were asked.*ID database/);
	assert.match(await p.confirm(), /now holds/);
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 60);
});

both("two writes cut short, then the edits undone: still nothing was changed on the radio", async (fast) => {
	const r = new SimRadio({ image: image(), fast, staging: false }), p = await openEditor(r);
	await p.read();
	for (const name of ["One", "Two"]) {
		p.edit((m) => {
			m.channels[3].name = name;
			if (name === "One") m.channels[2].name = name;
			if (m.contacts.length) m.contacts[0].name = name; else m.contacts.push(newContact(m));
		});
		await p.plan();
		let writes = 0, stored = false;	// One: gone once a sector or block was stored; Two: before
		p.cable.before = (d) => {
			if (!SimRadio.writes(d)) return;
			if (name === "Two" ? ++writes > 1 : fast ? ++writes > 4 : stored) p.cable.unplug();
			stored ||= d[0] === 0x58 && d[1] === 3;
		};
		assert.doesNotMatch(await p.confirm(), /now holds/);
		p.cable.before = null;
		await p.cable.replug(r);
	}
	assert.equal((await r.model()).channels[3].name, "One");
	p.undo();
	p.undo();
	assert.doesNotMatch(await p.plan(), REPLACED);
});

both("a file with its own VFO, tuned while the write dialog is open: the radio gets the file's", async (fast) => {
	const { r, vfos, tune } = await tunable(fast), p = await openEditor(r);
	const m = decode(await r.image());
	m.channels[3].name = "Filed";
	await p.open("file.bin", encode(m));
	const files = await vfos();
	await p.plan();
	await tune(0x12);
	assert.notDeepEqual(await vfos(), files);
	assert.match(await p.confirm(), /now holds/);
	assert.deepEqual(await vfos(), files);
});

// The second contact deleted in the radio's menu: its record erased
const twoContacts = () => image({ make: (m) => m.contacts.push(newContact({ name: "Second", id: 77 })) });
const deleteContact = async (r) => r.store(Buffer.from((await r.image()).bytes).indexOf("Second"), new Uint8Array(24).fill(0xFF));
const contacts = async (r) => (await r.model()).contacts.map((c) => c.name).join();

both("a contact deleted on the radio after a write that sent nothing, or only its first request: said before it comes back", async (fast) => {
	const r = new SimRadio({ image: twoContacts(), fast }), p = await openEditor(r);
	await p.read();
	p.rename(3, "Edited");
	await p.plan();
	let done = false;
	p.cable.before = () => {
		if (done || !/^Writing/.test(p.title() ?? "")) return;
		done = true;
		if (fast) p.answer("Stop"); else p.cable.unplug();	// the CPS asks nothing before its first sector
	};
	const said = await p.confirm();
	assert.ok(done);
	if (fast) assert.match(said, /Nothing has been written/);
	p.cable.before = null;
	await p.cable.replug(r);
	await deleteContact(r);
	assert.doesNotMatch(await contacts(r), /Second/);
	assert.match(await p.plan(), REPLACED);
	assert.match(await p.confirm(), /now holds/);
	assert.match(await contacts(r), /Second/);
});

both("a contact deleted on the radio after a write that was cut part way: said before it comes back", async (fast) => {
	const r = new SimRadio({ image: twoContacts(), fast, staging: false }), p = await openEditor(r);
	await p.read();
	p.rename(3, "Edited");
	p.edit((m) => (m.contacts[0].name = "Ed"));
	await p.plan();
	let n = 0;
	p.cable.before = (d) => { if (SimRadio.writes(d) && ++n > (fast ? 4 : 3)) p.cable.unplug(); };
	assert.doesNotMatch(await p.confirm(), /now holds/);
	p.cable.before = null;
	await p.cable.replug(r);
	assert.equal((await r.model()).channels[3].name, "Edited", "one part was written");
	await deleteContact(r);
	assert.match(await p.plan(), REPLACED);
});

for (const ours of [true, false]) {
	both(`a sector found erased after a cut write that ${ours ? "was changing it: that write's doing" : "didn't touch it: said"}`, async (fast) => {
		const r = new SimRadio({ image: twoContacts(), fast, staging: false }), p = await openEditor(r);
		await p.read();
		if (ours) p.edit((m) => (m.contacts[0].name = "Ed")); else p.rename(3, "Edited");
		await p.plan();
		let n = 0;
		p.cable.before = (d) => { if (SimRadio.writes(d) && ++n > 1) p.cable.unplug(); };
		assert.doesNotMatch(await p.confirm(), /now holds/);
		p.cable.before = null;
		await p.cable.replug(r);
		const at = Buffer.from((await r.image()).bytes).indexOf("Second") & ~4095;
		const erase = () => r.store(at, new Uint8Array(4096).fill(0xFF));
		await erase().catch(erase);	// over the CPS the radio first drops the sector it was sent
		assert.equal((await r.image()).bytes.subarray(at, at + 4096).every((x) => x === 0xFF), true);
		assert[ours ? "doesNotMatch" : "match"](await p.plan(), REPLACED);
	});
}

for (const when of ["while the radio is read for the plan", "after the write dialog"]) {
	both(`Prepare Radio, then Stop ${when}: the page still says that the radio was prepared`, async (fast) => {
		const r = new SimRadio({ image: image(), fast, foreign: true }), p = await openEditor(r);
		await p.open("file.bin", codeplug("Other"));
		await p.plan();
		let done = false;
		const stopAt = () => { p.cable.before = () => { if (!done && r.claims && /^Comparing/.test(p.title() ?? "")) { done = true; p.answer("Stop"); } }; };
		if (when.includes("plan")) stopAt();
		await p.confirm("Prepare Radio");
		if (!done) {
			stopAt();
			await p.confirm();
		}
		assert.ok(done);
		assert.match(p.message(), /is prepared and can now store a codeplug\. Stopped\. Nothing has been written/);
	});
}

pageTest("Prepare Radio, then another radio at the first block: the page still says that the first was prepared", async () => {
	const [r, b] = [0x11, 0x22].map((uid) => new SimRadio({ image: image(), uid, foreign: uid === 0x11 })), p = await openEditor(r);
	await p.open("file.bin", codeplug("Other"));
	await p.plan();
	await p.confirm("Prepare Radio");
	p.cable.before = () => { if (/^Writing/.test(p.title() ?? "")) p.cable.plug(b); };
	assert.match(await p.confirm(), /is prepared and can now store a codeplug\. Another radio is connected.*Nothing has been written/);
});
