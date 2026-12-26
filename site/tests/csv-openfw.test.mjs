// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// CSV files exported by the open-firmware CPS, in the Codeplug Editor (static/js/codeplug/csv.js). Headers and values are
// those of that CPS's guide, "CSV Export and Import Features". The records are made up.

import { test } from "node:test";
import assert from "node:assert/strict";
import { empty, newChannel } from "../static/js/codeplug/model.js";
import { detect, importTable, importAll, exportAll, stringify } from "../static/js/codeplug/csv.js";

const members = (word, n, names) => Array.from({ length: n }, (_, i) => (names ? names[i] ?? "" : `${word}${i + 1}`));
const CHANNEL_HEAD = ["Channel Number", "Channel Name", "Channel Type", "Rx Frequency", "Tx Frequency", "Bandwidth (kHz)", "Colour Code",
	"Timeslot", "Contact", "TG List", "DMR ID", "TS1_TA_Tx", "TS2_TA_Tx ID", "RX Tone", "TX Tone", "Squelch", "Power", "Rx Only", "Zone Skip",
	"All Skip", "TOT", "VOX", "No Beep", "No Eco", "APRS", "Latitude", "Longitude", "Use Location"];
const end = ["No", "No", "No", "180", "Off", "No", "No", "None", "0", "0", "No"];
const dmr = (n, name, over = {}) => [n, name, "Digital", "\t439.15000", "\t434.15000", "", "7", "2", over.contact ?? "None", over.list ?? "None",
	over.id ?? "None", over.ta1 ?? "Off", over.ta2 ?? "Off", "", "", "", over.power ?? "Master", ...end];
const fm = (n, name, over = {}) => [n, name, "Analogue", `\t${over.rx ?? "146.90000"}`, "\t146.30000", over.bw ?? "25", "", "", "", "", "", "", "",
	over.rxTone ?? "None", over.txTone ?? "None", over.squelch ?? "Disabled", over.power ?? "P9", ...end];

const CONTACTS = stringify([["Contact Name", "ID", "ID Type", "TS Override"], ["World", "91", "Group", "2"], ["Local", "9", "Group", "Disabled"],
	["Echo", "9990", "Private", "1"], ["Everyone", "16777215", "AllCall", "Disabled"]]);
const LISTS = stringify([["TG List Name", ...members("Contact", 32)], ["Mixed", ...members("", 32, ["Local", "World"])], ["Empty", ...members("", 32, [])]]);
const channels = (...rows) => stringify([CHANNEL_HEAD, ...rows]);
const CHANNELS = channels(dmr(1, "Hotspot", { contact: "World", list: "Mixed", id: "1234567", ta1: "Text", ta2: "APRS+Text", power: "P5" }), dmr(2, "Simplex"),
	fm(5, "Repeater", { txTone: "91.5", rxTone: "D023N" }));
const zones = (...rows) => stringify([["Zone Name", ...members("Channel", 80)], ...rows.map(([name, ...ch]) => [name, ...members("", 80, ch)])]);
const DTMF = stringify([["Contact Name", "Code"], ["Gate", "12A#"]]);
const APRS = stringify([["APRS config Name", "SSID", "Via1", "Via1 SSID", "Via2", "Via2 SSID", "Icon table", "Icon", "Comment text", "Ambiguity", "Use position",
	"Latitude", "Longitude", "Baud rate setting"]]);
const load = (...files) => {
	const m = empty();
	return { m, out: files.map((f) => importTable(m, f)) };
};
const clean = (r) => assert.deepEqual([r.problems, r.unknown], [[], []], r.table);

test("each file is known by its header", () => {
	assert.deepEqual([CONTACTS, LISTS, DTMF, CHANNELS, zones()].map(detect), ["contacts", "rxLists", "dtmfContacts", "channels", "zones"]);
	assert.equal(detect(APRS), null, "the values of the APRS file are not documented");
});

test("contacts keep their call type and timeslot", () => {
	const { m, out } = load(CONTACTS);
	clean(out[0]);
	assert.deepEqual(m.contacts.map((c) => [c.name, c.id, c.type, c.timeslot]),
		[["World", 91, "group", 2], ["Local", 9, "group", 0], ["Echo", 9990, "private", 1], ["Everyone", 16777215, "all", 0]]);
});

test("a TG list takes its members from Contact1 to Contact32, in order", () => {
	const { m, out } = load(CONTACTS, LISTS);
	out.forEach(clean);
	assert.deepEqual(m.rxLists.map((l) => [l.name, l.contacts.map((c) => c.name)]), [["Mixed", ["Local", "World"]], ["Empty", []]]);
});

test("channels: Analogue and Digital, with no value lost", () => {
	const { m, out } = load(CONTACTS, LISTS, CHANNELS);
	out.forEach(clean);
	const [hot, simplex, rep] = m.channels;
	assert.deepEqual(m.channels.map((c) => c.number), [1, 2, 5]);
	assert.deepEqual([hot.mode, hot.rxHz, hot.txHz, hot.colorCode, hot.timeslot, hot.contact, hot.rxList, hot.dmrId, hot.aliasTs1, hot.aliasTs2, hot.power, hot.tot],
		["dmr", 439150000, 434150000, 7, 2, m.contacts[0], m.rxLists[0], 1234567, 2, 3, 5, 180]);
	assert.deepEqual([simplex.contact, simplex.rxList, simplex.aprs, simplex.dmrId, simplex.power, simplex.aliasTs1], [null, null, null, 0, 0, 0]);
	assert.deepEqual([rep.mode, rep.bw, rep.rxTone, rep.txTone, rep.squelch, rep.power, rep.rxOnly], ["fm", 25, "D023N", "91.5", 0, 9, false]);
});

test("every power and squelch word", () => {
	const powers = ["Master", ...Array.from({ length: 9 }, (_, i) => `P${i + 1}`), "-W+"], squelches = ["Disabled", "Open", "5%", "50%", "95%", "Closed"];
	const { m, out } = load(channels(...powers.map((power, i) => fm(i + 1, `P ${i}`, { power })), ...squelches.map((squelch, i) => fm(i + 20, `S ${i}`, { squelch }))));
	clean(out[0]);
	assert.deepEqual(m.channels.slice(0, 11).map((c) => c.power), [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
	assert.deepEqual(m.channels.slice(11).map((c) => c.squelch), [0, 1, 2, 11, 20, 21]);
});

test("a power or squelch word that isn't one is a problem", () => {
	const { out } = load(channels(...["P0", "P10", "Turbo"].map((power, i) => fm(i + 1, `P ${i}`, { power })),
		...["7%", "0%", "100%", "Loud"].map((squelch, i) => fm(i + 9, `S ${i}`, { squelch }))));
	assert.deepEqual(out[0].problems.map((p) => p.column), ["Power", "Power", "Power", "Squelch", "Squelch", "Squelch", "Squelch"]);
});

test("a zone takes its channels from Channel1 to Channel80, in order", () => {
	const { m, out } = load(CONTACTS, LISTS, CHANNELS, zones(["Home", "Repeater", "Hotspot"], ["None yet"], ["Away", "Simplex", "Lost"]));
	assert.deepEqual(m.zones.map((z) => [z.name, z.channels.map((c) => c.name)]), [["Home", ["Repeater", "Hotspot"]], ["None yet", []], ["Away", ["Simplex"]]]);
	assert.deepEqual(out[3].problems.map((p) => [p.row, p.column, p.code, p.params.name]), [[4, "Channels", "unknown_ref", "Lost"]]);
});

test("a zone with a name that several channels have lists it as a problem, never a guess", () => {
	const { m, out } = load(channels(fm(1, "Twin", { rx: "146.10000" }), fm(2, "Other"), fm(3, "Twin", { rx: "146.20000" })),
		zones(["Both", "Twin", "Other", "Twin"], ["One", "Twin", "Other"]));
	assert.deepEqual(m.zones.map((z) => z.channels.map((c) => c.number)), [[2], [2]]);
	assert.deepEqual(out[1].problems.map((p) => [p.row, p.code]), [[2, "ambiguous_ref"], [2, "ambiguous_ref"], [3, "ambiguous_ref"]]);
});

test("over a codeplug with channels, a row takes its number but never another channel's settings", () => {
	const m = empty();
	m.channels.push({ ...newChannel(), number: 1, name: "Old", sfr: true, sfrA: 3, dmo: true, toneBurst: true },
		{ ...newChannel(), number: 2, name: "Hotspot", noEco: true, roam: true });
	const [, same] = m.channels;
	clean(importTable(m, channels(dmr(1, "Hotspot"), fm(2, "Repeater"))));
	assert.deepEqual(m.channels.map((c) => [c.number, c.name, c.mode, c.sfr, c.sfrA, c.dmo, c.toneBurst]),
		[[1, "Hotspot", "dmr", false, 0, false, false], [2, "Repeater", "fm", false, 0, false, false]]);
	assert.equal(m.channels[0], same, "the channel of the same name is the one updated");
	assert.equal(same.roam, true);
});

test("a member whose name looks like a number is found by its name", () => {
	const { m, out } = load(channels(fm(1, "#2"), fm(2, "Other")), zones(["Z", "#2"]));
	clean(out[1]);
	assert.equal(m.zones[0].channels[0].number, 1);
});

test("a contact or TG list really named None is still found", () => {
	const { m } = load(stringify([["Contact Name", "ID", "ID Type", "TS Override"], ["None", "5", "Group", "Disabled"]]),
		stringify([["TG List Name", ...members("Contact", 32)], ["None", "None"]]), channels(dmr(1, "One")));
	assert.deepEqual([m.channels[0].contact, m.channels[0].rxList], [m.contacts[0], m.rxLists[0]]);
	assert.deepEqual(m.rxLists[0].contacts, [m.contacts[0]]);
});

test("a .zip of the folder imports in any order; the APRS file is left out", () => {
	const m = empty();
	const files = { "Zones.csv": zones(["Home", "Repeater", "Hotspot"]), "Channels.csv": CHANNELS, "APRS.csv": APRS, "DTMF.csv": DTMF, "TG_Lists.csv": LISTS, "Contacts.csv": CONTACTS };
	const { results, skipped } = importAll(m, Object.entries(files).map(([name, text]) => ({ name, text })));
	results.forEach(clean);
	assert.deepEqual(skipped, ["APRS.csv"]);
	assert.deepEqual(["contacts", "rxLists", "channels", "zones", "dtmfContacts"].map((t) => m[t].length), [4, 2, 3, 1, 1]);
	assert.deepEqual(m.zones[0].channels.map((c) => c.number), [5, 1]);
	// none of that CPS's words go into our own files
	const own = exportAll(m).map((f) => f.data).join("");
	for (const word of ["Analogue", "Digital", "Master", "P9", "AllCall", "Disabled", "Channel1", "Contact1"]) assert.ok(!own.includes(word), word);
});

test("a semicolon file with a decimal comma", () => {
	const semi = CHANNELS.replace(/(\d)\.(\d)/g, "$1#$2").replaceAll(",", ";").replaceAll("#", ",");
	const { m } = load(CONTACTS, LISTS, semi);
	assert.deepEqual(m.channels.map((c) => c.rxHz), [439150000, 439150000, 146900000]);
	assert.equal(m.channels[2].txTone, "91.5");
});

test("a file with a Channels column is read by it, whatever other columns it has", () => {
	const { m, out } = load(CHANNELS, "Name,Channel1,Channels\nHome,Simplex,Hotspot|Repeater\n");
	assert.deepEqual(m.zones[0].channels.map((c) => c.name), ["Hotspot", "Repeater"]);
	assert.deepEqual(out[1].unknown, ["Channel1"]);
});
