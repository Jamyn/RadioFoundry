// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Two radios on ports the browser already knows: the page asks which one, and takes a port by itself only when a single
// radio answers (link.js knownRadioPort, used by the codeplug editor, the installer and the support page).

import assert from "node:assert/strict";
import { test } from "node:test";
import { knownRadioPort, parseFrames, frame, RFOUNDRY_USB } from "../static/js/flasher/link.js";

// A granted USB port with a radio on it: uid, the byte its chip UID is filled with (null: firmware that doesn't say);
// board null: nothing answers
class Port {
	constructor(board, uid = null) { Object.assign(this, { board, uid, isOpen: false, opens: 0 }); }
	getInfo() { return { ...RFOUNDRY_USB }; }
	async open() {
		if (this.isOpen) throw new DOMException("The port is already open.", "InvalidStateError");
		this.isOpen = true;
		this.opens++;
		this.readable = new ReadableStream({ start: (c) => { this.out = c; } });
		this.writable = new WritableStream({ write: (d) => this.answer(d) });
	}
	async close() {
		if (this.readable.locked) throw new TypeError("Cannot cancel a locked stream");
		this.isOpen = false;
	}
	answer(d) {
		for (const f of this.board === null ? [] : parseFrames(d)) {
			const say = (...b) => this.out.enqueue(frame(f.cmd | 0x80, f.seq, Uint8Array.from(b)));
			if (f.cmd === 0x02) say(0, ...new TextEncoder().encode(`proto=1\ngit=0123abcd\nboard=${this.board}\nfeatures=FM\n`));
			else if (this.uid === null) say(1);
			else say(0, ...new Uint8Array(28).fill(this.uid));
		}
	}
}

async function known(t, ports, want) {
	const was = Object.getOwnPropertyDescriptor(globalThis, "navigator");
	t.after(() => (was ? Object.defineProperty(globalThis, "navigator", was) : delete globalThis.navigator));
	Object.defineProperty(globalThis, "navigator", { configurable: true, value: { serial: { getPorts: async () => ports } } });
	const r = await knownRadioPort([RFOUNDRY_USB], want);
	t.after(() => r?.stream.close());
	return r;
}
const open = (ports) => ports.map((p) => p.isOpen);

test("two radios answer: neither is taken, and both ports are closed for the chooser to hand out", { timeout: 20000 }, async (t) => {
	const ports = [new Port("A", 0x11), new Port("A", 0x22)];
	assert.equal(await known(t, ports), null);
	assert.deepEqual(open(ports), [false, false]);
});

test("two radios that don't give a chip UID can't be told apart: the page asks", { timeout: 20000 }, async (t) => {
	const ports = [new Port("A"), new Port("A")];
	assert.equal(await known(t, ports), null);
	assert.deepEqual(open(ports), [false, false]);
});

test("one radio on two ports, its USB and its programming cable, is one radio: no question", { timeout: 20000 }, async (t) => {
	const ports = [new Port("A", 0x11), new Port("A", 0x11)];
	assert.equal((await known(t, ports))?.port, ports[0]);
	assert.deepEqual(open(ports), [true, false]);
});

test("one radio and a port where nothing answers, in either order: the radio is taken", { timeout: 20000 }, async (t) => {
	for (const at of [0, 1]) {
		const radio = new Port("A", 0x11), ports = [new Port(null)];
		ports.splice(at, 0, radio);
		const r = await known(t, ports);
		assert.equal(r?.port, radio);
		assert.equal(r.probe.board, "A");
		assert.deepEqual(open(ports), ports.map((p) => p === radio));
	}
});

test("two radios, one of them the kind looked for: that one is taken", { timeout: 20000 }, async (t) => {
	const ports = [new Port("A", 0x11), new Port("B", 0x22)];
	assert.equal((await known(t, ports, (p) => p.board === "B"))?.port, ports[1]);
	assert.deepEqual(open(ports), [false, true]);
});
