// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// What the editor remembers of a radio and a codeplug, and when it lets go of it: an edit made while a write is under
// way, another radio. The whole page against the firmware's own code (editorpage.mjs).

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, both, sameBytes } from "./editorpage.mjs";
import * as iddb from "../static/js/codeplug/iddb.js";
import { EDITOR_REGIONS, IDDB_HEADER } from "../static/js/codeplug/image.js";

const names = async (r) => (await r.model()).channels.map((c) => c.name);
const withDb = (n) => {
	const img = codeplug("Db");
	iddb.write(img, Array.from({ length: n }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
	return img;
};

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
