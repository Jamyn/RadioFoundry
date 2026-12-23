// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// A DMR ID database that a read skipped stays on the radio through undo and redo, and undo sends a database only when the
// radio doesn't hold it. The whole page against the firmware's own code (editorpage.mjs).

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, both, pageTest, sameBytes, sleep } from "./editorpage.mjs";
import * as iddb from "../static/js/codeplug/iddb.js";

const OLD = 40;
const db = async (r) => iddb.read((await r.image(0x130000)).bytes)?.map((x) => x.text) ?? [];
const withDb = (n = OLD) => {
	const img = codeplug("Db");
	iddb.write(img, Array.from({ length: n }, (_, i) => ({ id: 9900000 + i, text: `OLD${i}` })), { format: "N", textLen: 16 });
	return img;
};

// The radio's database removed by another program, which erases its header and leaves the records
const eraseHeader = (r) => r.store(0x50000, new Uint8Array(12).fill(0xFF));

// Read from Radio with the database offered (a slow link's rate) and skipped
async function skipped(fast) {
	const r = new SimRadio({ image: withDb(), fast, compact: false }), p = await openEditor(r);
	await p.plan();
	if (p.dialogs().length) p.cancel();
	p.S.conn.rate = 10;
	await p.read({ iddb: "Skip" });
	assert.equal(p.S.iddbSkipped.count, OLD);
	return { r, p };
}

function tabText(p) {
	p.tab("DMR ID Database");
	return p.root.querySelector(".rid-current").textContent;
}
async function remove(p) {
	tabText(p);
	p.press("Remove ID Database");
	p.answer("Remove ID Database");
}
async function readIt(p) {
	tabText(p);
	p.press("Read ID Database");
	for (let i = 0; !p.model.iddb && i < 500; i++) await sleep(4);
	await sleep(50);
}

both("skipped, one built, undone: back to the radio's own, which a write leaves alone", async (fast) => {
	const { r, p } = await skipped(fast);
	p.database(10, "NEW");
	p.undo();
	assert.match(await p.write(), /already holds/);
	assert.equal((await db(r)).length, OLD);
	assert.match(tabText(p), /wasn't read/);
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	assert.equal((await db(r)).length, OLD);
	assert.match(tabText(p), /wasn't read/);
});

both("skipped, one built, undone and redone: the new one is sent", async (fast) => {
	const { r, p } = await skipped(fast);
	p.database(10, "NEW");
	p.undo();
	p.redo();
	assert.match(tabText(p), /10 records/);
	assert.match(await p.plan(), /ID database/);
	await p.confirm();
	assert.match((await db(r))[0], /^NEW/);
});

both("skipped, removed: undone it stays on the radio, redone it goes", async (fast) => {
	const { r, p } = await skipped(fast);
	p.rename(0, "Edited");
	await remove(p);
	assert.match(tabText(p), /no DMR ID database/);
	p.undo();
	assert.equal(p.model.channels[0].name, "Edited", "the removal is a step of its own");
	assert.match(tabText(p), /wasn't read/);
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	assert.equal((await db(r)).length, OLD);
	p.redo();
	assert.match(await p.plan(), /ID database is erased/);
	await p.confirm();
	assert.equal((await db(r)).length, 0);
});

both("an edit, then the skipped database read, then the edit undone: the database read stays", async (fast) => {
	const { r, p } = await skipped(fast);
	p.rename(0, "Edited");
	await readIt(p);
	p.undo();
	assert.equal(p.model.iddb?.count, OLD);
	assert.doesNotMatch(tabText(p), /wasn't read/);
	assert.match(await p.write(), /already holds/);
	assert.equal((await db(r)).length, OLD);
});

both("built over a skipped one, written, undone: no longer said to be the skipped one, and redone nothing is sent", async (fast) => {
	const { r, p } = await skipped(fast);
	p.database(10, "NEW");
	await p.write();
	p.undo();
	assert.doesNotMatch(tabText(p), /wasn't read/);
	p.redo();
	assert.match(await p.write(), /already holds/);
	p.undo();
	assert.match(await p.write(), /already holds.*DMR ID database/);
	assert.equal((await db(r)).length, 10);
});

both("a database built, then an edit, written; the edit undone doesn't send the database again", async (fast) => {
	const r = new SimRadio({ image: withDb(), fast, compact: false }), p = await openEditor(r);
	await p.read();
	p.database(10, "NEW");
	p.rename(0, "Edited");
	await p.write();
	p.undo();
	assert.doesNotMatch(await p.plan(), /ID database/);
	await p.confirm();
	p.undo();
	assert.match(await p.plan(), /ID database/);
	await p.confirm();
	assert.match((await db(r))[0], /^OLD/);
});

// a radio without a chip UID has no record of the unfinished write
for (const uid of [0x11, null]) {
	both(`a database write cut short, then undone: the radio gets its own back (${uid ? "with" : "without"} a chip UID)`, async (fast) => {
		const r = new SimRadio({ image: withDb(), fast, compact: false, uid }), p = await openEditor(r);
		await p.read();
		p.database(3000, "NEW");
		await p.plan();
		let n = 0;
		p.cable.before = (d) => (SimRadio.writes(d) && ++n > 6 ? "drop" : undefined);
		await p.confirm();
		p.cable.before = null;
		await p.cable.replug(r);
		assert.ok(n > 6);
		p.undo();
		await p.write();
		assert.deepEqual([(await db(r)).length, (await db(r))[0]], [OLD, "OLD0"]);
	});
}

pageTest("fast: a removed database the radio no longer had either: nothing is sent, and one the radio gets later stays", async () => {
	const r = new SimRadio({ image: withDb(), fast: true, compact: false }), p = await openEditor(r);
	await p.read();
	await remove(p);
	await eraseHeader(r);
	assert.match(await p.write(), /already holds/);	// not over the CPS, which always sends the header
	assert.equal((await db(r)).length, 0);
	await r.store(0x50000, withDb().bytes.slice(0x50000, 0x51000));
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), /erased/);
	await p.confirm();
	assert.equal((await db(r)).length, OLD);
});

pageTest("fast: a file with the database the radio already holds: nothing is sent, and the page has the radio's database", async () => {
	const n = 1000;	// past the block its header is in, which every read brings
	const r = new SimRadio({ image: withDb(n), fast: true, compact: false }), p = await openEditor(r);
	await p.open("same.bin", withDb(n));
	assert.match(await p.write(), /already holds/);
	assert.equal(p.S.conn.dbKnown, true);
	sameBytes(p.S.conn.image.bytes.slice(0x50000, 0x53000), withDb(n).bytes.slice(0x50000, 0x53000));
});

pageTest("skipped, one built, a write that sent nothing, undone: still said to be the skipped one", async () => {
	const { r, p } = await skipped(true);	// (the CPS can't tell once its first sector is on the way)
	p.database(10, "NEW");
	await p.plan();
	let done = false;
	p.cable.before = () => {
		if (done || !/^Writing/.test(p.title() ?? "")) return;
		done = true;
		p.answer("Stop");
	};
	await p.confirm();
	assert.ok(done);
	p.cable.before = null;
	await p.cable.replug(r);
	assert.equal((await db(r)).length, OLD);
	p.undo();
	assert.match(tabText(p), /wasn't read/);
});
