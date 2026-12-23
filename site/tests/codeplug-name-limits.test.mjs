// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Names a record can't hold as typed: Problems counts a name in the bytes it takes in the record, in every table, and
// names the characters the radio can't store (docs/spec/codeplug-native.md 2, Names).

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { decode, encode, empty, newChannel, newContact, numberAll, validate } from "../static/js/codeplug/model.js";
import { newSystem, identityKey } from "../static/js/codeplug/channelmodes.js";
import { SYSTEM_TYPES } from "../static/js/codeplug/modes.js";
import { importQdmr, exportQdmr } from "../static/js/codeplug/qdmr.js";
import { importChirp } from "../static/js/codeplug/chirp.js";
import { getName, nameBytes, fitName } from "../static/js/codeplug/fields.js";

// Every name in the model: where it is, the bytes its record has for it, how to read and set it
const PLACES = [
	["channels", "name", 16], ["zones", "name", 16], ["contacts", "name", 16], ["rxLists", "name", 16], ["dtmfContacts", "name", 16],
	["aprs", "name", 8], ["aprs", "comment", 23], ["systems", "name", 16],
	["general", "radioName", 8], ["general", "bootLine1", 16], ["general", "bootLine2", 16],
].map(([table, field, max]) => ({ table, field, max, of: (m) => (table === "general" ? m.general : m[table][0]) }));

function filled() {
	const m = empty();
	m.general.dmrId = 1;
	const contact = newContact({ name: "Group", id: 9 }), channel = newChannel({ name: "Channel" });
	m.contacts.push(contact);
	m.channels.push(channel);
	m.zones.push({ name: "Zone", channels: [channel], slot: null });
	m.rxLists.push({ number: null, name: "List", contacts: [contact] });
	m.dtmfContacts.push({ number: null, name: "Tones", code: "1" });
	m.aprs.push({ number: null, name: "Aprs", ssid: 0, lat: 0, lon: 0, path1: "", path2: "", symTable: "/", symCode: ">", comment: "", txHz: 0,
		baud300: false, useFixed: false, qsy: false, silent: false, ambiguity: 0 });
	m.systems.push(newSystem(m, 3, "System"));
	numberAll(m);
	return m;
}
const TEXT = ["too_long", "name_chars"];
// The problems about texts, and what a save and reopen leaves of the text
function put({ table, field, of }, text) {
	const m = filled();
	of(m)[field] = text;
	const found = validate(m).filter((p) => TEXT.includes(p.code)).map((p) => {
		assert.deepEqual([p.table, p.field, p.item], [table, field, table === "general" ? null : of(m)], text);
		return p;
	});
	return { found, kept: of(decode(encode(m)))[field] };
}

for (const place of PLACES) {
	const { table, field, max } = place;
	test(`${table} ${field}: a text that takes more than ${max} bytes is an error, one that fits is kept`, () => {
		const chinese = "北京业余无线电中继台频道名称测试", most = Math.floor(max / 3);
		for (const text of ["x".repeat(max), "é".repeat(max), chinese.slice(0, most) + "x".repeat(max - 3 * most), "?", "Café → 50° · …"]) {
			if (nameBytes(text) > max) continue;
			const { found, kept } = put(place, text);
			assert.deepEqual(found, [], text);
			assert.equal(kept, text);
		}
		for (const text of ["x".repeat(max + 1), chinese.slice(0, most + 1)]) {
			const { found, kept } = put(place, text);
			assert.deepEqual(found.map((p) => [p.level, p.code, p.params.max]), [["error", "too_long", max]], text);
			assert.notEqual(kept, text);
		}
	});

	test(`${table} ${field}: characters the radio can't store are a warning that names them`, () => {
		for (const [text, chars, stored] of [["Łódź", "Ł ź", "?ód?"], ["Αθήνα", "Α θ ή ν α", "?????"], ["ÿ?ÿ", "ÿ", "???"], ["📻 A", "📻", "? A"]]) {
			const { found, kept } = put(place, text);
			assert.deepEqual(found.map((p) => [p.level, p.code, p.params.chars]), [["warning", "name_chars", chars]]);
			assert.equal(kept, stored);
		}
	});
}

test("whatever bytes a stored name has, it isn't too long, and control bytes in it aren't named", () => {
	let s = 7;
	const byte = () => (s = (Math.imul(s, 1103515245) + 12345) >>> 0) >>> 24;
	const lead = [0xE4, 0xB8, 0xAD, 0xE0, 0x80, 0x90, 0x01];
	for (let i = 0; i < 20000; i++) {
		const b = Uint8Array.from({ length: 16 }, () => (byte() & 1 ? lead[byte() % lead.length] : byte()));
		const name = getName(b, 0, 16);
		assert.ok(nameBytes(name) <= 16, [...b].join());
	}
	const { found } = put(PLACES[0], "A\x01\x90B");
	assert.deepEqual(found, []);
});

test("every catalog has the problems' words and the fields' names", () => {
	for (const lang of ["en", "es", "it", "zh"]) {
		const words = JSON.parse(readFileSync(new URL(`../i18n/${lang}.json`, import.meta.url), "utf8"));
		for (const { field } of PLACES) assert.ok(words[`editor.field.${field}`], `${lang} ${field}`);
		assert.match(words["editor.problem.name_chars"] ?? "", /\{field\}.*\{chars\}/, lang);
		assert.match(words["editor.problem.too_long"], /\{field\}.*\{max\}/, lang);
	}
});

test("an import cuts a name at what its record holds, says so, and leaves nothing for Problems to refuse", () => {
	const name = "北京业余无线电台", bad = (m) => validate(m).filter((p) => p.code === "too_long");
	const y = empty(), yaml = importQdmr(y, [`version: 0.12.0`, `radioIDs:`, `  - dmr: {id: id1, name: ${name}, number: 1}`, `settings:`, `  defaultID: id1`,
		`  boot: {message1: ${name}, message2: ""}`, `contacts:`, `  - dmr: {id: c1, name: ${name}, type: GroupCall, number: 9}`,
		`  - dtmf: {id: c2, name: ${name}, number: "1"}`, `groupLists:`, `  - {id: g1, name: ${name}, contacts: [c1]}`, ``].join("\n"));
	assert.deepEqual([y.general.radioName, y.general.bootLine1, y.rxLists[0].name, y.dtmfContacts[0].name],
		["北京", "北京业余无", "北京业余无", "北京业余无"]);
	assert.deepEqual(bad(y), []);
	assert.equal(yaml.notes.find((n) => n.code === "shortened")?.n, 5);

	const m = empty();
	const chirp = importChirp(m, `Location,Name,Frequency,Duplex,Offset,Tone,rToneFreq,cToneFreq,DtcsCode,DtcsPolarity,Mode\n1,${name},446.00625,,0,,88.5,88.5,023,NN,NFM\n`, name);
	assert.equal(m.channels[0].name, "北京业余无");
	assert.deepEqual(bad(m), []);
	assert.equal(chirp.notes.find((n) => n.code === "shortened")?.n, 1);
});

test("fitName cuts between characters, never above the limit, and leaves what fits", () => {
	for (const [text, max, want] of [["北京业", 8, "北京"], ["abc", 3, "abc"], ["abcd", 3, "abc"], ["a北", 3, "a"], ["📻📻📻", 2, "📻📻"], ["", 8, ""]])
		assert.equal(fitName(text, max), want);
});

test("a system keeps its keys through its own YAML file, also with a name that is cut, and the cut is noted", () => {
	const m = empty(), s = newSystem(m, SYSTEM_TYPES.find((r) => identityKey(newSystem(m, r.id, "x")) == null).id, "北京业余无线电台");
	s.number = 1;
	s.secret = { raw: Uint8Array.of(1) };
	m.systems.push(s);
	const { notes } = importQdmr(m, exportQdmr(m).text);
	assert.equal(m.systems[0].name, "北京业余无");
	assert.ok(m.systems[0].secret, "the keys stay");
	assert.equal(notes.find((n) => n.code === "shortened")?.n, 1);
});

test("a very long text is cut without counting it again and again", () => {
	const start = performance.now();
	assert.equal(fitName("中".repeat(200000), 16), "中".repeat(5));
	assert.ok(performance.now() - start < 1000);
});
