// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// What the editor remembers of a radio and a codeplug, and when it lets go of it: another file opened or an edit made
// while a write is planned or under way, another radio, another codeplug. The whole page against the firmware's own
// code (editorpage.mjs).

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, both, pageTest, sameBytes } from "./editorpage.mjs";
import * as iddb from "../static/js/codeplug/iddb.js";
import { EDITOR_REGIONS, IDDB_HEADER } from "../static/js/codeplug/image.js";

const names = async (r) => (await r.model()).channels.map((c) => c.name);
const withDb = (n) => {
	const img = codeplug("Db");
	iddb.write(img, Array.from({ length: n }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
	return img;
};

both("a file opened while the write is planned: the dialog is for that file", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio"), fast }), p = await openEditor(r);
	await p.open("one.bin", codeplug("One"));
	for (const nth of [1, 3, 5]) {
		let n = 0;
		p.cable.before = async () => { if (++n === nth) await p.open("two.bin", codeplug(`Two${nth}`)); };
		await p.plan();
		p.cable.before = null;
		assert.ok(n >= nth);
		await p.confirm();
		assert.deepEqual(await names(r), p.model.channels.map((c) => c.name), `opened at request ${nth}`);
		assert.equal(p.model.channels[0].name, `Two${nth} 1`);
	}
});

for (const [what, during] of [["reads the radio again", 1], ["compares its blocks", 0]]) {
	pageTest(`fast: a file opened while the page ${what}: the dialog is for that file`, async () => {
		const r = new SimRadio({ image: codeplug("Radio") }), p = await openEditor(r);
		await p.read();
		p.rename(0, "Edited");
		let done = false;
		p.cable.before = async (d) => {
			if (done || p.dialogs().length !== during || d[0] !== 0xA5 || d[2] !== 0x1C || d[6] !== 1) return;
			done = true;
			await p.open("two.bin", codeplug("Two"));
		};
		await p.plan();
		p.cable.before = null;
		assert.ok(done);
		await p.confirm();
		assert.deepEqual(await names(r), p.model.channels.map((c) => c.name));
		assert.match((await names(r))[0], /^Two/);
	});
}

both("a file opened behind the open dialog: asked again", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio"), fast }), p = await openEditor(r);
	await p.open("one.bin", codeplug("One"));
	await p.plan();
	const open = p.dialogs().at(-1);
	const input = p.root.querySelector('input[type="file"]');
	input.files = [{ name: "two.bin", arrayBuffer: async () => codeplug("Two").bytes.slice().buffer }];
	await input.fire("change");
	p.clear();
	p.press("Write to Radio", open);
	await p.settled();
	assert.equal(r.written.length, 0);
	await p.confirm();
	assert.equal((await names(r))[0], "Two 1");
});

both("an edit made while a write runs stays unsaved, an edited ID database too", async (fast) => {
	const r = new SimRadio({ image: withDb(20), fast, compact: false }), p = await openEditor(r);
	await p.read();
	for (const [what, edit] of [["name", () => p.rename(1, "Meanwhile")], ["database", () => p.database(30, "M")]]) {
		p.rename(0, `Edit ${what}`);
		await p.plan();
		let done = false;
		p.cable.before = (d) => { if (!done && SimRadio.writes(d)) { done = true; edit(); } };
		assert.match(await p.confirm(), /now holds/);
		p.cable.before = null;
		assert.equal(p.S.dirty, true, what);
		assert.equal(p.S.iddbChanged, what === "database", what);
		assert.match(await p.plan(), what === "database" ? /ID database/ : /Write the changes/);
		await p.confirm();
		assert.equal(p.S.dirty, false, what);
	}
	assert.equal((await names(r))[1], "Meanwhile");
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 30);
});

both("after a write the page knows what the radio holds, and nothing is left of the attempt", async (fast) => {
	const r = new SimRadio({ image: withDb(20), fast, compact: false }), p = await openEditor(r);
	await p.open("file.bin", codeplug("File"));
	p.S.model.iddb = null;
	await p.write();
	const now = (await r.image()).bytes, known = p.S.conn.image.bytes;
	for (const [a, b] of [...EDITOR_REGIONS, IDDB_HEADER]) sameBytes(known.slice(a, b), now.slice(a, b), `0x${a.toString(16)}`);
	assert.equal(p.S.tried.size, 0);
});

both("another radio on the cable: nothing measured or tried on the last one counts for it", async (fast) => {
	const a = new SimRadio({ image: codeplug("One"), fast }), b = new SimRadio({ image: codeplug("Two"), fast, uid: 0x22 });
	const p = await openEditor(a);
	await p.read();
	Object.assign(p.S.conn, { rate: 12, rangeTried: true });
	p.cable.plug(b);
	await p.plan();
	assert.notEqual(p.S.conn.rate, 12);
	assert.equal(p.S.conn.rangeTried, false);
});

both("another codeplug opened: what is known of a radio without a chip UID was the last codeplug's", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio", { keys: { 1: 100 } }), fast, uid: null }), p = await openEditor(r);
	await p.read();
	await p.open("file.bin", codeplug("File", { keys: { 2: 5 } }));
	assert.match(await p.plan(), /replaced or removed/);
});

both("an edit made while the write is planned: planned again with it", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio"), fast }), p = await openEditor(r);
	await p.read();
	for (const at of [0, 0.5, 1]) {
		let last = 0, n = 0;
		p.cable.before = () => { last++; };
		assert.match(await p.write(), /already holds/);
		const nth = Math.max(1, Math.ceil(last * at));
		p.cable.before = () => { if (++n === nth) p.rename(0, `Edit ${nth}`); };
		await p.plan();
		p.cable.before = null;
		if (p.dialogs().length) await p.confirm();
		assert.match(p.message(), /holds/);
		assert.equal((await names(r))[0], `Edit ${nth}`, `at request ${nth} of ${last}`);
		assert.equal(p.S.dirty, false);
	}
});

both("an edit made after the dialog is confirmed, before anything is sent: asked again with it", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio"), fast }), p = await openEditor(r);
	await p.read();
	// the confirmed write, with fn(n) at each request before the first one that writes
	const confirm = async (fn) => {
		let n = 0, sent = false;
		p.cable.before = (d) => { sent ||= SimRadio.writes(d); if (!sent) fn(++n); };
		await p.confirm();
		p.cable.before = null;
		return { n, sent };
	};
	p.rename(1, "Start");
	await p.plan();
	const { n: all } = await confirm(() => {});
	// past the page's own check the transport asks once more: an edit then isn't sent, and stays unsaved
	let again = 0;
	for (let nth = 1; nth <= all; nth++) {
		p.rename(1, `Before ${nth}`);
		await p.plan();
		const { sent } = await confirm((n) => { if (n === nth) p.rename(0, `Late ${nth}`); });
		if (!p.dialogs().length) {
			assert.ok(sent);
			assert.equal(p.S.dirty, true, `request ${nth} of ${all}`);
			await p.plan();
		} else {
			assert.equal(sent, false);
			again++;
		}
		await p.confirm();
		assert.equal((await names(r))[0], `Late ${nth}`);
	}
	assert.ok(again >= 2, `${again} of ${all}`);
});
