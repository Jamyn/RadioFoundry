// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// One reply or request of a fast codeplug transfer lost, damaged or late, each in turn over a whole read and a whole
// write (docs/spec/cps-fast.md 3.9): the transfer goes on, with the right bytes. Nothing is sent again to a radio
// swapped in meanwhile. Against the firmware's own engine (fastsim.mjs).

import { describe, test } from "node:test";
import assert from "node:assert/strict";
import { Link, frame } from "../static/js/flasher/link.js";
import * as fastlink from "../static/js/codeplug/fastlink.js";
import * as iddb from "../static/js/codeplug/iddb.js";
import { iddbRanges, writeRanges } from "../static/js/codeplug/transport.js";
import { FAST, OP, Port, RADIOS, Radio, codeplug, differs, transport } from "./fastsim.mjs";

const T = { timeout: 100000 };
const WAIT = 250;	// ms for a reply here: a lost one is lost that much sooner
if (fastlink.WAITS) fastlink.WAITS.write = WAIT;
const withDb = (img, tag) => {
	iddb.write(img, Array.from({ length: 300 }, (_, i) => ({ id: 9900000 + i, text: `${tag}${i} Name${(i * 7919) % 9973}` })), { textLen: 32 });
	return img;
};
const old = withDb(codeplug("Old", 30), "W"), want = withDb(codeplug("New", 30), "K");
const ALL = [...writeRanges(), ...iddbRanges(want)];
let uid = 0x20;

const flip = (b, at) => { const o = b.slice(); o[at] ^= 0x10; return o; };
// What can happen to one reply: what goes on the line instead
const REPLY = {
	"lost": () => null,
	"damaged": (b) => flip(b, b.length >> 1),
	"with a damaged length": (b) => flip(b, 5),
	"late": (b, r) => { setTimeout(() => r.emit(b), WAIT + 40); return null; },
};
// And to one request
const REQUEST = {
	"lost": () => "drop",
	"damaged": (d) => { d[d.length - 3] ^= 0x10; },
};

// A read (kind "read") or a write on a connection of its own; the nth fast request after its start meets fault (kind of
// side). {n: how many there were, met: whether the fault was}. A window of DATA is one request here and a reply for each frame
async function transfer(kind, { staging = true, side = null, fault = null, nth = 0 } = {}) {
	const r = new Radio({ image: old, uid: uid++ % 250 + 1, staging }), port = new Port(r), tr = transport(port, 5000);
	try {
		const id = await tr.who(RADIOS);
		const have = kind === "write" ? await tr.read({ iddb: false }) : null;
		tr.link.timeout = WAIT;
		let n = 0, hit = null;
		const met = (op) => op !== null && ++n === nth && ((hit = op), true);
		if (side === "request") port.request = (d, op) => (met(op) ? fault(d) : undefined);
		else r.reply = (b, op) => (op !== null && op !== undefined && met(op) ? fault(b, r) : b);
		if (kind === "read") {
			const got = await tr.read();
			assert.equal(differs(got.bytes, old, [...writeRanges(), ...iddbRanges(old)]), -1, `the bytes read (operation ${hit})`);
		} else {
			const res = await tr.write(want, have, { iddb: true, ...(tr.target ? { target: tr.target(id), held: have } : {}) });
			await tr.verify(want, res.plan);
			await tr.finish();
			assert.equal(differs(await r.flash(), want, ALL), -1, `the bytes on the radio (operation ${hit})`);
		}
		return { n, met: hit !== null };
	} finally {
		r.close();
	}
}

// Every request of a transfer in turn, a few at a time; all that failed are named
async function sweep(kind, o) {
	const { n: total } = await transfer(kind, { ...o, fault: (b) => (o.side === "request" ? undefined : b), nth: 1 });
	assert.ok(total > 5);
	const failed = [];
	let next = 1, met = 0;
	await Promise.all(Array.from({ length: 6 }, async () => {
		while (next <= total) {
			const nth = next++;
			await transfer(kind, { ...o, nth }).then((x) => { met += x.met; }, (e) => failed.push(`${nth}: ${e.message}`));
		}
	}));
	assert.deepEqual(failed, [], `${failed.length} of ${total} failed`);
	assert.ok(met >= total - 5, `${met} of ${total} met the fault`);	// how often a commit is asked about varies
}

describe("one fault in a fast transfer", { concurrency: 2 }, () => {
	for (const [side, faults] of [["reply", REPLY], ["request", REQUEST]]) {
		for (const [what, fault] of Object.entries(faults)) {
			test(`read: any one ${side} ${what}`, T, () => sweep("read", { side, fault }));
			for (const staging of [true, false])
				test(`${staging ? "staged" : "direct"} write: any one ${side} ${what}`, T, () => sweep("write", { side, fault, staging }));
		}
	}
});

const radioTest = (name, fn) => test(name, T, async (t) => {
	const made = [];
	t.after(() => made.forEach((r) => r.close()));
	await fn((o) => (made.push(new Radio(o)), made.at(-1)));
});

radioTest("a radio that stays silent: the transfer ends, and doesn't ask forever", async (radio) => {
	for (const op of [OP.READ, OP.BLOCK, OP.DATA, OP.END, OP.COMMIT]) {
		const r = radio({ image: old, uid: 0xFB }), port = new Port(r), tr = transport(port, 5000);
		const id = await tr.who(RADIOS);
		const have = op === OP.READ ? null : await tr.read({ iddb: false });
		let asked = 0;
		tr.link.timeout = 60;
		port.request = (d, o) => (o === op ? (asked++, "drop") : undefined);
		await assert.rejects(op === OP.READ ? tr.read() : tr.write(want, have, tr.target ? { target: tr.target(id), held: have } : {}), /no answer|write_no_answer/);
		assert.ok(asked >= 2 && asked <= 3, `operation ${op}: asked ${asked} times`);
	}
});

// --- Another radio on the cable when the answer doesn't come ---

for (const op of ["BEGIN", "BLOCK", "DATA", "END", "COMMIT"]) {
	for (const staging of [true, false]) {
		radioTest(`${staging ? "staged" : "direct"}, swapped as ${op} is lost: nothing is written to the new radio, no success`, async (radio) => {
			const a = radio({ image: old, uid: 0xFC, staging }), b = radio({ image: codeplug("Other"), uid: 0xFD, staging });
			// the other radio: its last session ended well, or another host's is open on it
			const theirs = new Link(new Port(b), { timeout: 2000 });
			theirs.seq = 0xA0;
			await theirs.request(FAST, Uint8Array.of(OP.BEGIN, 0));
			if (op === "COMMIT") await theirs.request(FAST, Uint8Array.of(OP.COMMIT));
			const port = new Port(a), tr = transport(port, 5000), id = await tr.who(RADIOS), have = await tr.read({ iddb: false });
			const seen = b.ops.length;
			tr.link.timeout = WAIT;
			port.request = (d, o) => {
				if (port.on !== a || o !== OP[op]) return undefined;
				port.plug(b);
				return "drop";
			};
			await assert.rejects(tr.write(want, have, tr.target ? { target: tr.target(id), held: have } : {}));
			assert.deepEqual(b.ops.slice(seen).filter((x) => x >= OP.BEGIN), [], "no write request, no STATUS, no ABORT");
			assert.equal(differs(await b.flash(), codeplug("Other")), -1);
			});
	}
}

radioTest("swapped as a read's reply is lost: two radios' bytes never make one codeplug", async (radio) => {
	for (const op of [OP.SUMS, OP.READ]) {
		const a = radio({ image: old, uid: 0xFC }), b = radio({ image: want, uid: 0xFD });
		const port = new Port(a), tr = transport(port, 5000);
		await tr.who(RADIOS);
		tr.link.timeout = WAIT;
		port.request = (d, o) => (port.on === a && o === op ? (port.plug(b), "drop") : undefined);
		await assert.rejects(tr.read(), /no answer/);
		assert.equal(b.count(OP.READ), 0);
	}
});

radioTest("a radio without a chip UID can't be told from another: its requests aren't repeated", async (radio) => {
	const r = radio({ image: old, uid: null }), port = new Port(r), tr = transport(port, 5000);
	await tr.who(RADIOS);
	tr.link.timeout = WAIT;
	let n = 0;
	port.request = (d, o) => (o === OP.READ && ++n === 1 ? "drop" : undefined);
	await assert.rejects(tr.read(), /no answer/);
	assert.equal(n, 1);
});

radioTest("a direct write's END answer is lost and the block then refused: it may be stored, so the error doesn't say that nothing was sent", async (radio) => {
	const r = radio({ image: old, uid: 0xFB, staging: false }), tr = transport(new Port(r), 5000), id = await tr.who(RADIOS);
	const have = await tr.read({ iddb: false });
	tr.link.timeout = WAIT;
	let ended = false;
	r.reply = (b, op) => {
		if (op === OP.END && !ended) return ended = true, null;
		return op === OP.BLOCK && ended ? frame(FAST | 0x80, b[3], Uint8Array.of(7, 6)) : b;
	};
	await assert.rejects(tr.write(want, have, { target: tr.target(id), held: have }), (e) => e.code === "write_refused" && e.sent === true);
	assert.notEqual(differs(await r.flash(), old), -1, "the first block is on the radio");
});
