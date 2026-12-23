// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Text that looks like a number in a qdmr YAML file: qdmr writes a channel named 145.500 and the DTMF code 0123 without
// quotes. Every text field keeps the file's characters; a number, a boolean and null stay what they are elsewhere.

import { test } from "node:test";
import assert from "node:assert/strict";
import { writeFileSync, readFileSync, mkdtempSync, rmSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { execFileSync, spawnSync } from "node:child_process";

import { empty, decode, encode } from "../static/js/codeplug/model.js";
import { parse } from "../static/js/codeplug/yaml.js";
import { importQdmr, exportQdmr } from "../static/js/codeplug/qdmr.js";

const NAMES = ["145.500", "0123", "007", "00", "1e5", "0x10", "0o17", "1.0", "+5", "-0", ".5", "9007199254740993", "yes",
	"no", "true", "True", "FALSE", "2024-01-02", "12:30", "1_000", ".inf", "Repeater 1", "北京"];

// One of everything, with the text s, plain, in every text field: in block style, or with each element in flow style
function file(s, inFlow) {
	const el = (type, o) => {
		const kv = Object.entries(o).map(([k, v]) => `${k}: ${v}`);
		if (inFlow) return `  - ${type ? `${type}: ` : ""}{${kv.join(", ")}}\n`;
		return type ? `  - ${type}:\n${kv.map((x) => `      ${x}\n`).join("")}` : `  - ${kv.join("\n    ")}\n`;
	};
	return "---\nversion: 0.15.1\n" +
		(inFlow ? `settings: {defaultID: id1, boot: {message1: ${s}, message2: ${s}}}\n`
			: `settings:\n  defaultID: id1\n  boot:\n    message1: ${s}\n    message2: ${s}\n`) +
		"radioIDs:\n" + el("dmr", { id: "id1", name: s, number: 9990567 }) +
		"contacts:\n" + el("dmr", { id: "cont1", name: s, type: "GroupCall", number: 9 }) + el("dtmf", { id: "cont2", name: s, number: s }) +
		"groupLists:\n" + el("", { id: "grp1", name: s, contacts: "[cont1]" }) +
		"channels:\n" + el("fm", { id: "ch1", name: s, rxFrequency: 441.3, txFrequency: "441.3 MHz", squelch: 5, rxOnly: true }) +
		el("dmr", { id: "ch2", name: s, rxFrequency: "441.5 MHz", colorCode: 7, contact: "cont1", rxOnly: false }) +
		"zones:\n" + el("", { id: "zone1", name: s, A: "[ch1, ch2]", B: "[]" }) +
		"positioning:\n" + el("aprs", { id: "aprs1", name: s, message: s, source: "Q0TST-7", path: `[${s}]` }) +
		`radioFoundry:\n  systems:\n    - {id: sys1, type: T3, name: ${s}, ownId: 1234}\n  modeSettings:\n    YSF: {callsign: ${s}}\n`;
}

const texts = (m) => ({
	radio: m.general.radioName, boot1: m.general.bootLine1, boot2: m.general.bootLine2, contact: m.contacts[0].name,
	dtmf: m.dtmfContacts[0].name, code: m.dtmfContacts[0].code, list: m.rxLists[0].name, fm: m.channels[0].name,
	dmr: m.channels[1].name, zone: m.zones[0].name, aprs: m.aprs[0].name, message: m.aprs[0].comment, path: m.aprs[0].path1,
	system: m.systems[0].name, callsign: Object.values(m.modeSettings).find((x) => "callsign" in x).callsign,
});
const wanted = (s) => ({
	radio: s.slice(0, 8), boot1: s, boot2: s, contact: s, dtmf: s, code: s.toUpperCase(), list: s, fm: s, dmr: s, zone: s,
	aprs: s.slice(0, 8), message: s, path: s.toUpperCase(), system: s, callsign: s,
});

for (const inFlow of [false, true]) {
	test(`import: every text field keeps the file's characters, ${inFlow ? "flow" : "block"} style`, () => {
		for (const s of NAMES) {
			const m = empty();
			const r = importQdmr(m, file(s, inFlow));
			assert.deepEqual(texts(m), wanted(s), s);
			assert.ok(r.notes.every((n) => n.code === "shortened"), `${s}: ${JSON.stringify(r.notes)}`);
			// and the fields that aren't text are still numbers and booleans
			const [fm, dmr] = m.channels;
			assert.deepEqual([fm.rxHz, fm.txHz, fm.squelch, fm.rxOnly, dmr.rxHz, dmr.colorCode, dmr.rxOnly], [441300000, 441300000, 10, true, 441500000, 7, false]);
			assert.deepEqual([m.general.dmrId, m.contacts[0].id, m.systems[0].ownId], [9990567, 9, 1234]);
		}
	});
}

test("import: a name tagged !!str keeps its characters too", () => {
	const m = empty();
	importQdmr(m, file("!!str 0123", true));
	assert.deepEqual([m.channels[0].name, m.dtmfContacts[0].code], ["0123", "0123"]);
});

test("import: a bare ~, null or nothing is no text; quoted, it is the text", () => {
	for (const s of ["~", "null", "Null", ""]) {
		const m = empty();
		m.general.bootLine1 = "Kept";
		importQdmr(m, file(s, false));
		assert.deepEqual([m.channels[0].name, m.dtmfContacts[0].code, m.systems[0].name, m.general.bootLine1], ["", "", "", "Kept"], JSON.stringify(s));
	}
	for (const s of ["~", "null", "Null", "yes", "0123"]) {
		for (const q of ['"', "'"]) {
			const m = empty();
			importQdmr(m, file(q + s + q, true));
			assert.deepEqual([m.channels[0].name, m.zones[0].name, m.general.bootLine1], [s, s, s]);
		}
	}
});

test("import: ids that look like numbers stay apart, and every reference finds its own", () => {
	const m = empty();
	const r = importQdmr(m, `settings: {defaultID: 01}
radioIDs:
  - dmr: {id: 1, name: One, number: 11}
  - dmr: {id: 01, name: Main, number: 22}
contacts:
  - dmr: {id: 7, name: C7, type: GroupCall, number: 7}
  - dmr: {id: 007, name: C007, type: GroupCall, number: 8}
groupLists:
  - {id: 1.0, name: L10, contacts: [007, 7]}
  - {id: 1, name: L1, contacts: [7]}
positioning:
  - aprs: {id: 1e1, name: A1e1, revert: 010}
  - aprs: {id: 10, name: A10, revert: 10}
channels:
  - fm: {id: 10, name: F10, rxFrequency: 441.1, aprs: 1e1}
  - fm: {id: 010, name: F010, rxFrequency: 441.2, aprs: 10}
  - dmr: {id: 0x10, name: D, rxFrequency: 441.5, contact: 007, groupList: 1.0, radioId: 1, radioFoundry: {mode: T3, system: 05, fallback: 010}}
  - dmr: {id: 16, name: E, rxFrequency: 441.6, contact: 7, groupList: 1, radioId: 01}
zones:
  - {id: 1, name: Z, A: [010, 0x10], B: [16]}
radioFoundry:
  systems:
    - {id: 5, type: T3, name: S5, fallback: 10}
    - {id: 05, type: T3, name: S05, fallback: 010}
`);
	assert.deepEqual(r.notes, []);
	const [f10, f010, d, e] = m.channels;
	assert.deepEqual([m.general.radioName, m.general.dmrId], ["Main", 22]);
	assert.deepEqual([d.contact.name, d.rxList.name, d.dmrId, e.contact.name, e.rxList.name, e.dmrId], ["C007", "L10", 11, "C7", "L1", 0]);
	assert.deepEqual(m.rxLists.map((l) => l.contacts.map((c) => c.name)), [["C007", "C7"], ["C7"]]);
	assert.deepEqual([f10.aprs.name, f010.aprs.name], ["A1e1", "A10"]);
	assert.deepEqual(m.aprs.map((a) => a.txHz), [441200000, 441100000]);
	assert.deepEqual(m.zones.map((z) => z.channels.map((c) => c.name)), [["F010", "D"], ["E"]]);
	assert.deepEqual([d.system.name, d.fallback.name], ["S05", "F010"]);
	assert.deepEqual(m.systems.map((s) => s.fallback.name), ["F10", "F010"]);
});

test("import: an element type that looks like a number is noted as unknown, not a crash", () => {
	for (const t of ["1e1", "0123", "true"]) {
		const m = empty();
		const r = importQdmr(m, `channels:\n  - {${t}: {id: a, name: A, rxFrequency: 441.3}}\n  - fm: {id: b, name: 007, rxFrequency: 441.3}\n`);
		assert.deepEqual(r.notes, [{ code: "channel_type", n: 1 }], t);
		assert.deepEqual(m.channels.map((c) => c.name), ["007"]);
	}
});

test("round trip: the editor's own file keeps every such text, and saves the same file again", () => {
	for (const s of NAMES) {
		const m = empty();
		importQdmr(m, file(s, false));
		const out = exportQdmr(m).text;
		const m2 = empty();
		importQdmr(m2, out);
		assert.deepEqual(texts(m2), texts(m), s);
		assert.equal(exportQdmr(m2).text, out, s);
	}
});

test("yaml: parse still resolves plain scalars unless asked for their text", () => {
	const y = "a: 0123\nb: [1e3, true, ~, x]\nc: {d: 1.50, e: '7'}\nf: !default 5\n";
	const v = parse(y), t = parse(y, { asText: true });
	assert.deepEqual([v.a, v.b, v.c, v.f.value], [123, [1000, true, null, "x"], { d: 1.5, e: "7" }, 5]);
	assert.deepEqual([t.a, t.b, t.c, t.f.value], ["0123", ["1e3", "true", null, "x"], { d: "1.50", e: "7" }, "5"]);
});

const DMRCONF = spawnSync("dmrconf", ["--version"], { encoding: "utf8" }).status === 0;

test("dmrconf: names and codes that look like numbers come back from the file qdmr itself writes", { skip: !DMRCONF && "dmrconf is not installed" }, () => {
	const names = NAMES.filter((s) => /^[\x20-\x7e]+$/.test(s));	// qdmr doesn't keep Chinese for this radio
	const m = empty();
	Object.assign(m.general, { dmrId: 9990567, radioName: "0042", bootLine1: "1.10", bootLine2: "0x10" });
	importQdmr(m, "contacts:\n" + names.map((s, i) => `  - dmr: {id: c${i}, name: "${s}", type: GroupCall, number: ${i + 1}}\n`).join("") +
		["0123", "00", "007"].map((s) => `  - dtmf: {id: d${s}, name: "${s}", number: "${s}"}\n`).join("") +
		"channels:\n" + names.map((s, i) => `  - fm: {id: ch${i}, name: "${s}", rxFrequency: 441.3}\n`).join("") +
		"zones:\n" + names.map((s, i) => `  - {id: z${i}, name: "${s}", A: [ch${i}], B: []}\n`).join(""));
	const dir = mkdtempSync(join(tmpdir(), "rfoundry-yaml-"));
	try {
		const at = (f) => join(dir, f);
		writeFileSync(at("a.yaml"), exportQdmr(m).text);
		execFileSync("dmrconf", ["encode", "-y", "-R", "openuv380", at("a.yaml"), at("a.dfu")], { stdio: "pipe" });
		execFileSync("dmrconf", ["decode", "-y", "-R", "openuv380", at("a.dfu"), at("b.yaml")], { stdio: "pipe" });
		const theirs = readFileSync(at("b.yaml"), "utf8");
		assert.match(theirs, /name: 145\.500$/m, "qdmr writes it without quotes");
		const q = empty();
		importQdmr(q, theirs);
		const ours = decode(encode(m));
		for (const t of ["channels", "contacts", "zones", "dtmfContacts"]) assert.deepEqual(q[t].map((x) => x.name), ours[t].map((x) => x.name), t);
		assert.deepEqual(q.dtmfContacts.map((d) => d.code), ["0123", "00", "007"]);
		assert.deepEqual([q.general.radioName, q.general.bootLine1, q.general.bootLine2], ["0042", "1.10", "0x10"]);
	} finally {
		rmSync(dir, { recursive: true, force: true });
	}
});
