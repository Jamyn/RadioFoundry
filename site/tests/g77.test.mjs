// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The open-firmware CPS's codeplug file, .g77 (docs/spec/open-firmware-cps.md 7.8), in the Codeplug Editor and on the
// Tools page. Every codeplug here is made up; no user's data.

import { test } from "node:test";
import assert from "node:assert/strict";
import { empty, encode, decode, newChannel, newContact } from "../static/js/codeplug/model.js";
import { CodeplugImage } from "../static/js/codeplug/image.js";
import { openFile } from "../static/js/editor/files.js";
import { detect, convertersFor } from "../static/js/flasher/codeplug.js";
import { openEditor, pageTest } from "./editorpage.mjs";

// 300 channels, so that some are in the first bank (EEPROM image) and some in the later ones (flash image). Two have
// the same name, which only a reference by number tells apart
function model() {
	const m = empty();
	Object.assign(m.general, { radioName: "MADEUP", dmrId: 1234567 });
	m.contacts.push({ ...newContact(), number: 1, name: "Group 9", id: 9 }, { ...newContact(), number: 2, name: "Private", id: 1000001, type: "private", timeslot: 2 });
	m.rxLists.push({ number: 1, name: "List", contacts: [...m.contacts] });
	for (let n = 1; n <= 300; n++) {
		m.channels.push({ ...newChannel(), number: n, name: n === 200 ? "Channel 2" : `Channel ${n}`, rxHz: 430000000 + n * 12500, txHz: 430000000 + n * 12500 });
	}
	Object.assign(m.channels[298], { mode: "dmr", colorCode: 7, timeslot: 2, contact: m.contacts[1], rxList: m.rxLists[0] });
	m.zones.push({ name: "First", channels: [m.channels[1], m.channels[199]] }, { name: "Second", channels: [m.channels[299]] });
	return m;
}

// The file as the spec has it: the EEPROM image from 0, then the flash image's codeplug
function g77(image) {
	const f = new Uint8Array(0x20000).fill(0xFF);
	f.set(new TextEncoder().encode("MD-760P"));
	f.set(image.bytes.subarray(0x80, 0x6060), 0x80);
	f.set(image.bytes.subarray(0x7500, 0xB000), 0x7500);
	f.set(image.bytes.subarray(0x9B000, 0xAEE60), 0xB000);
	f.fill(0x5A, 0x1EE60);	// past the codeplug: never part of the image
	return f;
}
const plain = (m) => ({
	call: m.general.radioName, id: m.general.dmrId,
	contacts: m.contacts.map((c) => [c.number, c.name, c.id, c.type, c.timeslot]),
	rxLists: m.rxLists.map((l) => [l.name, l.contacts.map((c) => c.number)]),
	channels: m.channels.map((c) => [c.number, c.name, c.rxHz, c.txHz, c.mode, c.colorCode, c.timeslot, c.contact?.number, c.rxList?.number]),
	zones: m.zones.map((z) => [z.name, z.channels.map((c) => c.number)]),
});
const refused = (bytes, name = "x.g77") => assert.rejects(openFile(name, bytes), (e) => e.code === "unknown_file");

test("a .g77 file opens with every record, the callsign and the DMR ID", async () => {
	const want = encode(model());
	const f = await openFile("mine.g77", g77(want));
	assert.equal(f.kind, "image");
	const m = decode(f.image);
	assert.equal(m.general.radioName, "MADEUP");
	assert.equal(m.channels.length, 300);
	assert.deepEqual(plain(m), plain(decode(want)));
	assert.deepEqual(m.zones[0].channels.map((c) => c.number), [2, 200]);
});

test("nothing but the codeplug's regions gets into the image", async () => {
	const { image } = await openFile("mine.g77", g77(encode(model())));
	const blank = CodeplugImage.blank();
	assert.equal(image.size, blank.size);
	const inside = [[0x80, 0x6060], [0x7500, 0xB000], [0x9B000, 0xAEE60]];
	for (let a = 0; a < image.size; a++) {
		if (!inside.some(([lo, hi]) => a >= lo && a < hi) && image.bytes[a] !== blank.bytes[a]) assert.fail(`0x${a.toString(16)} differs`);
	}
});

test("it is told by its contents, not its name", async () => {
	assert.equal((await openFile("codeplug.bin", g77(encode(model())))).kind, "image");
});

test("one with only a DMR ID opens", async () => {
	const m = empty();
	m.general.dmrId = 1234567;
	assert.equal(decode((await openFile("x.g77", g77(encode(m)))).image).general.dmrId, 1234567);
});

test("a file of that size with something else in it is refused", async () => {
	await refused(new Uint8Array(0x20000).fill(0xFF));
	await refused(new Uint8Array(0x20000));
	let x = 1;
	await refused(Uint8Array.from({ length: 0x20000 }, () => (x = (x * 48271) % 0x7FFFFFFF) & 0xFF));
	const whole = g77(encode(model()));
	await refused(whole.subarray(0, 0x1FFFF));
	const longer = new Uint8Array(0x20001);
	longer.set(whole);
	await refused(longer);
});

test("the start of a codeplug image is refused, never opened without most of its records", async () => {
	const { bytes } = encode(model());
	await refused(bytes.slice(0, 0x20000));
	const erased = new Uint8Array(0x20000).fill(0xFF);
	erased.set(bytes.subarray(0, 0xB000));
	await refused(erased);
	assert.equal(detect(erased, "x.bin"), null);
});

test("one with 16-channel zones is refused: that layout is not confirmed", async () => {
	const f = g77(encode(model()));
	f[0x806F] = 0xFF;
	await refused(f);
	assert.equal(detect(f, "x.g77"), null);
});

test("the Tools page converts one to a codeplug and to YAML", async () => {
	const bytes = g77(encode(model()));
	const fmt = detect(bytes, "mine.g77");
	assert.equal(fmt?.id, "g77");
	const out = Object.fromEntries(await Promise.all(convertersFor(fmt.id).map(async (c) => [c.to, await c.convert(bytes, "mine.g77", null)])));
	assert.equal(out["openfw-image"].name, "mine.bin");
	assert.deepEqual(plain(decode(CodeplugImage.from(out["openfw-image"].data))), plain(decode(encode(model()))));
	assert.equal(out.yaml.name, "mine.yaml");
	assert.ok(new TextDecoder().decode(out.yaml.data).includes("Channel 300"));
});

pageTest("the editor's file picker offers .g77 files, and the page opens one and saves it as a codeplug", async () => {
	const p = await openEditor();
	assert.ok(p.root.querySelector('input[type="file"]').attrs.accept.split(",").includes(".g77"));
	await p.open("mine.g77", g77(encode(model())));
	assert.match(p.message(), /mine\.g77/);
	assert.equal(p.model.channels.length, 300);
	p.press("Codeplug File (.bin)");
	assert.deepEqual(plain(decode(await p.savedImage())), plain(decode(encode(model()))));
});
