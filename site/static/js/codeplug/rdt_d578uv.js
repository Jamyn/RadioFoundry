// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The layout of an .rdt codeplug file of the AT-D578UV (docs/spec/d578uv-stock-codeplug.md), as data for the reader in
// rdt.js. Part names (n1, n2, ...) and positions are those of the spec: ["n58", 2] is byte 2 of part n58.

import { CTCSS } from "./fields.js";

const range = (first, end, step) => Array.from({ length: Math.ceil((end - first) / step) }, (_, i) => first + i * step);
const FULL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15];
const ON_OFF = [false, true];

export const D578UV = {
	id: "rdt-d578uv",
	// The letters that tell the file: all of head are at fixed positions, tail ends the file
	head: [[0, "V1053"], [9, "D578UV"], [19, "V111"]],
	tail: "V1053",
	size: { at: 5, less: 14 },	// the file's size, less that many
	// The frequency modes, each with the ranges in MHz, ends included, in which the CPS lets it transmit
	mode: {
		at: ["n3", 8],
		tx: {
			0: [[136, 174], [400, 480]], 1: [[136, 174], [400, 480]], 2: [[144, 146], [430, 440]], 3: [[144, 146], [430, 440]], 4: [[144, 146], [434, 438]], 5: [[144, 146], [434, 447]],
			7: [[144, 148], [420, 450]], 8: [[136, 174], [400, 470]], 10: [[144, 148], [430, 450]], 11: [[136, 174], [400, 520]], 13: [[136, 174], [403, 470]], 16: [[144, 147], [430, 440]],
			17: [[136, 174]], 18: [[144, 148], [222, 225], [420, 450]],
		},
	},

	// The parts of the file in their order. Each is one of:
	//   bytes: that many bytes. ends: a text in them, with only zeros after its first zero
	//   len alone: a text of as many letters as that byte says, closed by a 0
	//   text: up to that many letters, closed by a 0 unless it has them all. seen: instead of a limit, the longest text of
	//     the samples, always closed by a 0 (whether a longer one is isn't known, so it is only read if it has a len and
	//     the file fits in just one way). len: the byte with its number of letters, which can be higher if cut is set.
	//     bare: no 0 behind it
	//   members: a byte with their number, then that many of this size. zero: the byte of each that is always 0
	//   packed: that many texts of 7-bit letters. longest: a limit against damaged files, far above the 16 letters that
	//     the CPS's windows take, because it isn't known whether the CPS cuts the texts of a CSV file. unused: what the texts that mean nothing can be
	//   optional: a byte, and the parts only if it isn't 0
	//   list: its number of records in that many bytes, then the records. line: where a record has its line number, in how
	//     many bytes, and the number of line 1. most: the highest line
	//   block: a list with its size in that many bytes, and one more byte at its end. excess: the error for more records
	//     than most, if it isn't rdt_unknown
	//   each: the parts once for each record of that list
	parts: [
		{ id: "n1", bytes: 5 }, { id: "n2", bytes: 4 }, { id: "n3", bytes: 19 },
		{ id: "n4", text: 7, len: ["n3", 17] }, { id: "n5", bytes: 11 },
		{ id: "n6", list: 1, name: "5Tone Information", line: ["n7", 0, 1, 1], most: 16, parts: [
			{ id: "n7", bytes: 4 }, { id: "n8", len: ["n7", 3] }, { id: "n9", seen: 7 }] },
		{ id: "n10", optional: [{ id: "n11", len: ["n10", 0] }, { id: "n12", bytes: 2 }] },
		{ id: "n13", optional: [{ id: "n14", len: ["n13", 0] }, { id: "n15", bytes: 2 }] },
		{ id: "n16", list: 1, name: "5Tone Encode", line: ["n17", 0, 2, 1], most: 100, parts: [
			{ id: "n17", bytes: 5 }, { id: "n18", text: 40, len: ["n17", 3], cut: true }, { id: "n19", text: 8 }] },
		{ id: "n20", bytes: 2 },
		{ id: "n21", list: 1, name: "DTMF Encode", line: ["n22", 0, 1, 0], most: 16, parts: [
			{ id: "n22", bytes: 2 }, { id: "n23", len: ["n22", 1] }] },
		{ id: "n24", optional: [{ id: "n25", text: 16, len: ["n24", 0] }] }, { id: "n26", optional: [{ id: "n27", text: 16, len: ["n26", 0] }] },
		{ id: "n28", optional: [{ id: "n29", seen: 14, len: ["n28", 0] }] }, { id: "n30", optional: [{ id: "n31", seen: 14, len: ["n30", 0] }] },
		{ id: "n32", bytes: 6 }, { id: "n33", text: 3 }, { id: "n34", bytes: 12 },
		{ id: "n35", list: 1, name: "2Tone Encode", line: ["n36", 0, 1, 1], most: 24, parts: [{ id: "n36", bytes: 5 }, { id: "n37", text: 8 }] },
		{ id: "n38", bytes: 61 }, { id: "n39", text: 14 }, { id: "n40", text: 8 }, { id: "n41", bytes: 9 }, { id: "n42", text: 14 }, { id: "n43", bytes: 75 },
		{ id: "n44", optional: [{ id: "n45", bytes: 2 }] }, { id: "n46", optional: [{ id: "n47", bytes: 2 }] },
		{ id: "n48", optional: [{ id: "n49", bytes: 2 }] }, { id: "n50", optional: [{ id: "n51", bytes: 2 }] },
		{ id: "n52", list: 1, name: "State Information", line: ["n53", 0, 1, 0], most: 32, parts: [{ id: "n53", bytes: 1 }, { id: "n54", text: 32 }] },
		{ id: "n55", list: 1, name: "Hot Key", line: ["n56", 0, 1, 0], most: 24, parts: [{ id: "n56", bytes: 8 }] },
		{ id: "n57", list: 2, name: "Channel", line: ["n58", 0, 2, 0], most: 4002, parts: [
			{ id: "n58", bytes: 48 }, { id: "n59", text: 16 }, { id: "n60", bytes: 32 }] },
		{ id: "n61", list: 1, name: "Radio ID List", line: ["n62", 0, 1, 0], most: 250, parts: [{ id: "n62", bytes: 4 }, { id: "n63", text: 26 }] },
		{ id: "n64", list: 1, name: "Zone", line: ["n65", 0, 1, 0], most: 250, parts: [
			{ id: "n65", bytes: 1 }, { id: "n66", members: 2 }, { id: "n67", bytes: 4 }, { id: "n68", text: 16 }] },
		{ id: "n69", each: "n64", parts: [{ id: "n70", bytes: 1 }] },
		{ id: "n71", list: 1, name: "Scan List", line: ["n72", 0, 1, 0], most: 250, parts: [
			{ id: "n72", bytes: 1 }, { id: "n73", text: 16 }, { id: "n74", bytes: 14 }, { id: "n75", members: 3, zero: 0 }] },
		{ id: "n76", list: 1, name: "Analog Address Book", line: ["n77", 0, 1, 0], most: 128, parts: [
			{ id: "n77", bytes: 2 }, { id: "n78", bare: true, len: ["n77", 1] }, { id: "n79", text: 15 }] },
		{ id: "n80", block: 3, name: "Contact/Talk Groups", line: ["n81", 3, 2, 1], most: 10000, parts: [
			{ id: "n81", bytes: 6 }, { id: "n82", packed: 6, longest: 255, unused: { 1: ["", "Unknown"], 2: [""], 3: [""], 4: [""], 5: [""] } }] },
		// the samples have up to 20000 lines, and the CPS takes more. 65535 is what the 2 bytes of the line number can hold
		{ id: "n83", block: 4, name: "Digital Contact List", line: ["n84", 3, 2, 1], most: 65535, excess: "rdt_long_list", parts: [{ id: "n84", bytes: 6 }, { id: "n85", packed: 6, longest: 255 }] },
		{ id: "n86", list: 2, name: "Friend List", most: 6, parts: [{ id: "n87", bytes: 3 }] },
		{ id: "n88", list: 1, name: "Prefabricated SMS", line: ["n89", 0, 1, 0], most: 100, parts: [{ id: "n89", bytes: 1 }, { id: "n90", seen: 100 }] },
		{ id: "n91", list: 1, name: "FM", line: ["n92", 0, 1, 0], most: 101, parts: [{ id: "n92", bytes: 4 }] },
		{ id: "n93", list: 1, name: "Receive Group Call List", line: ["n94", 0, 1, 0], most: 250, parts: [
			{ id: "n94", bytes: 1 }, { id: "n95", seen: 16 }, { id: "n96", members: 2 }] },
		{ id: "n97", list: 1, name: "Encryption Code", line: ["n98", 0, 1, 0], most: 20, parts: [{ id: "n98", bytes: 5 }] },
		{ id: "n99", list: 1, name: "Auto Repeater Offset Frequencies", line: ["n100", 0, 1, 0], most: 9, parts: [{ id: "n100", bytes: 4 }] },
		{ id: "n101", list: 1, name: "2Tone Decode", line: ["n102", 0, 1, 0], most: 16, parts: [{ id: "n102", bytes: 6 }, { id: "n103", seen: 7 }] },
		{ id: "n104", bytes: 100 }, { id: "n105", text: 32 }, { id: "n106", bytes: 22 }, { id: "n107", text: 6 }, { id: "n108", bytes: 1 },
		{ id: "n109", text: 6 }, { id: "n110", bytes: 1 }, { id: "n111", text: 20 }, { id: "n112", bytes: 2 }, { id: "n113", text: 60 }, { id: "n114", bytes: 2 },
		{ id: "n115", list: 2, name: "Roaming Channel", line: ["n116", 0, 2, 0], most: 250, parts: [{ id: "n116", bytes: 12 }, { id: "n117", text: 16 }] },
		{ id: "n118", list: 2, name: "Roaming Zone", line: ["n119", 0, 2, 0], most: 64, parts: [
			{ id: "n119", bytes: 2 }, { id: "n120", text: 16 }, { id: "n121", members: 1 }] },
		{ id: "n122", bytes: 17354 },
		{ id: "n123", list: 1, name: "AM Air", line: ["n124", 0, 1, 0], most: 101, parts: [{ id: "n124", bytes: 6 }] },
		{ id: "n125", each: "n123", parts: [{ id: "n126", bytes: 16, ends: true }] },
		{ id: "n127", bytes: 3194 },
	],

	// The bytes that are the same in every sample: what another value means isn't known. 0 but for the ones in values;
	// masks: only these bits
	same: {
		n3: [6, 7, 9, 14], n5: [6], n20: [0], n38: [5, 39, 47, 49, 52], n43: [24, 33, 45, 74], n45: [1], n47: [1], n49: [1], n51: [1], n58: [47],
		n60: [8, 9, 27, 28], n74: [0, 13], n81: [5], n84: [5], n87: [2], n104: range(3, 100, 4), n106: [0, 4],
		n122: [0, 1, 6, ...range(36, 65, 4), 73, ...range(330, 366, 1), 369, 370, 419, 442, 452, 453, 484, 495, 500, 514, 515, 518, 521, 523], n124: [5],
	},
	values: { "n3+14": 0x01, "n5+6": 0x0D },
	masks: { "n20+0": 0x80, "n43+45": 0xC6, "n81+5": 0x0F, "n84+5": 0x0F, "n122+484": 0xF8 },

	// Where the reader finds what it takes over. at: the part and the byte; w: bytes, low byte first (1 if left out);
	// mask: only these bits; codes: what each code stands for in the editing model (any other code is refused); as: the
	// CPS's name for it, for the place in a refusal. ref: line of a list, less first
	channel: {
		list: "n57", last: 4000, name: "n59",	// lines 4001 and 4002 are the two VFOs
		rx: { at: ["n58", 2], w: 4, as: "Receive Frequency" },
		shift: { at: ["n58", 6], codes: [0, 1, -1], as: "Transmit Frequency" }, offset: { at: ["n58", 7], w: 4 },
		// mixed: it also receives the other kind, which RadioFoundry can't. uses: the groups of lost that apply to it, by
		// what it transmits and by the fields that the CPS doesn't grey for it
		type: {
			at: ["n58", 11], as: "Channel Type",
			codes: [{ mode: "fm", uses: ["any", "fm", "analog"] }, { mode: "dmr", uses: ["any", "dmr"] }, { mode: "fm", mixed: true, uses: ["any", "fm"] }, { mode: "dmr", mixed: true, uses: ["any", "dmr"] }],
		},
		power: { at: ["n58", 12], codes: ["Low", "Mid", "High", "Max"], as: "Transmit Power" },
		bw: { at: ["n58", 13], codes: [12.5, 25], as: "Band Width" },
		rxOnly: { at: ["n58", 15], codes: ON_OFF, as: "PTT Prohibit" },
		// Reverse is a field of the channels that transmit analog; the CPS greys it for the others
		reverse: { at: ["n58", 14], codes: ON_OFF, as: "Reverse" }, talkaround: { at: ["n58", 17], codes: ON_OFF, as: "Talk Around(Simplex)" },
		rxTone: { at: ["n58", 18], codes: ["", "ctcss", "dcs"], ctcss: ["n58", 19], dcs: ["n58", 20], as: "CTCSS/DCS Decode" },
		txTone: { at: ["n58", 22], codes: ["", "ctcss", "dcs"], ctcss: ["n58", 23], dcs: ["n58", 24], as: "CTCSS/DCS Encode" },
		// whether the squelch goes by the receive tone, and by the Optional Signal. In a channel with a receive tone but
		// without an Optional Signal, the CPS shows the modes that go by the signal as the first, Carrier
		squelch: { at: ["n58", 33], codes: [{}, { tone: true }, { signal: true }, { tone: true, signal: true }, { tone: true, signal: true }], as: "Squelch Mode" },
		signal: ["n58", 36],
		contact: { at: ["n58", 28], w: 2, first: 0 }, radioId: { at: ["n58", 30], first: 0 }, rxList: { at: ["n58", 35], first: 1 },
		colorCode: { at: ["n58", 40], codes: FULL, as: "Color Code" }, timeslot: { at: ["n58", 41], codes: [1, 2], as: "Slot" },
		aprsType: { at: ["n60", 5], codes: ["", "analog", "digital"], as: "APRS Report Type" },
		aprsFreq: { at: ["n60", 29], codes: [1, 2, 3, 4, 5, 6, 7, 8], as: "Analog APRS Report Freq" },
		aprsReport: { at: ["n60", 6], codes: [1, 2, 3, 4, 5, 6, 7, 8], as: "Digital APRS Report Channel" },
		// DMR MODE; simplex is the CPS's word for direct mode, and counts only together with the byte before it
		dmrMode: { at: ["n60", 17], codes: ["simplex", "repeater", "dcdm", "dcdm"], as: "DMR MODE" }, simplex: { at: ["n60", 2], codes: ON_OFF, as: "Simplex" },
		alias: { at: ["n60", 26], codes: ON_OFF, as: "Send Talker Alias" },
		// What a channel can have that RadioFoundry's can't, by the note that counts the channels: the bytes, each with the
		// values it has when nothing is set. any: in every channel; the others as in uses of its type, and common: in a
		// digital channel, unless the byte of extended says that the radio uses the other kinds of encryption
		extended: { at: ["n122", 469], codes: ON_OFF, as: "Encryption Type" },
		lost: {
			scan_lists: { any: [["n58", 34, 255]] },
			busy_lock: { fm: [["n58", 32, 0, 3]], dmr: [["n58", 32, 0]] },
			// PTT ID, Optional Signal. The tone IDs mean something only with an Optional Signal
			signaling: { analog: [["n58", 31, 0], ["n58", 36, 0]] },
			encrypted: { fm: [["n60", 11, 0]], dmr: [["n58", 45, 0], ["n60", 30, 0]], common: [["n60", 18, 0]] },
			// Custom CTCSS and Custom Scrambler are 251.1 Hz and 2.6 kHz in a new channel
			channel_options: { dmr: [["n58", 14, 0]], any: [["n58", 16, 0], ["n58", 26, 0xCF], ["n58", 27, 0x09], ["n58", 42, 0, 2], ["n58", 43, 0], ["n58", 44, 0], ["n58", 46, 0],
				["n60", 1, 0], ["n60", 3, 0], ["n60", 4, 0], ["n60", 7, 0], ["n60", 10, 0], ["n60", 12, 13], ["n60", 13, 0], ["n60", 14, 0], ["n60", 15, 0],
				["n60", 16, 0], ["n60", 19, 0], ["n60", 20, 0], ["n60", 21, 0], ["n60", 22, 0], ["n60", 25, 0], ["n60", 31, 0]] },
		},
	},
	ctcss: [62.5, ...CTCSS],
	dcs: { inverted: 512 },	// the code's number, and this much more when inverted

	radioId: { list: "n61", name: "n63", id: { at: ["n62", 1], w: 3 } },
	contact: {
		list: "n80", as: "Contact", text: ["n82", 0], id: { at: ["n81", 0], w: 3 },
		type: { at: ["n81", 5], mask: 0x30, codes: { 0: "private", 16: "group", 32: "all" }, as: "Call Type" }, alert: { at: ["n81", 5], mask: 0xC0 },
	},
	rxList: { list: "n93", name: "n95", members: { at: "n96", w: 2, first: 0 } },
	zone: { list: "n64", name: "n68", members: { at: "n66", w: 2, first: 0 }, hidden: { list: "n69", at: ["n70", 0], codes: ON_OFF, as: "Zone Hide" } },
	// The digital contact list: texts in the order the DMR ID database shows them, then the ones it has no room for
	idList: {
		list: "n83", as: "Digital contact", id: { at: ["n84", 0], w: 3 }, type: { at: ["n84", 5], mask: 0x30, codes: { 0: "private", 16: "group", 32: "all" }, as: "Call Type" }, alert: { at: ["n84", 5], mask: 0xC0 },
		texts: ["n85", 2, 0, 1, 3], more: [4, 5],
	},
	dtmf: { list: "n21", text: "n23", letters: { E: "*", F: "#" } },
	// The stations of the FM and AM Air lists. Line 101 is in every file, and the CPS shows it nowhere
	stations: [
		{ list: "n91", last: 100, zone: "FM", band: "bcast", digits: 2, freq: { at: ["n92", 2], w: 2, unit: 10000 }, scan: { at: ["n92", 1], codes: ON_OFF, as: "Scan" } },
		{ list: "n123", last: 100, zone: "AM Air", band: "air", digits: 4, freq: { at: ["n124", 2], w: 3, unit: 10 }, scan: { at: ["n124", 1], codes: ON_OFF, as: "Scan" },
			names: ["n125", "n126"] },	// the entry behind the list with the number of the line, whatever record it is behind
	],
	general: {
		boot: ["n39", "n42"], tot: { at: ["n38", 4], codes: range(0, 241, 30), as: "TOT" },
		// seconds; Infinity for 30 minutes and for no end
		groupHold: { at: ["n38", 37], codes: [undefined, ...range(1, 31, 1), Infinity, Infinity], as: "Group Call Hold Time" },
		privateHold: { at: ["n38", 38], codes: [undefined, ...range(1, 31, 1), Infinity, Infinity], as: "Private Call Hold Time" },
	},
	aprs: {
		call: "n109", ssid: { at: ["n110", 0], codes: FULL, as: "Your SSID" }, path: "n111", table: ["n112", 0], icon: ["n112", 1], text: "n113",
		fixed: { at: ["n106", 13], codes: ON_OFF, as: "Fixed Location Beacon" },
		// degrees, minutes, hundredths of a minute, then 1 for south or west
		lat: { at: ["n106", 14], max: 90, as: "Latitude" }, lon: { at: ["n106", 18], max: 180, as: "Longitude" },
		periods: [["n106", 10], ["n106", 11]], freqs: { at: ["n122", 382], w: 4, n: 8 },
		// the reports over DMR: a talkgroup for each
		reports: { at: ["n122", 33], w: 3, step: 4, n: 8 },
	},
	// Keys: lists with a record, and tables of n lines that hold something else than an unused line does
	keys: { lists: ["n97"], tables: [{ at: ["n122", 524], n: 255, blank: [0x30, ...Array(65).fill(0)] }, { at: ["n127", 384], n: 255, blank: [0, 0x30, ...Array(9).fill(0)] }] },
	// Lists that aren't taken over, by the note that says so
	lost: { scan_lists: ["n71"], roaming: ["n115", "n118"], address_book: ["n76"] },
};
