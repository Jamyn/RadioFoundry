// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Stop pressed once everything is sent: the dialog closes, the check of the radio goes on, and the page can be edited.
// What is changed or opened then isn't on the radio, and the page must not say so. The whole page against the
// firmware's own code (editorpage.mjs).

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, both, sleep } from "./editorpage.mjs";
import * as iddb from "../static/js/codeplug/iddb.js";

const names = async (r) => (await r.model()).channels.map((c) => c.name);
const status = (p) => p.root.querySelector(".ed-status").textContent;

// A write of one edit, held at the first request after the last block went out, stopped there, with act() before it goes
// on. Returns the page's message at the end
async function stopped(fast, act) {
	const r = new SimRadio({ image: codeplug("Radio"), fast, compact: false }), p = await openEditor(r);
	await p.read();
	p.rename(0, "Edited");
	await p.plan();
	let wrote = false, go = null;
	// CPS: the first read after the sector writes. Fast: the first STATUS after COMMIT
	p.cable.before = async (d) => {
		const op = d[0] === 0xA5 && d[2] === 0x1C ? d[6] : null;
		wrote ||= fast ? op === 7 : d[0] === 0x58;
		if (go || !wrote || !(fast ? op === 8 : d[0] === 0x52)) return;
		await new Promise((ok) => { go = ok; });
	};
	p.clear();
	p.answer("Write to Radio");
	for (let i = 0; !go && i < 2000; i++) await sleep(4);
	assert.ok(go, "the write got as far as its check");
	p.answer("Stop");
	assert.equal(p.dialogs().length, 0);
	await act(p);
	p.clear();
	go();
	for (let i = 0; !p.message() && i < 2000; i++) await sleep(4);
	p.cable.before = null;
	assert.equal((await names(r))[0], "Edited");
	return { r, p, said: p.message() };
}

both("stopped, nothing changed since: written, and nothing is unsaved", async (fast) => {
	const { p, said } = await stopped(fast, () => {});
	assert.match(said, /now holds this codeplug/);
	assert.doesNotMatch(said, /isn't on the radio/);
	assert.equal(p.S.dirty, false);
});

both("stopped, then an edit: it stays unsaved, the page says it isn't on the radio, and the next write sends it", async (fast) => {
	const { r, p, said } = await stopped(fast, (x) => x.rename(1, "Late"));
	assert.equal(p.S.dirty, true);
	assert.match(status(p), /Unsaved changes/);
	assert.notEqual((await names(r))[1], "Late");
	p.press("Read from Radio");
	assert.match(p.dialogText(), /Unsaved changes/, "a read asks first");
	p.cancel();
	assert.match(await p.write(), /now holds this codeplug/);
	assert.equal((await names(r))[1], "Late");
	assert.match(said, /isn't on the radio/);
});

both("stopped, then a file with an ID database opened: it is kept whole, and the page doesn't say the radio holds it", async (fast) => {
	const file = codeplug("Other", { channels: 3 });
	iddb.write(file, Array.from({ length: 50 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
	const { r, p, said } = await stopped(fast, async (x) => {
		await x.open("other.bin", file);
		if (x.dialogs().length) x.answer("Open File");	// the page may ask about the edit being written
	});
	assert.equal(p.model.channels.length, 3);
	assert.equal(p.model.iddb.count, 50);
	assert.equal(p.S.baselines.size, 0, "the write says nothing about this codeplug");
	assert.match(await p.plan(), /ID database/);
	await p.confirm();
	assert.deepEqual(await names(r), p.model.channels.map((c) => c.name));
	assert.equal(iddb.read((await r.image(0x130000)).bytes).length, 50);
	assert.match(said, /isn't on the radio/);
});

both("stopped, then an edit saved as a file: still said not to be on the radio", async (fast) => {
	const { r, p, said } = await stopped(fast, (x) => {
		x.rename(1, "Late");
		x.press("Codeplug File (.bin)");
	});
	assert.equal(p.saved.length, 1);
	assert.notEqual((await names(r))[1], "Late");
	assert.match(said, /isn't on the radio/);
});
