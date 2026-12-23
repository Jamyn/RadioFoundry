// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Write to Radio with another radio connected than the one the codeplug was last read from or written to: the dialog
// says so. The whole page against the firmware's own code (editorpage.mjs), over the CPS and the fast protocol.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, both } from "./editorpage.mjs";

const OTHER = /isn't the radio that this codeplug was last read from or written to/;
const pair = (fast, uids = [0x11, 0x22]) => uids.map((uid, i) => new SimRadio({ image: codeplug(i ? "Bravo" : "Alpha"), uid, fast }));

both("read one radio, unplug it, write with another one connected: said, and nothing sent before the answer", async (fast) => {
	const [a, b] = pair(fast), p = await openEditor(a);
	await p.read();
	p.cable.unplug();
	p.cable.plug(b);
	assert.match(await p.plan(), OTHER);
	assert.equal(b.written.length, 0);
	assert.match(await p.confirm(), /now holds/);
	p.rename(0, "Edited");
	assert.doesNotMatch(await p.plan(), OTHER, "the radio written last");
	p.cancel();
	p.cable.unplug();
	p.cable.plug(a);
	assert.match(await p.plan(), OTHER, "the first radio again");
});

both("the same radio on a new port, and a file written to its first radio: nothing to say", async (fast) => {
	const [a] = pair(fast), p = await openEditor(a);
	await p.read();
	p.rename(0, "Edited");
	p.cable.unplug();
	p.cable.plug(a);
	assert.doesNotMatch(await p.plan(), OTHER);
	p.cancel();
	await p.open("file.bin", codeplug("File"));
	assert.doesNotMatch(await p.plan(), OTHER);
});

both("a write planned and cancelled doesn't make that radio the last one", async (fast) => {
	const [a, b] = pair(fast), p = await openEditor(a);
	await p.read();
	p.cable.plug(b);
	for (let n = 0; n < 2; n++) {
		assert.match(await p.plan(), OTHER);
		p.cancel();
	}
});

both("firmware that doesn't give a chip UID: nothing is claimed", async (fast) => {
	const [a, b] = pair(fast, [0x11, null]), p = await openEditor(a);
	await p.read();
	p.cable.plug(b);
	assert.doesNotMatch(await p.plan(), OTHER);
});

both("a radio swapped at the open dialog: the question asked again says it once", async (fast) => {
	const [a, b] = pair(fast), p = await openEditor(a);
	await p.read();
	p.rename(0, "Edited");
	await p.plan();
	p.cable.plug(b);
	await p.confirm();
	assert.match(p.dialogText(), /Another radio is connected/);
	assert.doesNotMatch(p.dialogText(), OTHER);
	assert.equal(b.written.length, 0);
});

both("a file opened after a read has no last radio: nothing to say about any", async (fast) => {
	const [a, b] = pair(fast), p = await openEditor(a);
	await p.read();
	await p.open("file.bin", codeplug("File"));
	p.cable.unplug();
	p.cable.plug(b);
	assert.doesNotMatch(await p.plan(), OTHER);
});
