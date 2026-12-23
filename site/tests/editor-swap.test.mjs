// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Another radio on the cable between the write dialog and the write: nothing goes to a radio the user didn't confirm.
// The whole page against the firmware's own code (editorpage.mjs), over the CPS and the fast protocol, with several
// boards, base addresses and memory sizes. Swaps during the write: editor-swap-write.test.mjs.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, both, sameBytes, addSystem, atOffset, smallRoom } from "./editorpage.mjs";

const file = () => codeplug("File", { channels: 40, id: 9990009, make: (m) => addSystem(m, "Mine", { channel: m.channels[1] }) });
const own = (tag, o = {}) => codeplug(tag, { channels: 6, id: 9990100, keys: { 1: 77, 0x1E00: [5, 5], 0x7001: [1] }, ...o });
const bytes = async (r) => (await r.image()).bytes;
const names = async (r) => (await r.model()).channels.map((c) => c.name);

// The write planned for a, b on the cable when Write to Radio is chosen in its dialog
async function swapped(a, b, { keep = false, confirm = "Write to Radio" } = {}) {
	const p = await openEditor(a);
	await p.open("file.bin", file());
	p.keep(keep);
	assert.match(await p.plan(), /Write/);
	const before = await bytes(b), had = await bytes(a);
	p.cable.plug(b);
	await p.confirm(confirm);
	assert.equal(b.written.length, 0, "no write request before a new confirmation");
	sameBytes(await bytes(b), before, "the new radio's memory is as it was");
	sameBytes(await bytes(a), had);
	return p;
}

const others = {
	"the same model": {},
	"another board at another base address": atOffset,
	"a smaller memory": { flash: 0x100000, end: 0x100000 },
	"a small room at its own base address": smallRoom,
};
for (const [what, o] of Object.entries(others)) {
	for (const keep of [false, true]) {
		both(`${what} on the cable at the open dialog${keep ? ", its IDs kept" : ""}: asked again, for that radio`, async (fast) => {
			const a = new SimRadio({ image: own("First"), fast, uid: 0x11 }), b = new SimRadio({ image: own("Other", { id: 9990200 }), fast, uid: 0x22, ...o });
			const p = await swapped(a, b, { keep });
			assert.match(p.dialogText(), /radio (has )?changed|another radio/i);
			assert.equal(p.S.dirty, false, "the opened file has no edits");
			assert.match(await p.confirm(), /now holds this codeplug/);
			const m = await b.model();
			assert.equal(m.channels.length, 40);
			assert.equal(m.general.dmrId, keep ? 9990200 : 9990009);
			const area = (await b.area()).entries;
			assert.ok(area.some((e) => e.key === 0x1E00) && area.some((e) => e.key === 0x7001), "its own settings stay");
			assert.equal(p.S.conn.probe.board, b.board);
			assert.equal(p.S.conn.radio.id, p.S.conn.transport.radio.id);
			assert.equal(a.written.length, 0);
		});
	}
}

both("two radios with the same codeplug and settings, swapped at the open dialog: only the chip UID differs, asked again", async (fast) => {
	const [a, b] = [0x11, 0x22].map((uid) => new SimRadio({ image: codeplug("Same", { keys: { 1: 77 } }), fast, uid }));
	const p = await openEditor(a);
	await p.read();
	p.rename(0, "Edited");
	await p.plan();
	p.cable.plug(b);
	await p.confirm();
	assert.equal(b.written.length, 0);
	assert.match(p.dialogText(), /another radio|radio (has )?changed/i);
	assert.match(await p.confirm(), /now holds this codeplug/);
	assert.equal((await names(b))[0], "Edited");
	assert.equal(a.written.length, 0);
});

both("swapped again and again: each radio is asked about, and Cancel ends it", async (fast) => {
	const a = new SimRadio({ image: own("First"), fast, uid: 0x11 }), b = new SimRadio({ image: own("Other"), fast, uid: 0x22 });
	const p = await swapped(a, b);
	p.cable.plug(a);
	await p.confirm();
	assert.match(p.dialogText(), /another radio|radio (has )?changed/i);
	assert.equal(a.written.length + b.written.length, 0);
	p.cancel();
	await new Promise((ok) => setTimeout(ok, 100));
	assert.equal(p.dialogs().length, 0);
	assert.equal(a.written.length + b.written.length, 0);
});

for (const [ua, ub] of [[null, null], [0x11, null], [null, 0x22]]) {
	both(`a chip UID from ${ua ? "the first" : ub ? "the second" : "neither"} radio only: a swap is still seen`, async (fast) => {
		const a = new SimRadio({ image: own("First"), fast, uid: ua }), b = new SimRadio({ image: own("Other"), fast, uid: ub });
		const p = await swapped(a, b);
		assert.match(await p.confirm(), /now holds this codeplug/);
		assert.equal((await names(b)).length, 40);
	});
}

both("a radio without a chip UID that stays on the cable is written as before", async (fast) => {
	const a = new SimRadio({ image: own("First"), fast, uid: null });
	const p = await openEditor(a);
	await p.read();
	for (const name of ["One", "Two"]) {
		p.rename(0, name);
		assert.match(await p.write(), /now holds this codeplug/);
		assert.equal((await names(a))[0], name);
	}
	assert.match(await p.write(), /already holds/);
});

both("unplugged at the open dialog, then plugged in again", async (fast) => {
	const a = new SimRadio({ image: own("First"), fast }), before = await bytes(a);
	const p = await openEditor(a);
	await p.open("file.bin", file());
	await p.plan();
	p.cable.unplug();
	assert.doesNotMatch(await p.confirm(), /now holds/);
	assert.equal(p.dialogs().length, 0);
	p.cable.plug(a);
	sameBytes(await bytes(a), before);
	await p.write();
	assert.equal((await names(a)).length, 40);
	// a cable's port stays: out and back in before the write is confirmed is the same radio
	p.rename(0, "Later");
	await p.plan();
	p.cable.plug(null);
	p.cable.plug(a);
	assert.match(await p.confirm(), /now holds/);
	assert.equal((await names(a))[0], "Later");
});

both("another radio at the question to prepare the first: it isn't erased", async (fast) => {
	const a = new SimRadio({ image: own("First"), fast, uid: 0x11, foreign: true }), b = new SimRadio({ image: own("Other"), fast, uid: 0x22, foreign: true });
	const before = await bytes(b);
	const p = await openEditor(a);
	await p.open("file.bin", file());
	assert.match(await p.plan(), /Prepare/);
	p.cable.plug(b);
	await p.confirm("Prepare Radio");
	assert.deepEqual([a.claims, b.claims, b.written.length], [0, 0, 0]);
	assert.match(p.dialogText(), /Prepare/, "asked for the radio that is there");
	await p.confirm("Prepare Radio");
	assert.equal(b.claims, 1);
	sameBytes(await bytes(b), before);
	assert.match(await p.confirm(), /now holds this codeplug/);
	assert.equal(a.claims, 0);
});

both("prepared once: a write to the next radio asks for that one too", async (fast) => {
	const a = new SimRadio({ image: own("First"), fast, uid: 0x11 }), b = new SimRadio({ image: own("Other"), fast, uid: 0x22, foreign: true });
	const p = await openEditor(a);
	await p.open("file.bin", file());
	await p.write();
	p.cable.plug(b);
	assert.match(await p.plan(), /Prepare/);
	await p.confirm("Prepare Radio");
	assert.match(await p.confirm(), /now holds this codeplug/);
	assert.equal(b.claims, 1);
});
