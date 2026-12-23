// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Another radio on the cable while a write is under way: the rest of it doesn't go there, and the page shows no success.
// The whole page against the firmware's own code (editorpage.mjs). Swaps before the write: editor-swap.test.mjs.

import { test } from "node:test";
import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, pageTest, sameBytes, addSystem } from "./editorpage.mjs";
import { Link, frame, parseFrames, LinkError } from "../static/js/flasher/link.js";
import { CpsSerial } from "../static/js/codeplug/transport.js";
import { REASON } from "../static/js/codeplug/fastlink.js";
import * as iddb from "../static/js/codeplug/iddb.js";

const op = (d) => (d[0] === 0xA5 ? parseFrames(d)[0]?.cmd === 0x1C ? parseFrames(d)[0].payload[0] : null : null);
const [BEGIN, DATA, COMMIT, STATUS] = [3, 5, 7, 8];
const file = () => codeplug("File", { channels: 40, id: 9990009, make: (m) => addSystem(m, "Mine", { channel: m.channels[1] }) });
const own = (tag, o = {}) => codeplug(tag, { channels: 6, id: 9990100, keys: { 1: 77, 0x1E00: [5, 5], 0x7001: [1] }, ...o });
const bytes = async (r) => (await r.image()).bytes;
const names = async (r) => (await r.model()).channels.map((c) => c.name);

// The radio on the cable becomes b at the request when(d) says, once
function swapAt(p, b, when) {
	let done = false;
	p.cable.before = (d) => {
		if (!done && when(d)) {
			done = true;
			p.cable.plug(b);
		}
	};
	return () => done;
}

for (const [what, at] of [["starts", BEGIN], ["uploads", DATA], ["commits", COMMIT]]) {
	for (const staging of [true, false]) {
		pageTest(`fast: swapped as a ${staging ? "staged" : "direct"} write ${what}: the new radio isn't changed, and no success is shown`, async () => {
			const a = new SimRadio({ image: own("First"), uid: 0x11, staging }), b = new SimRadio({ image: own("Other"), uid: 0x22, staging });
			const p = await openEditor(a);
			await p.open("file.bin", file());
			const before = await bytes(b);
			await p.plan();
			const done = swapAt(p, b, (d) => op(d) === at);
			assert.doesNotMatch(await p.confirm(), /now holds/);
			assert.ok(done());
			sameBytes(await bytes(b), before);
			if (staging) assert.deepEqual((await names(a)).length, 6, "nor the first: its staged upload was never committed");
		});
	}
}

pageTest("CPS: swapped during a sector: the write isn't tried again on the new radio", async () => {
	const a = new SimRadio({ image: own("First"), fast: false, uid: 0x11 }), b = new SimRadio({ image: own("Other"), fast: false, uid: 0x22 });
	const p = await openEditor(a);
	await p.open("file.bin", file());
	const before = await bytes(b);
	await p.plan();
	// the request on the line while the plug is out is lost; the new radio is there when the page tries again
	let n = 0;
	p.cable.before = (d) => {
		if (d[0] !== 0x58 || ++n !== 5) return undefined;
		p.cable.plug(b);
		return "drop";
	};
	const said = await p.confirm();
	assert.doesNotMatch(said, /now holds/);
	assert.match(said, /may be incomplete/, "the sector may be on the first radio");
	sameBytes(await bytes(b), before);
	assert.equal(b.written.length, 0);
});

for (const swap of [true, false]) {
	pageTest(`CPS: no chip UID, a sector's start lost${swap ? " in a swap: not tried again on the new radio" : ": tried again on the same radio"}`, async () => {
		const a = new SimRadio({ image: own("First"), fast: false, uid: null }), b = new SimRadio({ image: own("Other"), fast: false, uid: null });
		const p = await openEditor(a);
		await p.open("file.bin", file());
		const before = await bytes(b);
		await p.plan();
		let n = 0;
		p.cable.before = (d) => {
			// the second sector's start: the radio takes no other start while a sector is pending
			if (d[0] !== 0x58 || d[1] !== 1 || ++n !== 2) return undefined;
			if (swap) p.cable.plug(b);
			return "drop";
		};
		const said = await p.confirm();
		assert.ok(n >= 2);
		sameBytes(await bytes(b), before);
		assert.equal(b.written.length, 0);
		if (swap) return assert.doesNotMatch(said, /now holds/);
		assert.match(said, /now holds/);
		assert.equal((await names(a)).length, 40);
	});
}

pageTest("fast: a swap between the codeplug and the ID database: the database doesn't go to the new radio", async () => {
	const img = file();
	iddb.write(img, Array.from({ length: 50 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
	const a = new SimRadio({ image: own("First"), uid: 0x11 }), b = new SimRadio({ image: own("Other"), uid: 0x22 });
	const p = await openEditor(a);
	await p.open("file.bin", img);
	const before = (await b.image(0x130000)).bytes;
	await p.plan();
	let begins = 0, committed = false;
	const done = swapAt(p, b, (d) => {
		if (op(d) === BEGIN) begins++;
		if (op(d) === COMMIT) committed = true;
		return committed && op(d) !== COMMIT && op(d) !== 8;
	});
	assert.doesNotMatch(await p.confirm(), /now holds/);
	assert.ok(done() && begins === 1);
	sameBytes((await b.image(0x130000)).bytes, before);
	assert.equal(b.written.length, 0);
});

// A radio whose fast protocol refuses a block as out of range: the page then writes over the CPS
const refusing = (r, when) => {
	const send = r.send.bind(r);
	r.send = (d) => {
		if (!when(d)) return send(d);
		r.requests.push(d);
		return r.sink(frame(0x9C, parseFrames(d)[0].seq, Uint8Array.of(7, REASON.RANGE)));
	};
};
for (const uid of [0x11, null]) {
	for (const swap of [false, true]) {
		pageTest(`a block the fast protocol refuses in the write, ${uid ? "with" : "without"} a chip UID${swap ? ", and a swap: no CPS write to the new radio" : ": the CPS writes it"}`, async () => {
			const a = new SimRadio({ image: own("First"), uid }), b = new SimRadio({ image: own("Other"), uid: uid && 0x22 });
			let writing = false, refused = false;
			refusing(a, (d) => writing && op(d) === 4 && !refused && (refused = true));
			const p = await openEditor(a);
			await p.open("file.bin", file());
			const before = await bytes(b);
			await p.plan();
			writing = true;
			let committed = false;
			if (swap) swapAt(p, b, (d) => { committed ||= op(d) === COMMIT; return committed && op(d) !== COMMIT && op(d) !== 8; });
			const said = await p.confirm();
			assert.ok(refused);
			if (swap) {
				assert.doesNotMatch(said, /now holds/);
				assert.match(said, /may be incomplete/, "the first radio got blocks");
				assert.equal(b.written.length, 0);
				sameBytes(await bytes(b), before);
			} else {
				assert.match(said, /now holds/);
				assert.equal((await names(a)).length, 40);
			}
		});
	}
}

pageTest("the fast protocol refuses the plan at the write, with a swap: no CPS write to the new radio", async () => {
	const a = new SimRadio({ image: own("First"), uid: 0x11 }), b = new SimRadio({ image: own("Other"), uid: 0x22 });
	const p = await openEditor(a);
	await p.open("file.bin", file());
	const before = await bytes(b);
	await p.plan();
	refusing(a, (d) => op(d) === 1);
	let asked = false;
	swapAt(p, b, (d) => asked || void (asked = op(d) === 1));
	assert.doesNotMatch(await p.confirm(), /now holds/);
	assert.equal(b.written.length, 0);
	sameBytes(await bytes(b), before);
});

// --- Replies lost on the way: the same radio is asked again, never called another one ---

const isCmd = (cmd, sub = null) => (d) => d[0] === 0xA5 && parseFrames(d).some((f) => f.cmd === cmd && (sub === null || f.payload[0] === sub));
const asks = { "the version": isCmd(0x02), "the chip UID": isCmd(0x0B), "the fast protocol's limits": isCmd(0x1C, 0), "the radio info": (d) => d[0] === 0x52 && d[1] === 9 };
for (const [what, is] of Object.entries(asks)) {
	for (const fast of what.includes("fast") ? [true] : [false, true]) {
		pageTest(`${fast ? "fast" : "CPS"}: one lost reply to ${what}, wherever it falls in a write: the write goes on`, async () => {
			const r = new SimRadio({ image: own("First"), fast, staging: false }), p = await openEditor(r);
			await p.read();
			let lost = 0;
			for (let nth = 1; nth <= 5; nth++) {
				p.rename(0, `Name ${nth}`);
				await p.plan();
				let n = 0;
				p.cable.before = (d) => (is(d) && ++n === nth ? (lost++, "drop") : undefined);
				const said = await p.confirm();
				p.cable.before = null;
				assert.match(said, /now holds/, `request ${nth}: ${said} ${p.dialogText()}`);
				assert.equal((await names(r))[0], `Name ${nth}`);
			}
			assert.ok(lost > 0);
		});
	}
}

pageTest("CPS: a sector's start lost, then a chip UID: tried again on the same radio", async () => {
	const r = new SimRadio({ image: own("First"), fast: false }), p = await openEditor(r);
	await p.open("file.bin", file());
	await p.plan();
	let start = 0, uid = false;
	p.cable.before = (d) => {
		if (d[0] === 0x58 && d[1] === 1 && ++start === 2) return "drop";
		return start === 2 && !uid && asks["the chip UID"](d) ? ((uid = true), "drop") : undefined;
	};
	assert.match(await p.confirm(), /now holds/);
	assert.ok(uid);
});

pageTest("a radio that no longer gives its chip UID an answer: no answer, not another radio, and nothing written", async () => {
	const r = new SimRadio({ image: own("First") }), p = await openEditor(r);
	await p.open("file.bin", file());
	await p.plan();
	p.cable.before = (d) => (asks["the chip UID"](d) ? "drop" : undefined);
	const said = await p.confirm();
	assert.match(said, /did not answer/);
	assert.equal(p.dialogs().length, 0);
	assert.equal(r.written.length, 0);
});

for (const nth of [1, 2, 3]) {
	pageTest(`the port goes away at check ${nth} of a write: said in words, nothing claimed`, async () => {
		const r = new SimRadio({ image: own("First"), staging: false }), p = await openEditor(r);
		await p.open("file.bin", file());
		await p.plan();
		let n = 0;
		p.cable.before = (d) => { if (asks["the version"](d) && ++n === nth) p.cable.unplug(); };
		const said = await p.confirm();
		assert.ok(n >= nth);
		assert.doesNotMatch(said, /now holds|flash\.err|editor\./, said);
		assert.match(said, /did not answer|lost/);
	});
}

// --- The checks by themselves ---

const link = ({ board = "B", uid = "11", refuse = false } = {}) => ({ claims: 0, timeout: 10,
	async version() { return { board, features: "" }; },
	async chip() { if (refuse) throw Object.assign(new LinkError("refused"), { status: 1 }); return { uid }; },
	async storageClaim({ chip } = {}) { this.claims++; this.token = chip?.uid; return true; } });
const on = (l) => Object.assign(new CpsSerial({}, {}), { link: l });

test("the settings region is claimed only on the radio it was asked for", async () => {
	for (const [l, uid, ok] of [[link(), "11", true], [link({ uid: "22" }), "11", false], [link({ refuse: true }), "11", false], [link(), null, false], [link({ refuse: true }), null, true]]) {
		if (ok) assert.equal(await on(l).claimStorage(uid), true);
		else await assert.rejects(on(l).claimStorage(uid), (e) => e.code === "radio_changed");
		assert.equal(l.claims, ok ? 1 : 0);
		if (ok) assert.equal(l.token, uid ?? undefined, "with the answer that was checked");
	}
});

test("a radio is confirmed by its board and its chip UID", async () => {
	const target = { board: "B", uid: "11" };
	await on(link()).confirm(target);
	for (const l of [link({ board: "C" }), link({ uid: "22" }), link({ refuse: true })])
		await assert.rejects(on(l).confirm(target), (e) => e.code === "radio_changed");
});

test("the size of the radio's memory, when its reply is lost: asked again, once it is known", async () => {
	const sizes = [0x800000, null, 0x800000, null, null], l = { timeout: 10, clear() {},
		async version() { return { board: "B", features: "" }; }, async chip() { return { uid: "11" }; },
		async flashSize() { return sizes.shift(); }, async crash() { return []; }, async storageInfo() { return { region: "ours" }; } };
	const t = on(l), radios = [{ id: "b", codeplug: { names: ["B"], base: 0, end: 0x1000000 } }];
	for (const flash of [0x800000, 0x800000, null]) {
		await t.who(radios);
		assert.equal(t.flash, flash);
	}
});

for (const at of ["BEGIN", "the claim"]) {
	pageTest(`swapped at ${at}, before anything was sent: nobody's codeplug is called incomplete`, async () => {
		const claim = at === "the claim", o = claim ? { foreign: true } : {};
		const a = new SimRadio({ image: own("First"), uid: 0x11, staging: false, ...o }), b = new SimRadio({ image: own("Other"), uid: 0x22, staging: false, ...o });
		const p = await openEditor(a), before = await bytes(b);
		await p.open("file.bin", file());
		await p.plan();
		let n = 0;
		// the last question before the claim, or BEGIN itself
		const done = swapAt(p, b, claim ? (d) => isCmd(0x0B)(d) && ++n === 3 : (d) => op(d) === BEGIN);
		const said = await p.confirm(claim ? "Prepare Radio" : undefined);
		assert.ok(done());
		assert.match(said, /Nothing has been written/);
		assert.doesNotMatch(said, /incomplete/);
		sameBytes(await bytes(b), before);
	});
}

pageTest("fast, no chip UID: swapped at BEGIN: the new radio isn't changed", async () => {
	for (const staging of [true, false]) {
		const a = new SimRadio({ image: own("First"), uid: null, staging }), b = new SimRadio({ image: own("Other"), uid: null, staging });
		const p = await openEditor(a), before = await bytes(b);
		await p.open("file.bin", file());
		await p.plan();
		const done = swapAt(p, b, (d) => op(d) === BEGIN);
		assert.doesNotMatch(await p.confirm(), /now holds/);
		assert.ok(done());
		sameBytes(await bytes(b), before);
	}
});

pageTest("CPS: the cable is pulled once a sector was sent: the write was cut, and must be made again", async () => {
	const r = new SimRadio({ image: own("First"), fast: false }), p = await openEditor(r);
	await p.open("file.bin", file());
	await p.plan();
	let n = 0;
	p.cable.before = (d) => { if (n || d[0] === 0x58) return ++n > 3 ? "drop" : undefined; };
	const said = await p.confirm();
	assert.match(said, /stopped answering while the codeplug was written \(at 0x/);
	assert.match(said, /write it again/);
});

pageTest("fast: the cable is pulled between the codeplug and the ID database: the write was cut", async () => {
	for (const uid of [0x11, null]) {
		const img = file();
		iddb.write(img, Array.from({ length: 20 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
		const r = new SimRadio({ image: own("First"), uid, compact: false }), p = await openEditor(r);
		await p.open("file.bin", img);
		await p.plan();
		let committed = false, gone = false;
		p.cable.before = (d) => {
			committed ||= op(d) === COMMIT;
			gone ||= committed && asks["the version"](d);
			return gone ? "drop" : undefined;
		};
		assert.match(await p.confirm(), /stopped answering while the codeplug was written/);
		assert.ok(gone);
	}
});

for (const [what, at, says] of [["the first BEGIN", 1, /^The radio did not answer/], ["the ID database's BEGIN", 2, /stopped answering while the codeplug was written/],
	["the staged blocks' copying", 0, /stopped answering while the codeplug was written/]]) {
	pageTest(`fast: the cable is pulled at ${what}: said as it is`, async () => {
		const img = file();
		if (at) iddb.write(img, Array.from({ length: 20 }, (_, i) => ({ id: 9900000 + i, text: `N${i}` })), { format: "N", textLen: 16 });
		const r = new SimRadio({ image: own("First"), compact: false }), p = await openEditor(r);
		await p.open("file.bin", img);
		await p.plan();
		let begun = 0, committed = false, gone = false;
		p.cable.before = (d) => {
			if (op(d) === BEGIN) begun++;
			gone ||= at ? begun === at : committed && op(d) === STATUS;
			committed ||= op(d) === COMMIT;
			return gone ? "drop" : undefined;
		};
		assert.match(await p.confirm(), says);
		assert.ok(gone);
	});
}

pageTest("swapped between the last question and the claim: the other radio's data isn't erased", async () => {
	const a = new SimRadio({ image: own("First"), uid: 0x11, foreign: true }), b = new SimRadio({ image: own("Other"), uid: 0x22, foreign: true });
	const p = await openEditor(a);
	await p.open("file.bin", file());
	await p.plan();
	let n = 0;
	const done = swapAt(p, b, (d) => n >= 3 || (isCmd(0x0B)(d) && ++n > 3));
	const said = await p.confirm("Prepare Radio");
	assert.ok(done());
	assert.deepEqual([a.claims, b.claims, b.foreign], [0, 0, true]);
	assert.match(said, /Nothing has been written/);
});

pageTest("fast: the write session ran out before the first block: opened again once, but only on a radio with a chip UID", async () => {
	for (const uid of [0x11, null]) {
		const r = new SimRadio({ image: own("First"), uid }), p = await openEditor(r), before = await bytes(r);
		await p.open("file.bin", file());
		await p.plan();
		let begun = 0, ended = 0;
		p.cable.before = async (d) => {
			if (op(d) === BEGIN) begun++;
			if (begun && !ended && asks["the version"](d)) {
				ended++;
				await r.aside((l) => l.request(0x1C, Uint8Array.of(9)));	// as the radio does after 10 s
			}
		};
		const said = await p.confirm();
		assert.deepEqual([begun, ended], [uid ? 2 : 1, 1]);
		if (uid) {
			assert.match(said, /now holds/);
			continue;
		}
		assert.match(said, /Nothing has been written/);
		sameBytes(await bytes(r), before);
	}
});

pageTest("fast, no chip UID, the same codeplug on both: swapped as DATA is lost: the new radio isn't changed", async () => {
	for (const staging of [true, false]) {
		const a = new SimRadio({ image: own("First"), uid: null, staging }), b = new SimRadio({ image: own("First"), uid: null, staging });
		const p = await openEditor(a), before = await bytes(b);
		await p.open("file.bin", file());
		await p.plan();
		let swapped = false;
		p.cable.before = (d) => {
			if (swapped || op(d) !== DATA) return;
			swapped = true;
			p.cable.plug(b);
			return "drop";
		};
		const said = await p.confirm();
		assert.ok(swapped);
		sameBytes(await bytes(b), before);
		assert.doesNotMatch(said, /now holds/);
	}
});

pageTest("fast: every session runs out before its first block: not written, and the page says so", async () => {
	const r = new SimRadio({ image: own("First") }), p = await openEditor(r), before = await bytes(r);
	await p.open("file.bin", file());
	await p.plan();
	let begun = 0;
	p.cable.before = async (d) => {
		if (op(d) === BEGIN) begun++;
		else if (begun && asks["the version"](d)) await r.aside((l) => l.request(0x1C, Uint8Array.of(9)));
	};
	const said = await p.confirm();
	assert.match(said, /Nothing has been written/);
	assert.doesNotMatch(said, /incomplete/);
	assert.equal(begun, 2);
	sameBytes(await bytes(r), before);
});

pageTest("fast: every block refused, then a swap: nobody's codeplug is called incomplete", async () => {
	const a = new SimRadio({ image: own("First"), uid: 0x11, staging: false }), b = new SimRadio({ image: own("Other"), uid: 0x22 });
	let refused = 0;
	refusing(a, (d) => op(d) === 4 && ++refused);
	const p = await openEditor(a);
	await p.open("file.bin", file());
	await p.plan();
	const done = swapAt(p, b, (d) => refused && asks["the version"](d));
	const said = await p.confirm();
	assert.ok(done());
	assert.match(said, /Nothing has been written/);
	assert.doesNotMatch(said, /incomplete/);
	assert.equal(b.written.length, 0);
});

test("a radio without chip info is never claimed with the answer of one connected since", async () => {
	const l = new Link({ clear() {} });
	const asked = [];
	Object.assign(l, { async chip() { asked.push("chip"); return { uid: "22", token: 0x22 }; }, async request(cmd) { asked.push(cmd); return new Uint8Array(26); } });
	await assert.rejects(l.storageClaim({ chip: null }), /no chip info/);
	assert.deepEqual(asked, []);
});
