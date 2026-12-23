// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The Tools page's conversions lose nothing without saying so: every converter returns the notes the Codeplug Editor
// shows for the same file, a backup's DMR ID database comes out whole, and the files the editor saves are recognized.
// The last tests run the page's own script (tools.js). Every fixture is built here; no radio's data.

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { Worker } from "node:worker_threads";
import { detect, convertersFor, CONVERTERS } from "../static/js/flasher/codeplug.js";
import { makeBundle, CODEPLUG_SPAN } from "../static/js/flasher/backup.js";
import { CodeplugImage, TFTP_SIZE } from "../static/js/codeplug/image.js";
import { decode, encode, empty, newChannel, numberAll } from "../static/js/codeplug/model.js";
import { exportQdmr } from "../static/js/codeplug/qdmr.js";
import { RDT_MD380 } from "../static/js/codeplug/stock_tyt.js";
import { putFreq } from "../static/js/codeplug/fields.js";
import { openFile, saveBytes, tftpBytes } from "../static/js/editor/files.js";
import * as iddb from "../static/js/codeplug/iddb.js";
import { Stock, uv380 } from "./stockfix.mjs";

const NAMES = 60000;
const FLASH = 0x1000000;
const same = (a, b) => a.length === b.length && Buffer.compare(a, b) === 0;	// never deepEqual on whole images
const run = (id, bytes, name) => CONVERTERS.find((c) => c.id === id).convert(bytes, name);
const channels = (bytes) => decode(CodeplugImage.from(bytes)).channels.length;
const inFlash = (b, size = FLASH) => {
	const out = new Uint8Array(size).fill(0xFF);
	out.set(b);
	return out;
};

// A stock codeplug with more channels than RadioFoundry holds
function manyChannels() {
	const s = new Stock("tyt-uv380");
	for (let i = 1; i <= 1500; i++) s.channel(i, { name: `Channel ${i}`, mode: "fm", rx: 145000000, scan: 1 });
	return s.b;
}

// A RadioFoundry codeplug; names: with a DMR ID database that reaches past the codeplug span, in format N or C
function codeplug({ names = 0, format = "N", ...channel } = {}) {
	const m = empty();
	m.channels.push(newChannel({ name: "ONE", rxHz: 145000000, txHz: 145000000, ...channel }));
	numberAll(m);
	const img = encode(m);
	// format C is far smaller, so its names are long and all different
	const text = (i) => (format === "C" ? `${(i * 2654435761 % 2 ** 32).toString(36)} ${(i * 40503 + 7).toString(36)}q ${(i * 69069 % 2 ** 31).toString(36)}` : `N${i}`);
	if (names) iddb.write(img, Array.from({ length: names }, (_, i) => ({ id: 9000000 + i, text: text(i) })), { format, textLen: 16 });
	return img;
}

const backup = (data, kind = "rfoundry", what = "spi-flash", board = "dm1701") => makeBundle({ radio: { board, name: board }, firmware_now: { kind } },
	[{ file: "read.bin", what, addr: 0, data, complete: true }]);

// A stock DM-32UV data flash read (docs/spec/dm32-stock-codeplug.md) with two FM channels, one of them in a scan list
function dm32() {
	const out = new Uint8Array(0xC9000).fill(0xFF);
	const blocks = new Map([0x02, 0x04, 0x0F, 0x12, 0x42, 0x44, 0x5C, 0x67].map((id) => [id, new Uint8Array(0x1000).fill(id === 0x02 ? 0x5A : 0)]));
	blocks.get(0x67).fill(0xFF, 1, 0x10);
	const b = blocks.get(0x12);
	b[0] = 2;
	for (let n = 0; n < 2; n++) {
		const r = b.subarray(0x10 + 0x30 * n, 0x40 + 0x30 * n);
		r.set(new TextEncoder().encode(`Channel ${n + 1}`));
		putFreq(r, 0x10, 145000000);
		putFreq(r, 0x14, 145000000);
		r[0x19] = n << 2;
		r.fill(0xFF, 0x21, 0x25);
	}
	let a = 0x2000;
	for (const [id, data] of blocks) {
		out.set(data, a);
		out[a + 0xFFF] = id;
		a += 0x1000;
	}
	return out;
}

const YAML = `---
version: 0.15.1
radioIDs:
  - dmr: {id: id1, name: Q0TST, number: 9990567}
channels:
  - fm:
      id: ch1
      name: A name that is too long
      rxFrequency: 145 MHz
      txFrequency: 145 MHz
encryptionKeys: []
scanLists:
  - {id: scan1, name: All, channels: [ch1]}
...
`;

test("a stock dump with 1500 channels: the editor's notes, for the image and for YAML", async () => {
	const dump = inFlash(manyChannels());
	const f = await openFile("dump.bin", dump);
	assert.equal(f.notes.find((x) => x.code === "too_many_channels").n, 476);
	const img = await run("stock-to-rfoundry", dump, "dump.bin");
	assert.deepEqual(img.notes, f.notes);
	assert.equal(channels(img.data), 1024);
	assert.ok(same(img.data, f.image.bytes.subarray(0, CODEPLUG_SPAN)), "the image is the editor's");
	const yaml = await run("stock-to-yaml", dump, "dump.bin");
	assert.deepEqual(yaml.notes, [...f.notes, ...exportQdmr(decode(f.image)).notes]);
	// a backup taken before the stock codeplug was replaced takes the same way
	assert.deepEqual((await run("backup-to-image", await backup(dump))).notes, f.notes);
});

test("the MD-380 file and memory image, and the DM-32UV read and backup: the editor's notes", async () => {
	const s = new Stock("tyt-md380");
	s.channel(1, { name: "Scanned", mode: "fm", rx: 145000000, scan: 1 });
	const rdt = new Uint8Array(RDT_MD380).fill(0xFF);
	rdt.set(s.b, 549);
	for (const [id, bytes, name] of [["raw-to-rfoundry", s.b, "x.bin"], ["rdt-to-rfoundry", rdt, "x.rdt"]]) {
		const f = await openFile(name, bytes);
		assert.ok(f.notes.some((x) => x.code === "scan_lists"), id);
		const r = await run(id, bytes, name);
		assert.deepEqual(r.notes, f.notes, id);
		assert.ok(same(r.data, f.image.bytes.subarray(0, CODEPLUG_SPAN)), id);
	}
	const read = dm32();
	const f = await openFile("read.bin", read);
	assert.ok(f.notes.some((x) => x.code === "scan_lists"));
	const img = await run("dm32-stock-to-rfoundry", read, "read.bin");
	assert.deepEqual(img.notes, f.notes);
	assert.ok(same(img.data, f.image.bytes.subarray(0, CODEPLUG_SPAN)));
	assert.deepEqual((await run("dm32-stock-to-yaml", read, "read.bin")).notes, [...f.notes, ...exportQdmr(decode(f.image)).notes]);
	assert.deepEqual((await run("backup-to-image", await backup(read, "stock", "c7000-data", "dm32"))).notes, f.notes);
});

test("qdmr YAML in and out: what either side can't hold is noted", async () => {
	const toImage = await run("yaml-to-rfoundry", new TextEncoder().encode(YAML), "x.yaml");
	assert.deepEqual(toImage.notes.map((x) => x.code).sort(), ["scan_lists", "shortened"]);
	const img = codeplug({ useLocation: true, lat: 10.5, lon: 20.5 });
	const toYaml = await run("rfoundry-to-yaml", saveBytes(img), "x.bin");
	assert.deepEqual(toYaml.notes, exportQdmr(decode(img)).notes);
	assert.ok(toYaml.notes.some((x) => x.code === "location_rounded"));
});

test("a codeplug image to YAML: a DMR ID database, which the file can't hold, is noted with its size", async () => {
	for (const [names, format] of [[NAMES, "N"], [NAMES, "C"], [100, "N"], [0, "N"]]) {
		const r = await run("rfoundry-to-yaml", saveBytes(codeplug({ names, format })), "x.bin");
		assert.deepEqual(r.notes.filter((x) => x.code === "iddb_not_in_yaml"), names ? [{ code: "iddb_not_in_yaml", n: names }] : [], `${names} ${format}`);
	}
});

test("every converter that runs returns notes; a conversion that loses nothing returns none", async () => {
	const md = new Stock("tyt-md380");
	md.channel(1, { name: "ONE", mode: "fm", rx: 145000000 });
	const inputs = { "rfoundry-backup": await backup(inFlash(codeplug().bytes)), "tyt-stock": uv380().b, "tyt-raw": md.b,
		"dm32-stock": dm32(), "openfw-image": codeplug().bytes, yaml: new TextEncoder().encode(YAML) };
	inputs["tyt-rdt"] = new Uint8Array(RDT_MD380).fill(0xFF);
	inputs["tyt-rdt"].set(md.b, 549);
	for (const c of CONVERTERS.filter((x) => x.status === "ready")) {
		assert.ok(inputs[c.from], `${c.id}: no input in this test`);
		assert.ok(Array.isArray((await c.convert(inputs[c.from], "x")).notes), c.id);
	}
	assert.deepEqual((await run("backup-to-image", inputs["rfoundry-backup"])).notes, []);
});

for (const format of ["N", "C"]) {
	test(`a backup with a large ID database (format ${format}): every name is in the image`, async () => {
		const img = codeplug({ names: NAMES, format });
		assert.ok(iddb.extent(img.bytes) > CODEPLUG_SPAN, "the database passes the codeplug span");
		const r = await run("backup-to-image", await backup(inFlash(img.bytes)));
		assert.equal(iddb.readHeader(r.data).count, NAMES);
		assert.equal(iddb.read(r.data).length, NAMES);
		assert.ok(same(r.data, saveBytes(img)), "the bytes the editor saves");
		assert.deepEqual(r.notes, []);
	});
}

test("a backup that itself holds only part of the ID database says so", async () => {
	const img = codeplug({ names: NAMES });
	const r = await run("backup-to-image", await backup(img.bytes.slice(0, CODEPLUG_SPAN)));
	assert.deepEqual(r.notes, [{ code: "iddb_cut", n: 1 }]);
	assert.ok(same(r.data, img.bytes.subarray(0, CODEPLUG_SPAN)), "nothing is rewritten");
});

test("a backup without a large database gives the codeplug span, as before", async () => {
	const img = codeplug({ names: 100 });
	const r = await run("backup-to-image", await backup(inFlash(img.bytes)));
	assert.equal(r.name, "codeplug-dm1701.bin");
	assert.ok(same(r.data, img.bytes.subarray(0, CODEPLUG_SPAN)));
	assert.deepEqual(r.notes, []);
});

test("every file the editor saves is recognized and converts", async () => {
	for (const [what, img] of [["no database", codeplug()], ["format N", codeplug({ names: NAMES })], ["format C", codeplug({ names: NAMES, format: "C" })]]) {
		for (const [file, bytes] of [["codeplug-2026.bin", saveBytes(img)], ["codeplug.bin", tftpBytes(img)]]) {
			assert.equal(detect(bytes, file)?.id, "openfw-image", `${what}, ${file}`);
			const y = await run("rfoundry-to-yaml", bytes, file);
			assert.match(new TextDecoder().decode(y.data), /name: ONE/);
		}
	}
	assert.equal(tftpBytes(codeplug()).length, TFTP_SIZE);
	assert.equal(convertersFor("openfw-image")[0].status, "ready");
});

test("other files keep their format, whatever their size", () => {
	const big = (text, size) => {
		const b = new Uint8Array(size);
		b.set(new TextEncoder().encode(text));
		return b;
	};
	for (const size of [TFTP_SIZE, 0x130000, 0x200000]) {
		assert.equal(detect(big("OutSecurityBin", size), "x.bin").id, "stock-firmware");
		assert.equal(detect(big("DfuSe", size), "x.dfu").id, "dfuse");
		assert.equal(detect(big("---\n", size), "x.yaml").id, "yaml");
		assert.equal(detect(big("PK\u0003\u0004", size), "x.zip").id, "rfoundry-backup");
	}
	let x = 7;
	const noise = new Uint8Array(0x130000).map(() => (x = (x * 1103515245 + 12345) >>> 0) >>> 24);
	assert.equal(detect(noise, "noise.bin"), null);
	assert.equal(detect(codeplug().bytes.slice(0, TFTP_SIZE - 1), "short.bin"), null);
});

// --- The page (tools.js) ---

// Runs in a worker, so each page gets its own catalog: picks the file, clicks the buttons numbered in clicks (together:
// without waiting for the one before), gives the text shown after each and the names downloaded
const PAGE = `
import { parentPort, workerData as w } from "node:worker_threads";
class El {
	constructor(tag) { Object.assign(this, { tag, kids: [], on: {}, own: "" }); }
	set textContent(v) { this.kids = []; this.own = v; }
	get textContent() { return [this.own, ...this.kids.map((k) => k.textContent)].filter(Boolean).join("\\n"); }
	append(...k) { this.kids.push(...k.map((x) => (x instanceof El ? x : Object.assign(new El("#text"), { own: String(x) })))); }
	replaceChildren(...k) { this.own = ""; this.kids = []; this.append(...k); }
	addEventListener(ev, f) { this.on[ev] = f; }
	all() { return [this, ...this.kids.flatMap((k) => k.all())]; }
	async click() { if (this.tag === "a") saved.push(this.download); else await this.on.click(); }
}
const saved = [];
const ids = { i18n: new El("script"), "convert-file": new El("input"), "convert-result": new El("div") };
ids.i18n.own = w.strings;
globalThis.document = { documentElement: { lang: w.lang }, getElementById: (id) => ids[id] || null, createElement: (t) => new El(t) };
URL.createObjectURL = () => "blob:x";
URL.revokeObjectURL = () => {};
await import(w.script);
ids["convert-file"].files = [{ name: w.name, arrayBuffer: async () => w.bytes.buffer }];
await ids["convert-file"].on.change();
const out = ids["convert-result"];
const text = [];
const button = (i) => out.all().filter((e) => e.tag === "button")[i];
if (w.together) await Promise.all(w.clicks.map((i) => button(i).click()));
for (const i of w.clicks) {
	if (w.together) { text.push(out.textContent); continue; }
	await button(i).click();
	text.push(out.textContent);
}
parentPort.postMessage({ text, saved });
process.exit(0);
`;

function openPage({ prefixes, name, bytes, clicks, together = false, lang = "en" }) {
	const cat = JSON.parse(readFileSync(new URL(`../i18n/${lang}.json`, import.meta.url), "utf8"));
	const strings = JSON.stringify(Object.fromEntries(Object.entries(cat).filter(([k]) => prefixes.some((p) => k.startsWith(p)))));
	return new Promise((resolve, reject) => {
		const w = new Worker(new URL(`data:text/javascript,${encodeURIComponent(PAGE)}`), {
			workerData: { strings, lang, name, bytes: bytes.slice(), clicks, together, script: new URL("../static/js/tools.js", import.meta.url).href } });
		w.once("message", resolve);
		w.once("error", reject);
		w.once("exit", () => reject(new Error("the page ended without an answer")));
	});
}

const TOOLS = ["tools.", "flash.convert."];	// a page without the editor's note texts
// the keys the site build gives the page
const BUILT = JSON.parse(`[${/def tools_page[^]*?i18n\.subset\(lang, \(([^)]*)\)/.exec(
	readFileSync(new URL("../rfoundrysite/build.py", import.meta.url), "utf8"))[1]}]`);
const RAW_KEY = /\b(?:tools|editor)\.[a-z_]+\./;

test("the page says parts were left out, in every language, and never shows a text key", async () => {
	const bytes = inFlash(manyChannels(), 0x200000);
	for (const lang of ["en", "es", "it", "zh"]) {
		const cat = JSON.parse(readFileSync(new URL(`../i18n/${lang}.json`, import.meta.url), "utf8"));
		const p = await openPage({ prefixes: TOOLS, name: "dump.bin", bytes, clicks: [0, 0], lang });
		assert.deepEqual(p.saved, ["dump-rfoundry.bin", "dump-rfoundry.bin"]);
		assert.ok(cat["tools.convert.left_out_unlisted"], lang);
		// a second click replaces the first one's text
		for (const text of p.text) assert.equal(text.split(cat["tools.convert.left_out_unlisted"]).length, 2, lang);
		assert.doesNotMatch(p.text[1], RAW_KEY);
	}
});

test("two quick clicks show the warning once", async () => {
	const p = await openPage({ prefixes: TOOLS, name: "dump.bin", bytes: inFlash(manyChannels(), 0x200000), clicks: [0, 0], together: true });
	assert.equal(p.saved.length, 2);
	assert.equal(p.text[1].match(/left out/g).length, 1);
});

test("the page as the site builds it lists each loss, in every language", async () => {
	const bytes = inFlash(manyChannels(), 0x200000);
	for (const lang of ["en", "es", "it", "zh"]) {
		const cat = JSON.parse(readFileSync(new URL(`../i18n/${lang}.json`, import.meta.url), "utf8"));
		const p = await openPage({ prefixes: BUILT, name: "dump.bin", bytes, clicks: [0], lang });
		const note = cat["editor.qdmr.note.too_many_channels.other"].replace("{n}", "476");
		assert.ok(p.text[0].includes(`${cat["tools.convert.left_out"]}\n${note}\n`), lang);
		assert.doesNotMatch(p.text[0], RAW_KEY);
	}
});

test("the page tells of a cut ID database, and says nothing when nothing was lost", async () => {
	const img = codeplug({ names: NAMES });
	const en = JSON.parse(readFileSync(new URL("../i18n/en.json", import.meta.url), "utf8"));
	const cut = await openPage({ prefixes: TOOLS, name: "b.zip", bytes: await backup(img.bytes.slice(0, CODEPLUG_SPAN)), clicks: [0] });
	assert.ok(cut.text[0].includes(en["tools.convert.note.iddb_cut"]));
	const whole = await openPage({ prefixes: TOOLS, name: "b.zip", bytes: await backup(inFlash(img.bytes)), clicks: [0] });
	assert.doesNotMatch(whole.text[0], /left out|missing/);
	assert.deepEqual(whole.saved, ["codeplug-dm1701.bin"]);
	const yaml = await openPage({ prefixes: TOOLS, name: "x.bin", bytes: saveBytes(img), clicks: [0] });
	assert.match(yaml.text[0], /DMR ID database \(60,000 names\)/);
	assert.doesNotMatch(yaml.text[0], RAW_KEY);
});
