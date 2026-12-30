// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The .rdt files of the AT-D578UV's CPS (docs/spec/d578uv-stock-codeplug.md) through the production opener, as the editor
// loads them, and in the page. Every file is built here, part by part. The positions are written out from the spec, not
// taken from the reader's layout, and no sample's bytes or names are here.

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { openFile } from "../static/js/codeplug/open.js";
import { decode, validate } from "../static/js/codeplug/model.js";
import { read as readIds } from "../static/js/codeplug/iddb.js";
import { formatName } from "../static/js/codeplug/detect.js";
import { openEditor, pageTest } from "./editorpage.mjs";

const ascii = (s) => [...s].map((c) => c.charCodeAt(0));
const le = (v, w) => Array.from({ length: w }, (_, i) => Math.floor(v / 256 ** i) % 256);
const text = (s, max = Infinity) => (s.length < max ? [...ascii(s), 0] : ascii(s));
const zeros = (n) => Array(n).fill(0);
const set = (bytes, at) => Object.entries(at).reduce((b, [o, v]) => (b.splice(Number(o), [v].flat().length, ...[v].flat()), b), bytes);
// texts of 7-bit letters, each closed by a letter 0, lowest bits first
const packed = (texts) => {
	const bits = texts.flatMap((s) => [...ascii(s), 0]).flatMap((c) => Array.from({ length: 7 }, (_, i) => (c >> i) & 1)), out = zeros(Math.ceil(bits.length / 8));
	bits.forEach((b, i) => (out[i >> 3] |= b << (i & 7)));
	return out;
};
const numbered = (recs, w = 1) => [...le(recs.length, w), ...recs.flat()];

// A file as the CPS makes it, with nothing in its lists. Each member is a part of it, or a list's records
class File {
	n3 = set([...ascii("D578UV"), ...zeros(13)], { 10: ascii("V111"), 14: 1 });
	n5 = set(zeros(11), { 6: 0x0D });
	n4 = ""; n105 = ""; n107 = "";
	tone5 = []; n10 = [0]; n13 = [0]; encode5 = []; n20 = [0, 0]; dtmf = []; n24 = [0]; n26 = [0]; n28 = [0]; n30 = [0]; n32 = zeros(6); encode2 = [];
	n38 = set(zeros(61), { 37: [1, 1] });
	boot1 = ""; password = ""; boot2 = ""; n43 = zeros(75); n44 = zeros(4); state = []; hotkeys = [];
	channels = []; ids = []; zones = []; hidden = []; scans = []; book = []; contacts = []; tail80 = 0; people = []; tail83 = 0; friends = []; sms = [];
	fm = []; lists = []; keys = []; offsets = []; decode2 = []; n104 = zeros(100);
	n106 = zeros(22); call = ""; ssid = 0; path = ""; symbol = "/>"; comment = ""; n114 = [0, 0]; roam = []; roamZones = [];
	n122 = set(zeros(17354), Object.fromEntries(Array.from({ length: 255 }, (_, i) => [524 + 66 * i, 0x30])));
	am = []; amNames = [];
	n127 = set(zeros(3194), { ...Object.fromEntries(Array.from({ length: 255 }, (_, i) => [385 + 11 * i, 0x30])), 3189: ascii("V1053") });

	// line n on 145.12345 / 144.52345 MHz, analog, everything else 0 or none
	channel(n, name, a = {}, c = {}) {
		this.channels.push([...set(zeros(48), { 0: le(n - 1, 2), 2: le(14512345, 4), 6: 2, 7: le(60000, 4), 12: 2, 26: [0xCF, 0x09], 34: 255, ...a }), ...text(name, 16),
			...set(zeros(32), { 12: 13, ...c })]);
		return this;
	}
	contact(n, name, id, bits = 0x10, more = []) {
		this.contacts.push([...le(id, 3), ...le(n, 2), bits, ...packed(Object.assign([name, "", "", "", "", ""], more))]);
		return this;
	}
	person(n, id, texts, bits = 0) { return this.people.push([...le(id, 3), ...le(n, 2), bits, ...packed(texts)]), this; }
	id(n, id, name) { return this.ids.push([n - 1, ...le(id, 3), ...text(name, 26)]), this; }
	list(n, name, members) { return this.lists.push([n - 1, ...text(name), members.length, ...members.flatMap((m) => le(m - 1, 2))]), this; }
	zone(n, name, members, hidden = 0) {
		this.zones.push([n - 1, members.length, ...members.flatMap((m) => le(m - 1, 2)), 0, 0, 0, 0, ...text(name, 16)]);
		return this.hidden.push(hidden), this;
	}
	m(n, digits) { return this.dtmf.push([n - 1, digits.length, ...text(digits)]), this; }
	part(name, at) { return set(this[name], at), this; }
	with(more) { return Object.assign(this, more); }

	get b() {
		const block = (recs, w, tail) => [...le(recs.flat().length + 1, w), ...recs.flat(), tail];
		const rest = [
			...this.n3, ...text(this.n4, 7), ...this.n5, ...numbered(this.tone5), ...this.n10, ...this.n13, ...numbered(this.encode5), ...this.n20, ...numbered(this.dtmf), ...this.n24, ...this.n26,
			...this.n28, ...this.n30, ...this.n32, ...ascii("000"), ...zeros(12), ...numbered(this.encode2), ...this.n38, ...text(this.boot1, 14), ...text(this.password, 8), ...zeros(9),
			...text(this.boot2, 14), ...this.n43, ...this.n44, ...numbered(this.state), ...numbered(this.hotkeys), ...numbered(this.channels, 2), ...numbered(this.ids),
			...numbered(this.zones), ...this.hidden, ...numbered(this.scans), ...numbered(this.book), ...block(this.contacts, 3, this.tail80), ...block(this.people, 4, this.tail83),
			...numbered(this.friends, 2), ...numbered(this.sms), ...numbered(this.fm), ...numbered(this.lists), ...numbered(this.keys), ...numbered(this.offsets), ...numbered(this.decode2),
			...this.n104, ...text(this.n105, 32), ...this.n106, ...text(this.n107, 6), 0, ...text(this.call, 6), this.ssid, ...text(this.path, 20), ...ascii(this.symbol), ...text(this.comment, 60), ...this.n114,
			...numbered(this.roam, 2), ...numbered(this.roamZones, 2), ...this.n122, ...numbered(this.am), ...this.amNames.flat(), ...this.n127,
		];
		return new Uint8Array([...ascii("V1053"), ...le(rest.length + 9 - 14, 4), ...rest]);
	}
}
const plain = () => new File().channel(1, "One");
const DIGITAL = { 11: 1 };
const HIGH = (hz) => ({ 2: le(hz / 10, 4) });

// The model the editor loads: decoded from the converted image. A plain file's notes are left out
async function open(f, name = "my.rdt") {
	const got = await openFile(name, f.b ?? f);
	assert.deepEqual([got.kind, got.from, got.board], ["converted", "rdt-d578uv", null]);
	const { cps_settings: always, ...notes } = Object.fromEntries(got.notes.map((x) => [x.code, x.n])), m = decode(got.image);
	assert.equal(always, 1);
	assert.deepEqual(validate(m).filter((x) => x.level === "error"), []);
	if (notes.tot_off === m.channels.length) delete notes.tot_off;
	return { m, image: got.image, counts: got.counts, notes };
}
const refused = (f, code, where = /./, name = "my.rdt") => assert.rejects(openFile(name, f.b ?? f), (e) => {
	assert.deepEqual([e.code, where.test(e.params?.rdt ?? "x")], [code, true], `${e.code} ${e.message} ${e.params?.rdt}, not ${code} ${where}`);
	return true;
});
const pick = (x, keys) => Object.fromEntries(keys.map((k) => [k, x[k]]));
const one = async (a, c, more = {}) => {
	const { m, notes } = await open(new File().with(more).channel(1, "One", a, c));
	return [m.channels[0], notes];
};

test("an analog channel: every field", async () => {
	const { m, notes, counts } = await open(new File().part("n38", { 4: 3 }).channel(7, "ABCDEFGHIJKLMNOP", { 6: 1, 7: le(760000, 4), 12: 3, 13: 1, 15: 1, 18: [1, 9], 22: [2, 0, 0o23, 0], 33: 1 }));
	assert.deepEqual(pick(m.channels[0], ["number", "name", "mode", "rxHz", "txHz", "power", "tot", "bw", "rxTone", "txTone", "rxOnly", "contact", "rxList", "aprs", "dmrId", "dmo", "aliasTs1"]),
		{ number: 7, name: "ABCDEFGHIJKLMNOP", mode: "fm", rxHz: 145123450, txHz: 152723450, power: 10, tot: 90, bw: 25, rxTone: "88.5", txTone: "D023N", rxOnly: true, contact: null,
			rxList: null, aprs: null, dmrId: 0, dmo: false, aliasTs1: 0 });
	assert.deepEqual([notes, counts], [{}, { channels: 1, contacts: 0, rxLists: 0, zones: 0 }]);
	const [c, none] = await one({ 6: 0 });
	assert.deepEqual([c.txHz, c.power, c.bw, c.rxTone, c.txTone, c.rxOnly, c.tot, none], [145123450, 9, 12.5, "", "", false, 0, {}]);
	assert.deepEqual(await Promise.all([0, 1, 2, 3].map(async (p) => (await one({ 12: p }))[0].power)), [3, 6, 9, 10]);
	assert.equal((await one({ 6: 2 }))[0].txHz, 144523450);
});

test("tones: the ends of both tables, DCS normal and inverted", async () => {
	for (const [bytes, tone] of [[[1, 0], "62.5"], [[1, 1], "67.0"], [[1, 50], "254.1"], [[2, 0, 0, 0], "D000N"], [[2, 0, 0xFF, 1], "D777N"], [[2, 0, 0o23, 2], "D023I"], [[2, 0, 0xFF, 3], "D777I"]]) {
		const [c] = await one({ 18: bytes, 22: bytes, 33: 1 });
		assert.deepEqual([c.rxTone, c.txTone], [tone, tone]);
	}
	// the bytes of the kind that isn't chosen mean nothing
	assert.deepEqual((await one({ 18: [0, 99, 255, 255], 22: [0, 99, 255, 255] }))[0].rxTone, "");
});

test("the receive tone is kept where the Squelch Mode uses it", async () => {
	const at = (signal, type = 0) => Promise.all([0, 1, 2, 3, 4].map(async (mode) => {
		const [c, { mixed_type: mixed, ...notes }] = await one({ 11: type, 18: [1, 9], 33: mode, 36: signal });
		return [c.rxTone, notes];
	}));
	const none = ["", { squelch_tone: 1 }], both = ["88.5", { signaling: 1 }], lost = ["", { squelch_tone: 1, signaling: 1 }];
	// without an Optional Signal, the modes that go by it are Carrier
	assert.deepEqual(await at(0), [none, ["88.5", {}], none, none, none]);
	assert.deepEqual(await at(1), [lost, both, lost, both, both]);
	// an analog channel that also receives digital has no Optional Signal of its own, but a Squelch Mode that goes by one
	assert.deepEqual(await at(1, 2), [none, ["88.5", {}], lost, both, both]);
	// CTCSS/DCS without a tone: nothing is lost
	assert.deepEqual((await one({ 33: 1 }))[1], {});
});

test("a digital channel: every field, and none of the analog ones", async () => {
	const f = new File().id(1, 1111111, "Q0TST").id(4, 2222222, "Q0TST-2").contact(1, "Local", 9).contact(300, "Wide", 91).list(76, "Last list", [300])
		.channel(1, "Digital", { ...DIGITAL, 13: 1, 18: [1, 9], 22: [1, 9], 28: le(299, 2), 30: 3, 35: 76, 40: 15, 41: 1 }, { 2: 1, 26: 1 })
		.channel(2, "Own ID", { ...DIGITAL, 40: 1 }, { 17: 1 });
	const { m, notes } = await open(f), [c, d] = m.channels;
	assert.deepEqual([c.mode, c.colorCode, c.timeslot, c.contact.name, c.rxList.name, c.dmrId, c.dmo, c.aliasTs1, c.aliasTs2], ["dmr", 15, 2, "Wide", "Last list", 2222222, true, 2, 2]);
	assert.deepEqual([c.bw, c.rxTone, c.txTone], [12.5, "", ""]);
	assert.deepEqual([d.colorCode, d.timeslot, d.contact.name, d.rxList, d.dmrId, d.dmo, d.aliasTs1], [1, 1, "Local", null, 0, false, 0]);
	assert.deepEqual(notes, { radio_ids: 1 });
	// direct mode only with both of its bytes, as the CPS's window shows it
	const dmo = async (mode, simplex) => (await open(new File().id(1, 1, "").contact(1, "A", 9).channel(1, "One", DIGITAL, { 2: simplex, 17: mode }))).m.channels[0].dmo;
	assert.deepEqual([await dmo(0, 0), await dmo(1, 0), await dmo(2, 1), await dmo(3, 1)], [false, false, false, false]);
	// what a digital channel's bytes say is ignored on an analog one
	const [a, none] = await one({ 28: [9, 9], 30: 9, 35: 9, 40: 99, 41: 9 }, { 2: 9, 17: 9, 26: 9 });
	assert.deepEqual([a.contact, a.rxList, a.dmrId, a.colorCode, a.timeslot, none], [null, null, 0, 0, 1, {}]);
});

test("a channel for both kinds becomes the kind it transmits", async () => {
	const { m, notes } = await open(new File().id(1, 1, "").contact(1, "A", 9).channel(1, "A+D", { 11: 2 }).channel(2, "D+A", { 11: 3 }));
	assert.deepEqual([m.channels.map((c) => c.mode), notes], [["fm", "dmr"], { mixed_type: 2 }]);
	// the CPS greys Band Width for these types, and the file's value is kept where the channel transmits analog
	const wide = await open(new File().id(1, 1, "").contact(1, "A", 9).channel(1, "A+D", { 11: 2, 13: 1 }).channel(2, "D+A", { 11: 3, 13: 1 }).channel(3, "D", { 11: 1, 13: 1 }));
	assert.deepEqual([wide.m.channels.map((c) => c.bw), wide.notes], [[25, 12.5, 12.5], { mixed_type: 2 }]);
});

test("Talk Around and Reverse, and both together, where it isn't known what the radio does", async () => {
	const RX = 145123450, TX = 144523450, tones = { 18: [1, 9, 0, 0, 1, 13], 33: 1 };
	const at = async (a) => {
		const [c, notes] = await one({ ...tones, ...a });
		return [c.rxHz, c.txHz, c.rxTone, c.txTone, c.rxOnly, notes];
	};
	assert.deepEqual(await at({}), [RX, TX, "88.5", "100.0", false, {}]);
	assert.deepEqual(await at({ 17: 1 }), [RX, RX, "88.5", "88.5", false, { talkaround: 1 }]);
	assert.deepEqual(await at({ 14: 1 }), [TX, RX, "100.0", "88.5", false, { reverse: 1 }]);
	assert.deepEqual(await at({ 14: 1, 17: 1 }), [RX, TX, "88.5", "100.0", true, { around_unclear: 1 }]);
	// however far apart the frequencies are: 10 Hz, and 300 MHz in both directions
	for (const d of [1, 30000000]) assert.deepEqual(await at({ 6: 1, 7: le(d, 4), 17: 1 }), [RX, RX, "88.5", "88.5", false, { talkaround: 1 }]);
	assert.deepEqual((await at({ 2: le(44512345, 4), 7: le(30000000, 4), 17: 1 })).slice(0, 2), [445123450, 445123450]);
	// the tone that isn't used for receiving still goes out with Talk Around
	assert.deepEqual(await at({ 17: 1, 33: 0 }), [RX, RX, "", "88.5", false, { talkaround: 1, squelch_tone: 1 }]);
	// the frequencies are equal, and only the tones differ
	assert.deepEqual(await at({ 6: 0, 17: 1 }), [RX, RX, "88.5", "88.5", false, { talkaround: 1 }]);
	assert.deepEqual(await at({ 6: 0, 14: 1 }), [RX, RX, "100.0", "88.5", false, { reverse: 1 }]);
	for (const a of [{ 17: 1 }, { 14: 1 }, { 14: 1, 17: 1 }]) assert.deepEqual((await one({ ...a, 6: 0 }))[1], {});
});

test("Reverse is a setting of channels that transmit analog: a tick left on a digital one changes nothing", async () => {
	const RX = 145123450, TX = 144523450;
	const at = async (type, a) => {
		const { m, notes } = await open(new File().id(1, 1, "").contact(1, "A", 9).channel(1, "One", { 11: type, ...a }));
		return [m.channels[0].rxHz, m.channels[0].txHz, m.channels[0].rxOnly, notes];
	};
	assert.deepEqual(await at(1, { 14: 1 }), [RX, TX, false, { channel_options: 1 }]);
	assert.deepEqual(await at(3, { 14: 1 }), [RX, TX, false, { mixed_type: 1, channel_options: 1 }]);
	assert.deepEqual(await at(1, { 14: 9 }), [RX, TX, false, { channel_options: 1 }]);
	assert.deepEqual(await at(2, { 14: 1 }), [TX, RX, false, { mixed_type: 1, reverse: 1 }]);
	// with Talk Around on too, it isn't known whether the radio looks at the tick: receive-only for every type
	for (const [type, more] of [[0, {}], [1, { channel_options: 1 }], [2, { mixed_type: 1 }], [3, { mixed_type: 1, channel_options: 1 }]]) {
		assert.deepEqual(await at(type, { 14: 1, 17: 1 }), [RX, TX, true, { ...more, around_unclear: 1 }], `type ${type}`);
		assert.deepEqual(await at(type, { 17: 1 }), [RX, RX, false, { ...(type > 1 && { mixed_type: 1 }), talkaround: 1 }], `type ${type}`);
		// on one frequency, there is nothing to tell apart
		assert.deepEqual(await at(type, { 6: 0, 14: 1, 17: 1 }), [RX, RX, false, more], `type ${type}`);
	}
	await refused(new File().id(1, 1, "").contact(1, "A", 9).channel(1, "One", { 11: 1, 14: 9, 17: 1 }), "rdt_unknown", /^Channel 1: Reverse$/);
});

test("a channel that would transmit outside the range of the frequency mode is receive-only", async () => {
	const V = [136, 174], U = [400, 480], ranges = {
		0: [V, U], 1: [V, U], 2: [[144, 146], [430, 440]], 3: [[144, 146], [430, 440]], 4: [[144, 146], [434, 438]], 5: [[144, 146], [434, 447]], 7: [[144, 148], [420, 450]],
		8: [V, [400, 470]], 10: [[144, 148], [430, 450]], 11: [V, [400, 520]], 13: [V, [403, 470]], 16: [[144, 147], [430, 440]], 17: [V], 18: [[144, 148], [222, 225], [420, 450]],
	};
	for (const [mode, inside] of Object.entries(ranges)) {
		// both ends, and 10 Hz past them. Below 137 MHz every channel is receive-only
		const tx = [[138e6, inside[0][0] === 136], [390e6, false], [521e6, false], [435e6, inside.length > 1], ...inside.flatMap(([low, high]) => [[high * 1e6, true], [high * 1e6 + 10, false], ...(low > 136 ? [[low * 1e6, true], [low * 1e6 - 10, false]] : [])])];
		const f = new File().part("n3", { 8: Number(mode) });
		tx.forEach(([hz], i) => f.channel(i + 1, `Ch ${i}`, { 6: hz < 300e6 ? 2 : 1, 2: le(30000000, 4), 7: le(Math.abs(hz - 300e6) / 10, 4) }));
		const { m, notes } = await open(f);
		assert.deepEqual(m.channels.map((c) => [c.txHz, c.rxOnly]), tx.map(([hz, ok]) => [hz, !ok]), `mode ${mode}`);
		assert.deepEqual(notes, { tx_range: tx.filter(([, ok]) => !ok).length });
	}
	for (let mode = 0; mode < 256; mode++) if (!ranges[mode]) await refused(plain().part("n3", { 8: mode }), "rdt_unknown", /^frequency mode$/);

	// what counts is the frequency it transmits on in the end, and only a channel that could transmit is counted
	const { m, notes } = await open(new File().part("n3", { 8: 3 }).channel(1, "Around", { 6: 1, 7: le(600000, 4), 17: 1 }).channel(2, "Reverse", { ...HIGH(152000000), 6: 2, 7: le(700000, 4), 14: 1 })
		.channel(3, "Prohibited", { 6: 1, 7: le(600000, 4), 15: 1 }).channel(4, "Tower", { ...HIGH(125000000), 6: 0 }));
	assert.deepEqual([m.channels.map((c) => c.rxOnly), notes], [[false, true, true, true], { talkaround: 1, reverse: 1, tx_range: 1, listen_only: 1 }]);
});

test("frequencies: receive-only bands, and none at all", async () => {
	const { m, notes } = await open(new File().channel(1, "Tower", { ...HIGH(136500000), 6: 1 }).channel(2, "TX low", { 7: le(1000000, 4) }).channel(3, "Zero", HIGH(0))
		.channel(4, "Below 0", { 7: le(14512345, 4) }).channel(5, "Good").zone(1, "Zone", [3, 1, 5]));
	assert.deepEqual(m.channels.map((c) => [c.number, c.name, c.rxHz, c.txHz, c.rxOnly]),
		[[1, "Tower", 136500000, 136500000, true], [2, "TX low", 145123450, 135123450, true], [5, "Good", 145123450, 144523450, false]]);
	assert.deepEqual([m.zones[0].channels.map((c) => c.name), notes], [["Tower", "Good"], { bad_frequency: 2, listen_only: 2 }]);
});

test("what a channel loses is counted once for each note", async () => {
	const other = {
		scan_lists: [[{ 34: 0 }]], busy_lock: [[{ 32: 1 }], [{ 32: 2 }]], signaling: [[{ 31: 1 }], [{ 36: 1 }]], encrypted: [[{}, { 11: 1 }]],
		channel_options: [16, 26, 27, 42, 43, 44, 46].map((o) => [{ [o]: 1 }]).concat([1, 3, 4, 7, 10, 12, 13, 14, 15, 16, 19, 20, 21, 22, 25, 31].map((o) => [{}, { [o]: 1 }])),
	};
	for (const [code, cases] of Object.entries(other)) for (const [a, c] of cases) assert.deepEqual((await one(a, c))[1], { [code]: 1 }, `${code} ${JSON.stringify([a, c])}`);
	assert.deepEqual((await one({ 42: 2 }))[1], {});	// another code for off
	assert.deepEqual((await one({ 31: 1, 32: 1, 36: 1 }, { 13: 1, 11: 1, 25: 1 }))[1], { busy_lock: 1, signaling: 1, encrypted: 1, channel_options: 1 });
	const dcdm = await open(new File().id(1, 1, "").contact(1, "A", 9).channel(1, "One", { ...DIGITAL, 33: 2 }, { 17: 2 }).channel(2, "Two", DIGITAL, { 17: 3 }));
	assert.deepEqual(dcdm.notes, { channel_options: 2 });
});

test("only what a channel of its type uses is counted as lost, not what is left over from another type", async () => {
	const at = async (type, a, c, more = {}) => {
		const { notes: { mixed_type: mixed, ...notes } } = await open(new File().id(1, 1, "").contact(1, "A", 9).part("n122", more).channel(1, "One", { 11: type, ...a }, c));
		return notes;
	};
	const ANALOG = 0, DMR = 1, ANALOG_BOTH = 2, DMR_BOTH = 3, all = [ANALOG, DMR, ANALOG_BOTH, DMR_BOTH];
	for (const [code, types, a, c] of [
		["busy_lock", [DMR, DMR_BOTH], { 32: 3 }], ["busy_lock", all, { 32: 2 }], ["busy_lock", all, { 32: 1 }],	// 3 is Off for a channel that transmits analog
		["encrypted", [DMR, DMR_BOTH], { 45: 1 }], ["encrypted", [DMR, DMR_BOTH], {}, { 18: 1 }], ["encrypted", [DMR, DMR_BOTH], {}, { 30: 1 }], ["encrypted", [ANALOG, ANALOG_BOTH], {}, { 11: 1 }],
		["signaling", [ANALOG], { 31: 1 }], ["signaling", [ANALOG], { 36: 1 }],
		// the numbers of tone codes that no Optional Signal uses, and the Squelch Mode of a digital channel
		...[37, 38, 39].map((o) => ["signaling", [], { [o]: 1 }]), ...[0, 23, 24].map((o) => ["signaling", [], {}, { [o]: 1 }]), ["signaling", [], { 33: 1 }],
	]) for (const type of all) assert.deepEqual(await at(type, a, c), types.includes(type) ? { [code]: 1 } : {}, `${code}, type ${type}, ${JSON.stringify([a, c])}`);
	// with Encryption Type on Extend Encryption, the CPS greys a number that is left in Digital Encryption
	assert.deepEqual([await at(DMR, {}, { 18: 1 }, { 469: 1 }), await at(DMR, { 45: 1 }, {}, { 469: 1 }), await at(DMR, {}, { 30: 1 }, { 469: 1 })], [{}, { encrypted: 1 }, { encrypted: 1 }]);
	// a digital channel reads no code of the analog Squelch Mode, and an analog one none of the digital fields
	assert.deepEqual([await at(DMR, { 33: 9 }), await at(ANALOG, {}, { 2: 9, 17: 9 })], [{}, {}]);
});

test("contacts, RX group lists and zones: every field, order, references and names", async () => {
	const f = new File().id(1, 1, "").contact(1, "Group", 3100).contact(2, "Private", 1234567, 0).contact(3, "All", 5, 0x20).contact(1024, "Last", 16777215).contact(9999, "", 77)
		.list(1, "Three", [1024, 3, 1]).list(2, "", []).list(250, "Missing", [500, 2])
		.channel(3, "Three", { ...DIGITAL, 35: 250 }).channel(4, "Four", { ...DIGITAL, 28: le(499, 2), 30: 8, 35: 99 }).channel(8, "").channel(4001, "Channel VFO A")
		.zone(1, "Zone", [8, 3, 77, 4001]).zone(250, "", [], 1);
	f.contacts.splice(4, 0, [...le(6, 3), ...le(1025, 2), 0x90, ...packed(["Alert", "Unknown", "", "", "", ""])]);
	const { m, notes } = await open(f);
	assert.deepEqual(m.contacts.map((c) => [c.number, c.name, c.id, c.type, c.timeslot]),
		[[1, "Group", 3100, "group", 0], [2, "Private", 1234567, "private", 0], [3, "All", 16777215, "all", 0], [4, "Last", 16777215, "group", 0], [5, "Alert", 6, "group", 0], [6, "Contact 9999", 77, "group", 0]]);
	assert.deepEqual(m.rxLists.map((l) => [l.number, l.name, l.contacts.map((c) => c.name)]), [[1, "Three", ["Last", "All", "Group"]], [2, "List 2", []], [3, "Missing", ["Private"]]]);
	assert.deepEqual(m.channels.map((c) => [c.number, c.name, c.contact?.name, c.rxList?.name]), [[3, "Three", "Group", "Missing"], [4, "Four", undefined, undefined], [8, "Channel 8", undefined, undefined]]);
	assert.deepEqual(m.zones.map((z) => [z.name, z.channels.map((c) => c.number)]), [["Zone", [8, 3]], ["Zone 250", []]]);
	assert.deepEqual(notes, { renumbered: 4, call_alert: 1, no_name: 4, missing_refs: 4, channel_contact: 1, channel_radio_id: 1, zone_hidden: 1 });
	assert.deepEqual((await open(plain().contact(1, "Zero", 0).contact(2, "Good", 1).list(1, "List", [1, 2]))).m.contacts.map((c) => c.name), ["Good"]);
	assert.deepEqual((await open(plain().contact(1, "Zero", 0))).notes, { contact_id: 1 });
	assert.deepEqual((await open(plain().contact(1, "Ring", 9, 0x50).contact(2, "Online", 8, 0x90))).notes, { call_alert: 2 });
	// an All Call needs no ID
	const all = await open(plain().contact(1, "All", 0, 0x20));
	assert.deepEqual([all.m.contacts.map((c) => [c.name, c.id, c.type]), all.notes], [[["All", 16777215, "all"]], {}]);
});

test("more than RadioFoundry holds: what channels use is kept, the rest is counted", async () => {
	const f = new File().id(1, 1, "");
	for (let n = 1; n <= 1030; n++) f.channel(n, `Ch ${n}`, n === 2 ? { ...DIGITAL, 28: le(1499, 2), 35: 90 } : n === 1030 ? { ...DIGITAL, 28: le(1500, 2) } : {}).contact(n + 500, `TG ${n + 500}`, n);
	for (let n = 1; n <= 90; n++) f.list(n, `List ${n}`, n === 90 ? Array.from({ length: 40 }, (_, i) => 1490 + i) : []);
	for (let n = 1; n <= 70; n++) f.zone(n, `Zone ${n}`, n === 1 ? Array.from({ length: 81 }, (_, i) => i + 1) : [1030, n]);
	const { m, notes, counts } = await open(f);
	assert.deepEqual([m.channels.length, m.channels.at(-1).name, m.contacts.length, m.rxLists.length, m.zones.length], [1024, "Ch 1024", 1024, 76, 68]);
	assert.deepEqual([m.channels[1].contact.name, m.channels[1].rxList.name, m.rxLists.at(-1).contacts.length, m.rxLists.at(-1).contacts.at(-1).name], ["TG 1500", "List 90", 32, "TG 1521"]);
	assert.deepEqual([m.zones[0].channels.length, m.zones[1].channels.map((c) => c.name)], [80, ["Ch 2"]]);
	assert.deepEqual(notes, { too_many_channels: 6, too_many_rxLists: 14, too_many_contacts: 6, renumbered: 1025, list_cut: 1, zone_cut: 1, too_many_zones: 2 });
	assert.deepEqual(counts, { channels: 1024, contacts: 1024, rxLists: 76, zones: 68 });
});

test("too many contacts: those that channels call are kept first, then the members that lists have room for", async () => {
	const f = new File().id(1, 1, "").channel(1, "One", { ...DIGITAL, 28: le(1299, 2), 35: 1 });
	// 20 lists of 64 contacts: line 1217 has no ID, so list 20 begins with line 1218
	for (let n = 1; n <= 1300; n++) f.contact(n, `TG ${n}`, n === 1217 ? 0 : n);
	for (let n = 1; n <= 20; n++) f.list(n, `List ${n}`, Array.from({ length: 64 }, (_, i) => (n - 1) * 64 + i + 1));
	const { m, notes } = await open(f), names = new Set(m.contacts.map((c) => c.name));
	assert.deepEqual([m.contacts.length, m.channels[0].contact.name, m.contacts.at(-1).name], [1024, "TG 1300", "TG 1300"]);
	assert.deepEqual(m.rxLists.map((l) => l.contacts.map((c) => c.name)), Array.from({ length: 20 }, (_, n) => Array.from({ length: 32 }, (_, i) => `TG ${n * 64 + i + (n < 19 ? 1 : 2)}`)));
	// the 383 places left go to the others by line
	assert.deepEqual([names.has("TG 34"), names.has("TG 767"), names.has("TG 768"), names.has("TG 1299")], [true, true, false, false]);
	assert.deepEqual(notes, { contact_id: 1, too_many_contacts: 275, renumbered: 257, list_cut: 20 });
});

test("too many contacts: lists that channels use keep their members before other lists do", async () => {
	const f = new File().id(1, 1, "").channel(1, "One", { ...DIGITAL, 28: le(2432, 2), 35: 76 });
	for (let n = 1; n <= 2432; n++) f.contact(n, `TG ${n}`, n);
	f.contact(2433, "Called", 9);
	for (let n = 1; n <= 76; n++) f.list(n, `List ${n}`, Array.from({ length: 32 }, (_, i) => (n - 1) * 32 + i + 1));
	const { m, notes } = await open(f);
	assert.deepEqual([m.channels[0].contact.name, m.channels[0].rxList.contacts.map((c) => c.name)], ["Called", Array.from({ length: 32 }, (_, i) => `TG ${2401 + i}`)]);
	// after these 33, 30 lists and all but one contact of the next: that one and the 44 empty ones lost contacts
	assert.deepEqual(m.rxLists.map((l) => l.contacts.length), Array.from({ length: 76 }, (_, i) => (i < 30 || i === 75 ? 32 : i === 30 ? 31 : 0)));
	assert.deepEqual(notes, { too_many_contacts: 1409, renumbered: 33, list_contacts: 45 });
});

test("an RX group list whose first members didn't fit is counted, also when later members fill the gap", async () => {
	const f = new File().id(1, 1, "");
	for (let n = 1; n <= 2000; n++) f.contact(n, `TG ${n}`, n);
	// 31 lists that channels use take 992 contacts. Of list 32, channels call the members 33 to 40, and 24 others fit
	for (let n = 1; n <= 31; n++) f.list(n, `List ${n}`, Array.from({ length: 32 }, (_, i) => (n - 1) * 32 + i + 1)).channel(n, `Ch ${n}`, { ...DIGITAL, 28: le(n <= 8 ? 1031 + n : 0, 2), 35: n });
	const { m, notes } = await open(f.list(32, "Unused", Array.from({ length: 40 }, (_, i) => 1001 + i)));
	assert.deepEqual(m.rxLists[31].contacts.map((c) => c.name), [...Array.from({ length: 24 }, (_, i) => `TG ${1001 + i}`), ...Array.from({ length: 8 }, (_, i) => `TG ${1033 + i}`)]);
	assert.deepEqual([notes.list_cut, notes.list_contacts, notes.too_many_contacts], [1, 1, 976]);
});

test("a channel whose RX group list didn't fit is told apart from one that names a list that isn't there", async () => {
	const f = new File().id(1, 1, "").contact(1, "TG", 9);
	for (let n = 1; n <= 90; n++) f.channel(n, `Ch ${n}`, { ...DIGITAL, 35: n }).list(n, `List ${n}`, [1]);
	const { m, notes } = await open(f.channel(91, "Ch 91", { ...DIGITAL, 35: 200 }));
	assert.deepEqual([m.channels.filter((c) => c.rxList).length, notes], [76, { too_many_rxLists: 14, channel_list: 14, missing_refs: 1 }]);
});

test("the radio's settings: DMR ID and name, boot text, time-out, hold times", async () => {
	const { m, notes } = await open(plain().id(1, 0, "Zero").id(2, 1234567, "Q0TST Example").with({ boot1: "Fourteen chars", boot2: "Second", password: "12345678" }).part("n38", { 4: 8, 37: [30, 1] }));
	assert.deepEqual(pick(m.general, ["dmrId", "radioName", "bootLine1", "bootLine2", "groupHang", "privateHang"]),
		{ dmrId: 1234567, radioName: "Q0TST Ex", bootLine1: "Fourteen chars", bootLine2: "Second", groupHang: 60, privateHang: 2 });
	assert.deepEqual([m.channels[0].tot, notes], [240, { radio_id_type: 1, shortened: 1 }]);
	const long = await open(plain().part("n38", { 37: [31, 32] }));
	assert.deepEqual([long.m.general.groupHang, long.m.general.privateHang, long.notes], [254, 254, { hang_cut: 2 }]);
	for (let code = 0; code <= 8; code++) assert.equal((await open(plain().part("n38", { 4: code }))).m.channels[0].tot, 30 * code);
	const off = await openFile("my.rdt", plain().b);
	assert.equal(off.notes.find((x) => x.code === "tot_off").n, 1);
});

test("APRS: a configuration for each frequency, and each channel's choice", async () => {
	const f = new File().with({ call: "Q0TST", ssid: 7, path: "WIDE1-1,Relay", symbol: "\\k", comment: "A comment, 23 character" }).id(1, 1, "Q0TST")
		.part("n106", { 13: 1, 14: [53, 8, 2, 0, 3, 30, 60, 1] }).part("n122", { 382: le(14480000, 4), 410: le(43280000, 4) })
		.channel(1, "First", {}, { 5: 1, 29: 0 }).channel(2, "Last", {}, { 5: 1, 29: 7 }).channel(3, "Not set", {}, { 5: 1, 29: 1 }).channel(4, "Off", {}, { 29: 7 });
	const { m, notes } = await open(f);
	const same = { ssid: 7, lat: 53.1337, lon: -3.51, path1: "WIDE1-1", path2: "RELAY", symTable: "\\", symCode: "k", comment: "A comment, 23 character", baud300: false, useFixed: true, qsy: false, silent: false, ambiguity: 0 };
	assert.deepEqual(m.aprs, [{ number: 1, name: "APRS 1", txHz: 144800000, ...same }, { number: 8, name: "APRS 8", txHz: 432800000, ...same }]);
	assert.deepEqual(m.channels.map((c) => c.aprs?.name), ["APRS 1", "APRS 8", undefined, undefined]);
	assert.deepEqual(notes, { path_chars: 1, missing_refs: 1 });

	const lost = await open(plain().with({ call: "Q0ABC", path: "A,B,C,D-16", symbol: " \0", comment: "x".repeat(60) }).part("n106", { 11: 1, 17: 1 }).part("n122", { 382: le(14480000, 4) }));
	assert.deepEqual(pick(lost.m.aprs[0], ["path1", "path2", "symTable", "symCode", "comment", "useFixed"]), { path1: "A", path2: "B", symTable: "/", symCode: ">", comment: "x".repeat(23), useFixed: false });
	assert.deepEqual(lost.notes, { path_chars: 1, path_cut: 1, icon_unknown: 1, aprs_comment: 1, aprs_call: 1, aprs_period: 1 });
	assert.deepEqual((await open(plain().with({ call: "Q0ABC", path: "A,B,C" }))).m.aprs, []);
	// each of the eight frequencies, and the channels that report on them
	const each = new File();
	for (let n = 1; n <= 8; n++) each.part("n122", { [378 + 4 * n]: le(14480000 + n, 4) }).channel(n, `Ch ${n}`, {}, { 5: 1, 29: n - 1 });
	assert.deepEqual((await open(each)).m.channels.map((c) => [c.aprs.name, c.aprs.txHz]), Array.from({ length: 8 }, (_, i) => [`APRS ${i + 1}`, 144800000 + 10 * (i + 1)]));
	// no callsign, or another one than the radio name: RadioFoundry sends the radio name
	for (const [call, n] of [["", 1], ["Q0ABC", 1], ["Q0TST", 0]]) {
		assert.equal((await open(plain().id(1, 5, "Q0TST").with({ call }).part("n122", { 382: le(14480000, 4) }))).notes.aprs_call ?? 0, n);
		assert.deepEqual((await open(plain().id(1, 5, "Q0TST").with({ call }))).notes, {});
	}
	// neither a callsign nor a radio name: APRS needs one
	assert.equal((await open(plain().part("n122", { 382: le(14480000, 4) }))).notes.aprs_call, 1);
	for (const at of [10, 11]) assert.deepEqual((await open(plain().id(1, 5, "Q0TST").with({ call: "Q0TST" }).part("n106", { [at]: 1 }).part("n122", { 382: le(14480000, 4) }))).notes, { aprs_period: 1 });
	// reports over DMR: the talkgroups that are set, in any of their three bytes, and the ones a channel uses
	for (const at of [33, 34, 35, 61, 62, 63]) assert.deepEqual((await open(plain().part("n122", { [at]: 1 }))).notes, { dmr_positioning: 1 });
	assert.deepEqual((await open(new File().part("n122", { 33: 9, 61: 9 }).channel(1, "One", {}, { 5: 2, 6: 7 }).channel(2, "Two", {}, { 5: 2, 6: 1 }))).notes, { dmr_positioning: 3 });
});

test("an APRS frequency on which the radio couldn't transmit is left out, as the range of the frequency mode says", async () => {
	const at = async (mode, list) => {
		const f = new File().part("n3", { 8: mode });
		list.forEach((hz, i) => f.part("n122", { [382 + 4 * i]: le(hz / 10, 4) }).channel(i + 1, `Ch ${i}`, { 2: le(14500000, 4), 6: 0 }, { 5: 1, 29: i }));
		const { m, notes } = await open(f.id(1, 5, "Q0TST").with({ call: "Q0ABC", path: "A,B,C" }));
		assert.deepEqual(m.channels.map((c) => c.aprs?.txHz), list.map((hz) => m.aprs.find((a) => a.txHz === hz)?.txHz));
		return [m.aprs.map((a) => a.txHz), notes];
	};
	assert.deepEqual(await at(3, [143999990, 144e6, 146e6, 146000010, 429999990, 430e6, 440e6, 440000010]), [[144e6, 146e6, 430e6, 440e6], { aprs_range: 4, path_cut: 4, aprs_call: 1 }]);
	// with none left, nothing of APRS is taken over
	assert.deepEqual(await at(17, [432800000]), [[], { aprs_range: 1 }]);
	// in the range of the mode, but RadioFoundry only listens there
	assert.deepEqual(await at(0, [136999990, 137e6]), [[137e6], { aprs_range: 1, path_cut: 1, aprs_call: 1 }]);
});

test("the FM and AM Air stations become receive-only channels in zones of their own", async () => {
	const fm = (n, f, scan = 1) => [n - 1, scan, ...le(f, 2)], am = (n, f, scan = 1) => [n - 1, scan, ...le(f, 3), 0], name = (s) => [...ascii(s), ...zeros(16 - s.length)];
	// an AM name is in the entry with the number of its line, behind whatever record that is; line 101 is never shown
	const f = plain().zone(1, "Zone", [1]).with({ fm: [fm(1, 9850), fm(2, 8800, 0), fm(3, 10800), fm(101, 9000)], am: [am(1, 11810000), am(3, 12150000, 0), am(4, 13750000), am(101, 12000000)],
		amNames: [name("Tower"), name("Left behind"), name(""), name("Hidden")] });
	const { m, notes } = await open(f);
	assert.deepEqual(m.channels.slice(1).map((c) => [c.number, c.name, c.mode, c.rxHz, c.txHz, c.rxOnly, c.allSkip, c.zoneSkip]), [
		[2, "FM 98.50", "fm", 98500000, 98500000, true, false, false], [3, "FM 88.00", "fm", 88000000, 88000000, true, true, true],
		[4, "Tower", "fm", 118100000, 118100000, true, false, false], [5, "AM Air 121.5000", "fm", 121500000, 121500000, true, true, true]]);
	assert.deepEqual(m.zones.map((z) => [z.name, z.channels.map((c) => c.number)]), [["Zone", [1]], ["FM", [2, 3]], ["AM Air", [4, 5]]]);
	assert.deepEqual(notes, { station_band: 2, stations: 4, tot_off: 1 });
	// a control character in a name is shown as in any other name that has a letter the radio can't show
	const odd = await open(plain().with({ am: [am(1, 11810000)], amNames: [name("To\x07er")] }));
	assert.deepEqual([odd.m.channels[1].name, odd.notes], ["To?er", { name_chars: 1, stations: 1, tot_off: 1 }]);
	const many = await open(new File().channel(1020, "One").with({ fm: Array.from({ length: 81 }, (_, i) => fm(i + 1, 9000 + i)) }));
	assert.deepEqual([many.m.zones.map((z) => [z.name, z.channels.length]), many.m.channels.map((c) => c.number)[1], many.notes.renumbered], [[["FM", 80], ["FM 2", 1]], 2, 82]);
	// a file whose own zones leave no room: the zones of the stations aren't zones of the file
	const full = plain().with({ fm: [fm(1, 9850), fm(2, 8800)], am: [am(1, 11810000)], amNames: [name("Tower")] });
	for (let n = 1; n <= 67; n++) full.zone(n, `Zone ${n}`, [1]);
	const { m: last, notes: one } = await open(full), { m: none, notes: two } = await open(full.zone(68, "Zone 68", [1]).zone(69, "Zone 69", [1], 1));
	assert.deepEqual([last.zones.length, last.zones.at(-1).name, last.channels.length, one], [68, "FM", 4, { stations: 2, stations_no_zone: 1, tot_off: 1 }]);
	assert.deepEqual([none.zones.length, none.zones.at(-1).name, none.channels.length, two], [68, "Zone 68", 4, { stations_no_zone: 3, too_many_zones: 1, tot_off: 1 }]);
});

test("the DTMF codes M1 to M16 become DTMF contacts", async () => {
	const { m, notes } = await open(plain().m(1, "0123456789ABCD").m(2, "").m(16, "EF"));
	assert.deepEqual([m.dtmfContacts, notes], [[{ number: 1, name: "M1", code: "0123456789ABCD" }, { number: 16, name: "M16", code: "*#" }], {}]);
});

test("private calls of the digital contact list go into the DMR ID database", async () => {
	const f = plain().person(1, 3000002, ["Ann Example", "Town", "Q0ANN", "State", "", ""]).person(2, 3000001, ["Bob", "", "Q0BOB", "", "", ""]).person(3, 3000003, ["Cy", "", "", "", "Land", ""])
		.person(4, 3000004, ["Di", "", "", "", "", "Note"]).person(5, 3000001, ["Again", "", "", "", "", ""]).person(6, 91, ["Group", "", "", "", "", ""], 0x10)
		.person(7, 3000005, ["Ed", "", "", "", "", ""], 0x40).person(8, 0, ["Zero", "", "", "", "", ""]).person(9, 3000006, ["x".repeat(16), "y".repeat(15), "Q0LONG", "", "", ""]).person(10, 16777215, ["Everyone", "", "", "", "", ""], 0x20)
		.person(20000, 3000007, ["F-G", "", "", "", "", ""]);
	const { m, image, notes } = await open(f);
	assert.deepEqual(readIds(image.bytes), [
		{ id: 3000001, text: "Q0BOB Bob" }, { id: 3000002, text: "Q0ANN Ann Example Town State" }, { id: 3000003, text: "Cy" }, { id: 3000004, text: "Di" }, { id: 3000005, text: "Ed" },
		{ id: 3000006, text: `Q0LONG ${"x".repeat(16)} ${"y".repeat(8)}` }, { id: 3000007, text: "F G" }]);
	assert.deepEqual([m.iddb.count, notes], [7, { id_list: 9 }]);
	assert.equal((await open(plain())).m.iddb, null);
	// an imported list can have longer texts than the CPS's windows take: what fits is kept, and the loss counted
	const city = await open(plain().person(1, 3000001, ["Ann", "c".repeat(40), "Q0ANN", "State", "", ""]).person(2, 3000002, ["Bob", "", "", "", "", "r".repeat(255)]).person(3, 3000003, ["Cy", "", "", "", "", ""]));
	assert.deepEqual([readIds(city.image.bytes), city.notes], [[{ id: 3000001, text: `Q0ANN Ann ${"c".repeat(22)}` }, { id: 3000002, text: "Bob" }, { id: 3000003, text: "Cy" }], { id_list: 2 }]);
	const group = await open(plain().contact(1, "g".repeat(40), 9));
	assert.deepEqual([group.m.contacts[0].name, group.notes], ["g".repeat(16), { shortened: 1 }]);
	const empty = await open(plain().person(1, 3000001, ["", "", "", "", "", ""]));
	assert.deepEqual([empty.m.iddb, empty.notes], [null, { id_list: 1 }]);
});

test("lists that aren't converted, and keys, are named without what is in them", async () => {
	const lists = { scan_lists: { scans: [[0, ...text("SECRET"), ...zeros(14), 1, 0, 0, 0]] }, roaming: { roam: [[0, 0, ...zeros(10), ...text("SECRET")]], roamZones: [[0, 0, ...text("SECRET"), 1, 0]] },
		address_book: { book: [[0, 3, ...ascii("123"), ...text("SECRET")]] }, encryption: { keys: [[0, 1, 2, 3, 4]] } };
	for (const [code, more] of Object.entries(lists)) assert.deepEqual((await open(plain().with(more))).notes, { [code]: code === "roaming" ? 2 : 1 });
	for (const f of [plain().part("n122", { 524: ascii("7E57") }), plain().part("n122", { 17353: 1 }), plain().part("n127", { 384: 1 }), plain().part("n127", { 3188: 0x31 })]) {
		assert.deepEqual((await open(f)).notes, { encryption: 1 });
	}
	const f = await openFile("my.rdt", plain().with({ password: "SECRETPW", keys: [[0, 0x53, 0x45, 0x43, 0x52]], n28: [6, ...text("SECRET")] }).b);
	assert.ok(!Buffer.from(f.image.bytes).includes("SECR") && !JSON.stringify(f.notes).includes("SECR"));
});

test("names: every letter the radio shows, the others replaced and counted", async () => {
	const { m, notes } = await open(new File().channel(1, "Caf\u00E9 \u00DF\u00FE").channel(2, "A\u0085B\u0080C\u00FF").contact(1, "Tab\x7F", 9).with({ boot1: "\u0081" }));
	assert.deepEqual([m.channels.map((c) => c.name), m.contacts[0].name, m.general.bootLine1], [["Caf\u00E9 \u00DF\u00FE", "A\u2026B?C?"], "Tab?", "?"]);
	assert.deepEqual(notes, { name_chars: 3 });
});

test("the parts that nothing is taken from are still read to their end", async () => {
	const f = plain().with({
		tone5: [[1, 0, 0, 2, ...text("12"), ...text("Seven77")]], n10: [2, ...text("12"), 0, 0], n13: [1, ...text("1"), 0, 0], encode5: [[1, 0, 0, 1, 0, ...text("1", 40), ...text("Name", 8)], [2, 0, 0, 44, 0, ...text("1".repeat(40), 40), ...text("EightEig", 8)]],
		n24: [16, ...text("1".repeat(16), 16)], n26: [1, ...text("1", 16)], n28: [14, ...text("1".repeat(14))], n30: [1, ...text("2")], encode2: [[1, 0, 0, 0, 0, ...text("Name", 8)]], n44: [1, 9, 0, 1, 9, 0, 1, 9, 0, 1, 9, 0],
		state: [[0, ...text("Status", 32)]], hotkeys: [[0, ...zeros(7)]], book: [[0, 0, ...text("", 15)]], friends: [[1, 0, 0], [0, 0, 0]], sms: [[0, ...text("x".repeat(100))]], offsets: [[0, 1, 2, 3]], decode2: [[0, ...zeros(5), ...text("Seven77")]], tail83: 0xDF, tail80: 1,
	});
	assert.deepEqual((await open(f)).m.channels.map((c) => c.name), ["One"]);
	// Remotely Kill and Remotely Stun can be longer than in any sample, closed by a 0 or not: the rest of the file tells
	const long = (n, closed) => [n, ...text("1".repeat(n), closed ? Infinity : n)], both = [true, false], opens = async (f) => assert.equal((await open(plain().id(1, 5, "Q0TST").with(f))).m.general.dmrId, 5);
	for (const n of [15, 16, 17]) for (const closed of both) for (const more of [{ n28: long(n, closed) }, { n30: long(n, closed) }]) await opens(more);
	// each of the two on its own
	for (const k of both) for (const l of both) for (const [a, c] of [[15, 16], [16, 15], [16, 16]]) await opens({ n28: long(a, k), n30: long(c, l) });

	// A file that can be read both ways: without the 0 behind the text, everything moves by one byte up to the first
	// line of the boot text, which then takes the byte before it
	const two = plain().with({ n28: long(15, true), n32: [0, 0, 0, 0, 0, 0x30] }).part("n38", { 37: [1, 0], 60: 0x41 });
	await refused(two, "rdt_unknown", /^a text that can be read in more than one way$/);
});

test("a text as long as its place has no 0 behind it", async () => {
	const x = (n) => "x".repeat(n), full = (n) => text(x(n), n);
	const f = new File().part("n3", { 17: 7 }).channel(1, x(16)).id(1, 1, x(26)).zone(1, x(16), [1]).list(1, x(16), []).with({
		n4: x(7), encode5: [[1, 0, 0, 40, 0, ...full(40), ...full(8)]], n24: [16, ...full(16)], n26: [16, ...full(16)], encode2: [[1, 0, 0, 0, 0, ...full(8)]], boot1: x(14), password: x(8), boot2: x(14),
		state: [[0, ...full(32)]], scans: [[0, ...full(16), ...zeros(14), 0]], book: [[0, 1, ...ascii("1"), ...full(15)]], n105: x(32), n107: x(6), call: x(6), path: x(20), comment: x(60),
		roam: [[0, 0, ...zeros(10), ...full(16)]], roamZones: [[0, 0, ...full(16), 0]],
	});
	const { m } = await open(f);
	assert.deepEqual([m.channels[0].name, m.zones[0].name, m.rxLists[0].name, m.general.bootLine1, m.general.bootLine2], [x(16), x(16), x(16), x(14), x(14)]);
	// the longest Remotely Kill and Remotely Stun of the samples have a 0 behind them, so one without is damage
	for (const k of ["n28", "n30"]) await assert.rejects(open(plain().with({ [k]: [14, ...full(14)] })), (e) => /^rdt_(damaged|unknown)$/.test(e.code));
});

test("a list can have as many records as there are lines", async () => {
	const lines = (n, f) => Array.from({ length: n }, (_, i) => f(i)), f = new File().with({
		tone5: lines(16, (i) => [i + 1, 0, 0, 0, 0, 0]), encode5: lines(100, (i) => [...le(i + 1, 2), 0, 0, 0, 0, 0]), dtmf: lines(16, (i) => [i, 1, ...text("1")]), encode2: lines(24, (i) => [i + 1, 0, 0, 0, 0, 0]),
		state: lines(32, (i) => [i, 0]), hotkeys: lines(24, (i) => [i, ...zeros(7)]), scans: lines(250, (i) => [i, 0, ...zeros(14), 0]), book: lines(128, (i) => [i, 0, 0]), friends: lines(6, () => [0, 0, 0]),
		sms: lines(100, (i) => [i, 0]), fm: lines(101, (i) => [i, 1, ...le(9000, 2)]), keys: lines(20, (i) => [i, 0, 0, 0, 0]), offsets: lines(9, (i) => [i, 0, 0, 0]), decode2: lines(16, (i) => [i, ...zeros(5), 0]),
		roam: lines(250, (i) => [...le(i, 2), ...zeros(10), 0]), roamZones: lines(64, (i) => [...le(i, 2), 0, 0]), am: lines(101, (i) => [i, 1, ...le(12000000, 3), 0]), amNames: lines(101, () => zeros(16)),
	});
	for (let n = 1; n <= 4002; n++) f.channel(n, `Ch ${n}`);
	for (let n = 1; n <= 250; n++) f.id(n, n, "").list(n, `List ${n}`, []).zone(n, `Zone ${n}`, []);
	for (let n = 1; n <= 10000; n++) f.contact(n, "A", n);
	const texts = packed(["A", "", "", "", "", ""]);
	for (let n = 1; n <= 65535; n++) f.people.push([...le(n, 3), ...le(n, 2), 0, ...texts]);
	const { m, notes } = await open(f);
	assert.deepEqual([m.channels.length, m.contacts.length, m.dtmfContacts.length, m.iddb.count, notes.scan_lists, notes.roaming, notes.address_book], [1024, 1024, 16, 65535, 250, 314, 128]);
});

test("recognized by its content, whatever its name; other .rdt files are refused by name only at the end", async () => {
	for (const name of ["x.bin", "x.csv", "x.yaml", "x.img", "x.g77", "x"]) assert.equal((await open(plain(), name)).m.channels[0].name, "One");
	const big = plain();
	for (let n = 1; n <= 10000; n++) big.contact(n, `Talkgroup ${n} abcde`.slice(0, 16), n);
	for (let n = 1; n <= 20000; n++) big.people.push([...le(n, 3), ...le(n, 2), 0, ...packed(["A name of 16 ltr", "Some town", "Q0TST", "State", "Country", "Rem"])]);
	assert.ok(big.b.length > 0xAEE60);	// longer than a codeplug image, which is also told by its size
	assert.equal((await open(big)).m.contacts.length, 1024);

	for (const f of [plain().part("n3", { 0: ascii("D578XX") }), plain().part("n3", { 10: ascii("V112") })]) for (const name of ["my.rdt", "x.bin"]) await refused(f, "rdt_other", /the letters at the start/, name);
	for (const b of [new Uint8Array(0), new Uint8Array(3000).fill(0x41), new Uint8Array(0xB0001)]) {
		await refused(b, "rdt_other");
		await refused(b, "unknown_file", /./, "x.bin");
	}
	// as long as a codeplug image, in no layout there is
	assert.equal((await openFile("my.rdt", new Uint8Array(0xAEE60).map((_, i) => i * 7))).kind, "foreign");
	const v = plain().b;
	v[0] = 0x57;
	await refused(v, "rdt_other");
});

test("a file that is cut off or damaged is refused", async () => {
	const f = plain().id(1, 1, "Q0TST").contact(1, "One", 9).person(1, 5, ["A", "", "", "", "", ""]).list(1, "List", [1]).zone(1, "Zone", [1]).m(1, "12").with({ fm: [[0, 1, 0, 34]] }), b = f.b;
	await open(f);
	const start = b.length - 17354 - 3194;
	for (let n = 5; n < b.length; n += n < start + 20 ? 1 : 977) {
		await refused(b.slice(0, n), "rdt_damaged");
		// with a size and an end that are right, only the parts tell
		if (n > 28) await assert.rejects(openFile("my.rdt", new Uint8Array([...ascii("V1053"), ...le(n + 5 - 14, 4), ...b.slice(9, n), ...ascii("V1053")])), (e) => /^rdt_(damaged|unknown)$/.test(e.code));
	}
	await refused(new Uint8Array([...b, 0]), "rdt_damaged", /^size$/);
	await refused(plain().part("n127", { 3189: 0x57 }), "rdt_damaged", /the letters at the end/);
	for (const [bad, where] of [
		[plain().channel(1, "Twice"), /^Channel: line numbers$/], [new File().channel(2, "Two").channel(1, "One"), /^Channel: line numbers$/],
		[plain().channel(2, "Ctrl\x07"), /^Channel, record 2: n59$/], [plain().contact(1, "Ctrl\x07", 1), /^Contact\/Talk Groups, record 1: n82$/],
		[plain().with({ dtmf: [[0, 3, ...text("12")]] }), /^DTMF Encode, record 1: n23$/], [plain().with({ n24: [2, ...text("1", 16)] }), /^n25$/],
		[plain().with({ encode5: [[1, 0, 0, 3, 0, ...text("1", 40), 0]] }), /n18/], [plain().with({ book: [[0, 1, 7, 0]] }), /n78/],
	]) await refused(bad, "rdt_damaged", where);
	// a block list whose size is one off
	const at = b.length - 17354 - 3194, block = Buffer.from(b).lastIndexOf(Buffer.from([...le(f.contacts[0].length + 1, 3), ...f.contacts[0]]), at);
	for (const d of [-1, 1]) await refused(b.slice().fill(b[block] + d, block, block + 1), "rdt_damaged");
});

test("anything that no sample had is refused, wherever it is", async () => {
	const unknown = [];
	const zero = { n3: [6, 7, 9], n20: [0], n38: [5, 39, 47, 49, 52], n43: [24, 33, 45, 74], n104: [3, 51, 99], n106: [0, 4], n122: [0, 1, 6, 36, 64, 73, 330, 365, 369, 370, 419, 442, 452, 453, 484, 495, 500, 514, 515, 518, 521, 523] };
	for (const [part, list] of Object.entries(zero)) for (const at of list) unknown.push([plain().part(part, { [at]: 0x80 }), new RegExp(`^${part}\\+${at}$`)]);
	unknown.push([plain().part("n3", { 14: 0 }), /n3\+14/], [plain().part("n5", { 6: 0 }), /n5\+6/], [plain().with({ n44: [1, 0, 1, 0, 0, 0] }), /n45\+1/]);
	for (const [a, c, where] of [[{ 47: 1 }, {}, "n58\\+47"], [{}, { 8: 1 }, "n60\\+8"], [{}, { 28: 1 }, "n60\\+28"]]) unknown.push([new File().channel(1, "One", a, c), new RegExp(`^Channel, record 1: ${where}$`)]);
	const name16 = [...ascii("Tower"), 0, 1, ...zeros(9)], hidden = [0, 1, ...le(11810000, 3)];
	unknown.push(
		[plain().contact(1, "A", 1, 0x11), /n81\+5/], [plain().contact(1, "A", 1, 0x10, ["", "Text"].map((s, i) => (i ? s : "A"))), /n82/], [plain().contact(1, "A", 1).with({ tail80: 1 }), /^n80$/],
		[plain().person(1, 1, ["A", "", "", "", "", ""], 8), /n84\+5/], [plain().with({ friends: [[0, 0, 1]] }), /n87\+2/], [plain().with({ am: [[...hidden, 0]], amNames: [name16] }), /n126/], [plain().with({ am: [[...hidden, 1]], amNames: [zeros(16)] }), /n124\+5/],
		[plain().with({ scans: [[0, 0, ...zeros(14), 1, 1, 0, 0]] }), /n75/], [plain().with({ scans: [[0, 0, 1, ...zeros(13), 0]] }), /n74\+0/],
		[plain().list(1, "x".repeat(17), []), /n95/], [plain().with({ tone5: [[1, 0, 0, 0, 0, ...text("Eight888")]] }), /n9$/], [plain().with({ decode2: [[0, ...zeros(5), ...text("Eight888")]] }), /n103$/], [plain().with({ sms: [[0, ...text("x".repeat(101))]] }), /n90/],
		[plain().channel(4003, "Past the end"), /^Channel: line number$/], [plain().contact(10001, "A", 1), /line number/], [plain().contact(0, "A", 1), /line number/], [plain().with({ dtmf: [[16, 0, 0]] }), /^DTMF Encode: line number$/]);
	// a line behind the last one of each list
	for (const [name, list, record] of [
		["5Tone Information", "tone5", [17, 0, 0, 0, 0, 0]], ["5Tone Encode", "encode5", [101, 0, 0, 0, 0, 0, 0]], ["2Tone Encode", "encode2", [25, 0, 0, 0, 0, 0]], ["State Information", "state", [32, 0]],
		["Hot Key", "hotkeys", [24, ...zeros(7)]], ["Scan List", "scans", [250, 0, ...zeros(14), 0]], ["Analog Address Book", "book", [128, 0, 0]], ["Prefabricated SMS", "sms", [100, 0]],
		["FM", "fm", [101, 1, 0, 34]], ["Encryption Code", "keys", [20, 0, 0, 0, 0]], ["Auto Repeater Offset Frequencies", "offsets", [9, 0, 0, 0]], ["2Tone Decode", "decode2", [16, ...zeros(5), 0]],
		["Roaming Channel", "roam", [250, 0, ...zeros(10), 0]], ["Roaming Zone", "roamZones", [64, 0, 0, 0]],
	]) unknown.push([plain().with({ [list]: [record] }), new RegExp(`^${name}: line number$`)]);
	unknown.push([plain().id(251, 1, ""), /^Radio ID List: line number$/], [plain().zone(251, "Zone", []), /^Zone: line number$/], [plain().list(251, "List", []), /^Receive Group Call List: line number$/],
		[plain().with({ am: [[101, 1, ...le(12000000, 3), 0]], amNames: [zeros(16)] }), /^AM Air: line number$/], [plain().with({ friends: Array(7).fill([0, 0, 0]) }), /^Friend List: number of records$/]);
	// a packed text of more than 255 letters can't be meant
	for (const n of [255, 256]) {
		const name = "x".repeat(n), named = [plain().contact(1, name, 1), plain().person(1, 1, [name, "", "", "", "", ""]), plain().person(1, 1, ["A", "", "", "", "", name])];
		for (const f of named) n > 255 ? unknown.push([f, /, record 1: n8[25]$/]) : await open(f);
	}
	// bits that fill up the last byte of packed texts: 7 letters take 49 bits
	const pad = plain().contact(1, "A", 1);
	pad.contacts[0][pad.contacts[0].length - 1] |= 0x80;
	unknown.push([pad, /n82/]);
	for (const [f, where] of unknown) await refused(f, "rdt_unknown", where);
	await refused(plain().with({ n28: [16, ...text("1".repeat(15))] }), "rdt_damaged", /./);
	assert.deepEqual((await open(plain().contact(1, "A", 1, 0x10, ["A", "Unknown"]))).notes, {});
});

test("a value that can't be told, where it matters: refused, with the place and never the value in the report", async () => {
	const on = (a, c) => new File().id(1, 1, "").contact(1, "A", 9).channel(200, "Ch", a, c), digital = (a, c) => on({ ...DIGITAL, ...a }, c);
	const tenGiga = le(100000000, 4), aprs = () => plain().part("n122", { 382: le(14480000, 4) });
	for (const [f, where] of [
		[on({ 6: 3 }), /^Channel 200: Transmit Frequency$/], [on({ 2: tenGiga }), /^Channel 200: Receive Frequency$/], [on({ 6: 1, 7: tenGiga }), /^Channel 200: Transmit Frequency$/],
		[on({ 11: 4 }), /Channel Type/], [on({ 12: 4 }), /Transmit Power/], [on({ 13: 2 }), /Band Width/], [on({ 14: 2 }), /Reverse/], [on({ 15: 2 }), /PTT Prohibit/], [on({ 17: 2 }), /Talk Around/],
		[on({ 18: 3 }), /Decode/], [on({ 18: [1, 51] }), /Decode/], [on({ 18: [2, 0, 0, 4] }), /Decode/], [on({ 22: 3 }), /Encode/], [on({ 22: [1, 51] }), /Encode/], [on({ 22: [2, 0, 0, 4] }), /Encode/], [on({ 33: 5 }), /Squelch Mode/],
		[on({}, { 5: 3 }), /APRS Report Type/], [on({}, { 5: 1, 29: 8 }), /Analog APRS Report Freq/], [on({}, { 5: 2, 6: 8 }), /Digital APRS Report Channel/],
		[digital({ 40: 16 }), /Color Code/], [digital({ 41: 2 }), /Slot/], [digital({}, { 17: 4 }), /DMR MODE/], [digital({}, { 2: 2 }), /Simplex/], [digital({}, { 2: 2, 17: 1 }), /Simplex/], [digital({}, { 2: 1, 17: 1 }), /Simplex/], [digital({}, { 2: 2, 17: 3 }), /Simplex/], [digital({}, { 26: 2 }), /Send Talker Alias/],
		[plain().contact(7, "X", 1, 0x30), /^Contact 7: Call Type$/], [plain().person(7, 1, ["A", "", "", "", "", ""], 0x30), /^Digital contact 7: Call Type$/], [plain().person(7, 0, ["", "", "", "", "", ""], 0x30), /^Digital contact 7: Call Type$/],
		[plain().part("n122", { 469: 2 }), /^Optional Setting: Encryption Type$/], [plain().part("n38", { 4: 9 }), /^Optional Setting: TOT$/], [plain().part("n38", { 37: 0 }), /Group Call Hold Time/], [plain().part("n38", { 38: 33 }), /Private Call Hold Time/],
		[plain().zone(5, "Zone", [1], 2), /^Zone 5: Zone Hide$/], [plain().m(3, "12x"), /^DTMF M3: digits$/], [plain().with({ fm: [[0, 2, 0, 34]] }), /^FM 1: Scan$/],
		[aprs().with({ ssid: 16 }), /^APRS: Your SSID$/], [aprs().part("n106", { 13: 2 }), /Fixed Location Beacon/], [aprs().part("n106", { 14: 91 }), /Latitude/], [aprs().part("n106", { 15: 60 }), /Latitude/],
		[aprs().part("n106", { 16: 100 }), /Latitude/], [aprs().part("n106", { 17: 2 }), /Latitude/], [aprs().part("n106", { 18: 181 }), /Longitude/], [aprs().part("n122", { 386: tenGiga }), /Transmission Frequency2/],
	]) await refused(f, "rdt_unknown", where);
});

test("a file made to take long is refused at once", async () => {
	const start = plain().b.length - 17354 - 3194, head = plain().b.slice(0, start);
	// up to the channels of a file, then 3 MB without a 0: as many channels as can be counted, and as many as there can be
	const channels = Buffer.from(head).indexOf(Buffer.from([1, 0, 0, 0, ...le(14512345, 4)]));
	for (const [n, where] of [[65535, /^Channel: number of records$/], [4002, /./]]) {
		const body = Buffer.concat([Buffer.from(head.slice(9, channels)), Buffer.from(le(n, 2)), Buffer.alloc(3e6, 0x41)]), b = Buffer.concat([Buffer.from(head.slice(0, 5)), Buffer.from(le(body.length, 4)), body, Buffer.from("V1053")]);
		const began = performance.now();
		await assert.rejects(openFile("my.rdt", new Uint8Array(b)), (e) => /^rdt_(damaged|unknown)$/.test(e.code) && where.test(e.params.rdt));
		assert.ok(performance.now() - began < 3000);
	}
	// one text of 8 MB, in a list that says it is as long
	const begin = [1, 0, 0, 1, 0, 0x10];
	for (const [list, w, where] of [["contacts", 3, /^Contact\/Talk Groups, record 1: n82$/], ["people", 4, /^Digital Contact List, record 1: n85$/]]) {
		const b = Buffer.from(plain().with({ [list]: [[...begin, ...zeros(8)]] }).b), at = b.indexOf(Buffer.from(begin));
		const rest = Buffer.concat([b.subarray(9, at - w), Buffer.from(le(8e6, w)), Buffer.from(begin), Buffer.alloc(8e6, 0xFF), Buffer.from("V1053")]);
		const long = new Uint8Array(Buffer.concat([Buffer.from("V1053"), Buffer.from(le(rest.length + 9 - 14, 4)), rest])), began = performance.now();
		await refused(long, "rdt_unknown", where);
		assert.ok(performance.now() - began < 1000);
	}
	// lists with a size stop at their highest number of records too
	const contacts = plain(), people = plain();
	for (let n = 1; n <= 10001; n++) contacts.contact(n, "A", n);
	const texts = packed(["A", "", "", "", "", ""]);
	for (let n = 1; n <= 65536; n++) people.people.push([...le(n, 3), ...le(n, 2), 0, ...texts]);
	await refused(contacts, "rdt_unknown", /^Contact\/Talk Groups: number of records$/);
	await refused(people, "rdt_long_list", /^Digital Contact List: number of records$/);
	// said also when a text before it can be read in two ways, and the wrong one fails first
	await refused(people.with({ n28: [15, ...text("1".repeat(15), 15)] }), "rdt_long_list");
});

test("every message is there in every language", async () => {
	const src = readFileSync(new URL("../static/js/codeplug/rdt.js", import.meta.url), "utf8");
	const codes = new Set([...src.matchAll(/note\("(\w+)"/g)].map((x) => x[1]));
	for (const code of ["stations", "stations_no_zone", "channel_list", "missing_refs", "scan_lists", "busy_lock", "signaling", "encrypted", "channel_options", "roaming", "address_book", "too_many_channels", "too_many_contacts", "too_many_rxLists"]) codes.add(code);
	assert.ok(codes.size > 40);
	for (const lang of ["en", "es", "it", "zh"]) {
		const t = JSON.parse(readFileSync(new URL(`../i18n/${lang}.json`, import.meta.url), "utf8"));
		const missing = [...codes].map((c) => `editor.qdmr.note.${c}`).filter((k) => !t[k] && !(t[`${k}.one`] && t[`${k}.other`]));
		assert.deepEqual([lang, missing, ["rdt_other", "rdt_damaged", "rdt_unknown", "rdt_long_list"].filter((c) => !t[`editor.err.${c}`]), !!t["editor.format.rdt-d578uv"]], [lang, [], [], true]);
	}
	assert.notEqual(formatName("rdt-d578uv"), "rdt-d578uv");
	// a file without a radio ID gives the radio none, so the text can't promise one
	const { m, notes } = await open(new File().contact(1, "A", 9).channel(1, "One", DIGITAL)), en = JSON.parse(readFileSync(new URL("../i18n/en.json", import.meta.url), "utf8"));
	assert.deepEqual([m.general.dmrId, notes], [0, { channel_radio_id: 1 }]);
	for (const form of ["one", "other"]) assert.match(en[`editor.qdmr.note.channel_radio_id.${form}`], /that is 0 or that the file doesn't have\. .*, if the radio has one\.$/);
	// the same note for a line that is there with the ID 0
	assert.deepEqual((await open(new File().id(1, 0, "Zero").contact(1, "A", 9).channel(1, "One", DIGITAL))).notes, { radio_id_type: 1, channel_radio_id: 1 });
});

pageTest("Open File offers .rdt files, opens one, lists what it left out, and says why it refuses one", async () => {
	const p = await openEditor(), input = p.root.querySelector('input[type="file"]');
	const pickFile = async (f) => {
		p.clear();
		input.files = [{ name: "my.rdt", arrayBuffer: async () => (f.b ?? f).slice().buffer }];
		await input.fire("change");
	};
	assert.ok(input.attrs.accept.split(",").includes(".rdt"));
	await pickFile(new File().channel(1, "One", { 11: 2, 17: 1 }, { 11: 1 }).zone(1, "Zone", [1], 1).contact(1, "TG", 9));
	assert.equal(p.model.channels[0].name, "One");
	assert.match(p.message(), /my\.rdt holds a stock AnyTone AT-D578UV codeplug\. .*1 channels, 1 zones, 1 contacts/);
	for (const said of [/1 channel had talkaround on/, /The encryption or scrambler of 1 channel\. It now transmits in the clear/, /1 channel received both/, /1 zone was hidden/, /Everything else in the file/]) assert.match(p.dialogText(), said);
	for (const [f, said] of [[plain().b.slice(0, 900), /my\.rdt is damaged or cut off/], [plain().part("n3", { 0: 0x45 }), /my\.rdt is not an \.rdt codeplug the editor can read/], [plain().part("n3", { 8: 6 }), /my\.rdt holds a value the editor doesn't know/]]) {
		await pickFile(f);
		assert.match(p.message(), said);
		assert.equal(p.model.channels[0].name, "One");
	}
});
