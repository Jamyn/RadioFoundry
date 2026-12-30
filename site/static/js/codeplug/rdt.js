// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The .rdt codeplug files of a CPS: reads one part by part as its layout says (rdt_d578uv.js, the one layout so far) and
// fills the editing model from it, with qdmr.js's note codes. What the format means is in the layout's spec
// (docs/spec/d578uv-stock-codeplug.md); this file has no position of its own.

import { clean, readHeader, write as writeIds } from "./iddb.js";
import { followListen, listenBand, newChannel, newContact } from "./model.js";
import { LIMITS, POWER_NAMES, validDtmf } from "./records.js";
import { D578UV } from "./rdt_d578uv.js";

const LAYOUTS = [D578UV];
const ALIAS_TEXT = 2;	// a talker alias of the radio name
const HANG_MAX = 254;	// half seconds; the codeplug's 255 stands for an unset time
const ID_TEXT = 32;

// A file the reader refuses. code: "rdt_other" (not a file of a layout here), "rdt_damaged", "rdt_unknown" (a value no
// sample had), or a list's own for too many records (excess in the layout). The message says where, never what
export class BadRdt extends Error {
	constructor(code, where) {
		super(where);
		this.code = code;
	}
}

// A text longer than in any sample: where it ends isn't known
class LongText extends Error {
	constructor(id) {
		super(id);
		this.id = id;
	}
}

const latin = (b) => String.fromCharCode(...b);
const lettersAt = (b, [at, s]) => latin(b.subarray(at, at + s.length)) === s;

// Whether b begins as the .rdt files of a layout do, of whatever radio: other makers' files with that name don't
export const isRdt = (b) => LAYOUTS.some((L) => lettersAt(b, L.head[0]));

const num = (b, at, w) => {
	let v = 0;
	for (let i = w - 1; i >= 0; i--) v = v * 256 + b[at + i];
	return v;
};

// The file's parts by name: bytes for one part, an array of records ({name: bytes, line}) for a list. A text is its
// bytes. Throws BadRdt for a file that is cut off, damaged, or has something no sample had. closed says by part name
// whether a 0 closes a text that is longer than in any sample; for one that isn't in it, LongText is thrown
function parse(L, b, closed) {
	const damaged = (where) => {
		throw new BadRdt("rdt_damaged", where);
	};
	const tree = {};
	let p = 0, odd = null, place = "";
	const strange = (id) => (odd ??= place + id);	// damage found later goes first
	const unknown = (where) => {
		throw new BadRdt("rdt_unknown", where);
	};
	const take = (n) => {
		if (p + n > b.length) damaged(`${place}the file ends here`);
		return b.subarray(p, (p += n));
	};
	const count = (w) => num(take(w), 0, w);
	const printable = (v, id) => (v.some((c) => c < 0x20) ? damaged(`${place}${id}`) : v);

	const readText = (part, r) => {
		const has = part.len && (r[part.len[0]] ?? tree[part.len[0]])[part.len[1]];
		if (part.bare) return printable(take(has), part.id);
		const longer = part.seen < has;
		if (longer && !(part.id in closed)) throw new LongText(part.id);
		// the search for the 0 stops where the text has to: one to the end of the file for every record would take too long
		const max = part.text ?? (part.len ? has : part.seen), zero = b.subarray(p, p + max).indexOf(0), n = zero < 0 ? max : zero;
		const v = take(n);
		if (n < max) p++;
		else if (!part.text && (!longer || closed[part.id]) && take(1)[0]) part.len ? damaged(`${place}${part.id}`) : unknown(place + part.id);
		if (part.len && has !== n && !(part.cut && n === max && has > n)) damaged(`${place}${part.id}`);
		return printable(v, part.id);
	};
	const readPacked = (part) => {
		const texts = [];
		let bit = 0, s = "";
		while (texts.length < part.packed) {
			const at = p + (bit >> 3);
			if (at >= b.length) damaged(`${place}the file ends here`);
			const c = ((b[at] | ((b[at + 1] ?? 0) << 8)) >> (bit & 7)) & 0x7F;
			bit += 7;
			if (c && c < 0x20) damaged(`${place}${part.id}`);
			if (c) {
				s += String.fromCharCode(c);
				if (s.length > part.longest) unknown(place + part.id);
			} else {
				if (part.unused?.[texts.length]?.includes(s) === false) strange(part.id);
				texts.push(s);
				s = "";
			}
		}
		const bytes = take((bit + 7) >> 3);
		if (bit & 7 && bytes[bytes.length - 1] >> (bit & 7)) strange(part.id);
		return texts;
	};
	const readBytes = (part) => {
		const v = take(part.bytes);
		for (const at of L.same[part.id] || []) {
			const key = `${part.id}+${at}`;
			if ((v[at] & (L.masks[key] ?? 0xFF)) !== (L.values[key] ?? 0)) strange(key);
		}
		if (part.ends && v.includes(0) && v.subarray(v.indexOf(0)).some((x) => x)) strange(part.id);
		return v;
	};
	const record = (part, i) => {
		const r = {};
		place = `${part.name ?? part.id}, record ${i + 1}: `;
		readParts(part.parts, r);
		place = "";
		return r;
	};
	const numbered = (part, rows) => {
		rows.forEach((r, i) => {
			const [id, at, w, first] = part.line ?? [];
			r.line = id ? num(r[id], at, w) + 1 - first : i + 1;
			if (i && r.line <= rows[i - 1].line) damaged(`${part.name}: line numbers`);
			if (r.line < 1 || r.line > part.most) strange(`${part.name}: line number`);
		});
		return rows;
	};
	const readParts = (parts, r) => {
		for (const part of parts) {
			if (part.bytes) r[part.id] = readBytes(part);
			else if (part.packed) r[part.id] = readPacked(part);
			else if (part.members) {
				r[part.id] = take(count(1) * part.members);
				if (part.zero !== undefined && r[part.id].some((x, i) => x && i % part.members === part.zero)) strange(part.id);
			} else if (part.optional) {
				r[part.id] = take(1);
				if (r[part.id][0]) readParts(part.optional, r);
			} else if (part.list) {
				const n = count(part.list), rows = [];
				if (n > part.most) unknown(`${part.name}: number of records`);
				while (rows.length < n) rows.push(record(part, rows.length));
				r[part.id] = numbered(part, rows);
			} else if (part.each) r[part.id] = r[part.each].map((_, i) => record(part, i));
			else if (part.block) {
				const size = count(part.block), end = p + size - 1, rows = [];
				if (size < 1 || end >= b.length) damaged(`${part.name}: size`);
				while (p < end) {
					if (rows.length === part.most) throw new BadRdt(part.excess ?? "rdt_unknown", `${part.name}: number of records`);
					rows.push(record(part, rows.length));
				}
				if (p !== end) damaged(`${part.name}: size`);
				if (take(1)[0] && rows.length) strange(part.id);
				r[part.id] = numbered(part, rows);
			} else r[part.id] = readText(part, r);
		}
	};
	readParts(L.parts, tree);
	if (p !== b.length) damaged("the end of the file");
	if (!L.mode.tx[tree[L.mode.at[0]][L.mode.at[1]]]) strange("frequency mode");
	if (odd) unknown(odd);
	return tree;
}

// The parts of the file b, or BadRdt. The letters and the size are looked at first, so that a file of another radio and
// one that is cut off are told apart
function open(b) {
	const L = LAYOUTS.find((x) => x.head.every((h) => lettersAt(b, h)));
	if (!L) {
		// too short to have all of the letters, and right as far as it goes
		const begun = isRdt(b) && LAYOUTS.some((x) => x.head.every(([at, s]) => s.startsWith(latin(b.subarray(at, at + s.length)))));
		throw new BadRdt(begun ? "rdt_damaged" : "rdt_other", "the letters at the start");
	}
	if (num(b, L.size.at, 4) !== b.length - L.size.less) throw new BadRdt("rdt_damaged", "size");
	if (!lettersAt(b, [b.length - L.tail.length, L.tail])) throw new BadRdt("rdt_damaged", "the letters at the end");
	// each long text is read both ways, and only one combination may fit the whole file
	const trees = [], ways = [{}];
	let error = null;
	for (const closed of ways) {
		try {
			trees.push(parse(L, b, closed));
		} catch (e) {
			if (e instanceof LongText) ways.push({ ...closed, [e.id]: true }, { ...closed, [e.id]: false });
			// the wrong way to read a text fails somewhere; only the right one gets as far as too many records
			else if (e instanceof BadRdt) error = !error || e.code === "rdt_long_list" ? e : error;
			else throw e;
		}
	}
	if (trees.length > 1) throw new BadRdt("rdt_unknown", "a text that can be read in more than one way");
	if (!trees.length) throw error;
	return { L, tree: trees[0] };
}

const POWER = Object.fromEntries(Object.entries(POWER_NAMES).map(([level, name]) => [name, Number(level)]));

// Fills m from the file b and returns {from, counts, notes}, or throws BadRdt. Records keep their line numbers as far as
// RadioFoundry has those numbers
export function importRdt(m, b) {
	const { L, tree } = open(b);
	const notes = new Map();
	// false, so that a filter can count what it drops
	const note = (code, n = 1) => {
		if (n) notes.set(code, (notes.get(code) || 0) + n);
		return false;
	};
	let record = "";
	const refuse = (field) => {
		throw new BadRdt("rdt_unknown", `${record}: ${field}`);
	};
	const byte = (r, [id, at]) => r[id][at];
	const number = (r, f) => num(r[f.at[0]], f.at[1], f.w ?? 1);
	const choice = (r, f) => f.codes[byte(r, f.at) & (f.mask ?? 0xFF)] ?? refuse(f.as);

	// Windows-1252 as the radio can show it: ASCII, Latin-1 and the ellipsis
	const text = (v, max = Infinity) => {
		let lost = false;
		const s = Array.from(v, (c) => {
			if (typeof c === "string") c = c.charCodeAt(0);
			if ((c >= 0x20 && c < 0x7F) || (c >= 0xA0 && c < 0xFF)) return String.fromCharCode(c);
			if (c === 0x85) return "\u2026";
			lost = true;
			return "?";
		}).join("");
		if (lost) note("name_chars");
		if (s.length > max) note("shortened");
		return s.slice(0, max);
	};
	// RadioFoundry has no record without a name
	const name = (v, fallback) => {
		const s = text(v, LIMITS.name);
		if (s.trim()) return s;
		note("no_name");
		return fallback;
	};
	// The rows of a table that RadioFoundry has room for, by line: too many keep the lines in the first set of wanted, then
	// those in the next, then the others. A row keeps its line as its number, unless the lines go higher than the numbers do
	const fit = (rows, table, ...wanted) => {
		const max = LIMITS[table];
		if (rows.length > max) {
			note(`too_many_${table}`, rows.length - max);
			const keep = new Set([...new Set([...wanted.flatMap((set) => rows.filter((r) => set.has(r.line))), ...rows])].slice(0, max));
			rows = rows.filter((r) => keep.has(r));
		}
		const renumber = rows.length && rows[rows.length - 1].line > max;
		if (renumber) note("renumbered", rows.filter((r, i) => r.line !== i + 1).length);
		rows.forEach((r, i) => (r.number = renumber ? i + 1 : r.line));
		return rows;
	};
	const members = (r, f) => Array.from({ length: r[f.at].length / f.w }, (_, i) => num(r[f.at], i * f.w, f.w) + 1 - f.first);
	const lineOf = (r, f) => number(r, f) + 1 - f.first;
	const tone = (r, f) => {
		const kind = choice(r, f);
		if (kind === "ctcss") return (L.ctcss[byte(r, f.ctcss)] ?? refuse(f.as)).toFixed(1);
		if (kind !== "dcs") return "";
		const v = number(r, { at: f.dcs, w: 2 }), code = v % L.dcs.inverted;
		return v < 2 * L.dcs.inverted ? `D${code.toString(8).padStart(3, "0")}${v === code ? "N" : "I"}` : refuse(f.as);
	};

	// The first radio ID is the radio's own; a channel with another one keeps it as its own
	const g = m.general, G = L.general, ids = new Map();
	for (const r of tree[L.radioId.list]) {
		const id = number(r, L.radioId.id);
		if (id) ids.set(r.line, { id, name: r[L.radioId.name] });
		else note("radio_id_type");
	}
	const [own] = ids.values();
	if (own) Object.assign(g, { dmrId: own.id, radioName: text(own.name, LIMITS.radioName) });
	note("radio_ids", Math.max(0, ids.size - 1));
	record = "Optional Setting";
	[g.bootLine1, g.bootLine2] = G.boot.map((id) => text(tree[id], LIMITS.bootText));
	const hang = (f) => {
		const half = choice(tree, f) * 2;
		if (half > HANG_MAX) note("hang_cut");
		return Math.min(half, HANG_MAX);
	};
	Object.assign(g, { groupHang: hang(G.groupHold), privateHang: hang(G.privateHold) });
	const tot = choice(tree, G.tot), common = choice(tree, L.channel.extended) ? [] : ["common"];

	const ranges = L.mode.tx[byte(tree, L.mode.at)], inRange = (hz) => ranges.some(([low, high]) => hz >= low * 1e6 && hz <= high * 1e6);

	// One APRS configuration for each transmit frequency, as a channel chooses among them; the rest is the same in all
	const A = L.aprs, aprs = new Map();
	record = "APRS";
	const freqs = Array.from({ length: A.freqs.n }, (_, i) => number(tree, { ...A.freqs, at: [A.freqs.at[0], A.freqs.at[1] + i * A.freqs.w] }) * 10);
	freqs.forEach((hz, i) => hz < 1e9 || refuse(`Transmission Frequency${i + 1}`));
	const sent = (hz) => hz && inRange(hz) && !listenBand(hz), used = freqs.filter(sent).length;
	note("aprs_range", freqs.filter((hz) => hz).length - used);
	if (used) {
		const position = ({ at: [id, at], max, as }) => {
			const [deg, min, part, minus] = tree[id].subarray(at, at + 4), x = deg + (min + part / 100) / 60;
			if (min > 59 || part > 99 || x > max || minus > 1) refuse(as);
			return minus ? -x : x;
		};
		const path = latin(tree[A.path]).split(",").map((s) => s.trim()).filter((s) => s).map((s) => {
			const via = s.toUpperCase(), ok = /^[A-Z0-9]{1,6}(-([0-9]|1[0-5]))?$/.test(via);
			if (!ok || via !== s) note("path_chars");
			return ok ? via : "";
		}).filter((s) => s);
		if (path.length > 2) note("path_cut", used);
		const table = String.fromCharCode(byte(tree, A.table)), icon = byte(tree, A.icon), known = /[/\\0-9A-Z]/.test(table) && icon > 0x20 && icon < 0x7F;
		if (!known) note("icon_unknown", used);
		const comment = text(tree[A.text]);
		if (comment.length > LIMITS.aprsComment) note("aprs_comment", used);
		const same = {
			ssid: choice(tree, A.ssid), lat: position(A.lat), lon: position(A.lon), path1: path[0] ?? "", path2: path[1] ?? "",
			symTable: known ? table : "/", symCode: known ? String.fromCharCode(icon) : ">", comment: comment.slice(0, LIMITS.aprsComment),
			baud300: false, useFixed: choice(tree, A.fixed), qsy: false, silent: false, ambiguity: 0,
		};
		freqs.forEach((txHz, i) => {
			if (sent(txHz)) aprs.set(i + 1, { number: i + 1, name: `APRS ${i + 1}`, txHz, ...same });
		});
		const call = latin(tree[A.call]);
		if (!call || call !== g.radioName) note("aprs_call");
		if (A.periods.some((at) => byte(tree, at))) note("aprs_period");
	}
	const reports = new Set(Array.from({ length: A.reports.n }, (_, i) => i + 1)
		.filter((n) => number(tree, { ...A.reports, at: [A.reports.at[0], A.reports.at[1] + (n - 1) * A.reports.step] })));

	// Channels and the FM and AM Air stations, which RadioFoundry has as channels too; what doesn't fit is left out
	// before anything is said about it
	const C = L.channel, inFile = new Set(tree[C.list].map((r) => r.line));
	const rows = tree[C.list].filter((r) => r.line <= C.last).map((r) => {
		record = `Channel ${r.line}`;
		const rxHz = number(r, C.rx) * 10, txHz = rxHz + choice(r, C.shift) * number(r, C.offset) * 10;
		for (const [hz, f] of [[rxHz, C.rx], [txHz, C.shift]]) if (hz >= 1e9) refuse(f.as);
		return { line: r.line, r, rxHz, txHz, ...choice(r, C.type) };
	}).filter((c) => (c.rxHz > 0 && c.txHz > 0) || note("bad_frequency"));
	let last = rows.length ? rows[rows.length - 1].line : 0;
	for (const S of L.stations) {
		for (const r of tree[S.list]) {
			if (r.line > S.last) continue;
			record = `${S.zone} ${r.line}`;
			const hz = number(r, S.freq) * S.freq.unit, skip = !choice(r, S.scan);
			// RadioFoundry chooses broadcast FM and AM by the frequency
			if (listenBand(hz) !== S.band) note("station_band");
			else rows.push({ line: ++last, station: S, of: r.line, rxHz: hz, skip });
		}
	}
	const kept = fit(rows, "channels");

	const R = L.rxList, K = L.contact;
	const digital = kept.filter((c) => c.mode === "dmr");
	const usedLists = new Set(digital.map((c) => lineOf(c.r, C.rxList))), listRows = fit(tree[R.list], "rxLists", usedLists);
	const listLines = new Set(tree[R.list].map((r) => r.line)), contactLines = new Set(tree[K.list].map((r) => r.line));
	const valid = tree[K.list].filter((r) => {
		record = `${K.as} ${r.line}`;
		return choice(r, K.type) === "all" || number(r, K.id) || note("contact_id");
	}), validLines = new Set(valid.map((r) => r.line));
	// the contacts that channels call go first, then the members that the lists have room for, those of channels' lists first
	const held = (r) => members(r, R.members).filter((n) => validLines.has(n)).slice(0, LIMITS.rxListContacts);
	const contactRows = fit(valid, "contacts", new Set(digital.map((c) => lineOf(c.r, C.contact))), new Set(listRows.filter((r) => usedLists.has(r.line)).flatMap(held)), new Set(listRows.flatMap(held)));

	const contacts = new Map(contactRows.map((r) => {
		record = `${K.as} ${r.line}`;
		const type = choice(r, K.type);
		if (byte(r, K.alert.at) & K.alert.mask) note("call_alert");
		return [r.line, newContact({ number: r.number, name: name(r[K.text[0]][K.text[1]], `Contact ${r.line}`), id: type === "all" ? 0xFFFFFF : number(r, K.id), type })];
	}));
	const rxLists = new Map(listRows.map((r) => {
		const lines = members(r, R.members), there = lines.map((n) => contacts.get(n)).filter(Boolean);
		note("missing_refs", lines.filter((n) => !contactLines.has(n)).length);
		if (lines.filter((n) => validLines.has(n)).length > LIMITS.rxListContacts) note("list_cut");
		if (held(r).some((n) => !contacts.has(n))) note("list_contacts");
		return [r.line, { number: r.number, name: name(r[R.name], `List ${r.line}`), contacts: there.slice(0, LIMITS.rxListContacts) }];
	}));

	const station = ({ number: n, station: S, of, rxHz, skip }) => {
		const v = S.names && tree[S.names[0]][of - 1]?.[S.names[1]], end = v ? v.indexOf(0) : 0;
		return newChannel({
			number: n, name: text(v ? v.subarray(0, end < 0 ? v.length : end) : [], LIMITS.name).trim() || `${S.zone} ${(rxHz / 1e6).toFixed(S.digits)}`,
			rxHz, txHz: rxHz, rxOnly: true, allSkip: skip, zoneSkip: skip,
		});
	};
	const channel = ({ line, number: n, r, mode, mixed, uses, rxHz, txHz }) => {
		record = `Channel ${line}`;
		const c = newChannel({
			number: n, name: name(r[C.name], `Channel ${line}`), rxHz, txHz, mode, power: POWER[choice(r, C.power)], tot, rxOnly: choice(r, C.rxOnly),
		});
		const groups = mode === "dmr" ? [...uses, ...common] : uses;
		const lost = new Set(Object.keys(C.lost).filter((code) => groups.some((g) => C.lost[code][g]?.some(([id, at, ...plain]) => !plain.includes(r[id][at])))));
		let squelch = null;
		if (mode === "dmr") {
			const id = ids.get(lineOf(r, C.radioId)), list = lineOf(r, C.rxList), direct = choice(r, C.dmrMode), simplex = choice(r, C.simplex);
			// the two contradict each other, and no sample shows which one holds
			if (direct === "repeater" && simplex) refuse(C.simplex.as);
			Object.assign(c, {
				colorCode: choice(r, C.colorCode), timeslot: choice(r, C.timeslot), contact: contacts.get(lineOf(r, C.contact)) ?? null, rxList: rxLists.get(list) ?? null,
				dmrId: id && id.id !== g.dmrId ? id.id : 0, dmo: direct === "simplex" && simplex,
			});
			if (choice(r, C.alias)) c.aliasTs1 = c.aliasTs2 = ALIAS_TEXT;
			// the radio then calls the first talkgroup of the RX group list
			if (!c.contact) note("channel_contact");
			if (!id) note("channel_radio_id");
			if (list >= C.rxList.first && !c.rxList) note(listLines.has(list) ? "channel_list" : "missing_refs");
			if (direct === "dcdm") lost.add("channel_options");
		} else {
			squelch = choice(r, C.squelch);
			if (squelch.signal && !byte(r, C.signal)) squelch = C.squelch.codes[0];
			Object.assign(c, { colorCode: 0, bw: choice(r, C.bw), rxTone: tone(r, C.rxTone), txTone: tone(r, C.txTone) });
			if (squelch.signal) lost.add("signaling");
		}
		if (mixed) note("mixed_type");

		// Talk Around transmits on the receive frequency with the receive tone, Reverse swaps the two. Reverse is for channels
		// that transmit analog, but with both on it isn't known what the radio does in any channel (spec 3.2)
		const around = choice(r, C.talkaround), reverse = (around || mode === "fm") && choice(r, C.reverse);
		if ((around || reverse) && (c.rxHz !== c.txHz || c.rxTone !== c.txTone)) {
			if (around && reverse) {
				c.rxOnly = true;
				note("around_unclear");
			} else if (around) {
				Object.assign(c, { txHz: c.rxHz, txTone: c.rxTone });
				note("talkaround");
			} else {
				Object.assign(c, { rxHz: c.txHz, txHz: c.rxHz, rxTone: c.txTone, txTone: c.rxTone });
				note("reverse");
			}
		}
		if (c.rxTone && !squelch.tone) {
			c.rxTone = "";
			note("squelch_tone");
		}

		const report = choice(r, C.aprsType);
		if (report === "analog") {
			c.aprs = aprs.get(choice(r, C.aprsFreq)) ?? null;
			// one that was left out has its own note
			if (!c.aprs && !freqs[choice(r, C.aprsFreq) - 1]) note("missing_refs");
		} else if (report) reports.add(choice(r, C.aprsReport));
		if (!tot) note("tot_off");
		for (const code of lost) note(code);
		if (listenBand(c.rxHz) || listenBand(c.txHz)) note("listen_only");
		else if (!c.rxOnly && !inRange(c.txHz)) {
			c.rxOnly = true;
			note("tx_range");
		}
		return followListen(c);
	};
	const channels = new Map(), stationsOf = new Map(L.stations.map((S) => [S, []]));
	for (const row of kept) {
		// a zone names a channel by its line in the file, and no zone names a station
		const c = row.station ? station(row) : channel(row);
		channels.set(row.station ? row : row.line, c);
		stationsOf.get(row.station)?.push(c);
	}
	note("dmr_positioning", reports.size);

	const Z = L.zone, zones = [];
	tree[Z.list].forEach((r, i) => {
		const lines = members(r, Z.members), there = lines.map((n) => channels.get(n)).filter(Boolean);
		note("missing_refs", lines.filter((n) => n > C.last || !inFile.has(n)).length);
		if (there.length > LIMITS.zoneChannels) note("zone_cut");
		record = `Zone ${r.line}`;
		if (choice(tree[Z.hidden.list][i], Z.hidden) && zones.length < LIMITS.zones) note("zone_hidden");
		zones.push({ name: name(r[Z.name], `Zone ${r.line}`), channels: there.slice(0, LIMITS.zoneChannels), slot: null });
	});
	note("too_many_zones", Math.max(0, zones.length - LIMITS.zones));
	for (const [S, list] of stationsOf) {
		for (let i = 0; i < list.length; i += LIMITS.zoneChannels) {
			const part = list.slice(i, i + LIMITS.zoneChannels);
			note(zones.length < LIMITS.zones ? "stations" : "stations_no_zone", part.length);
			zones.push({ name: i ? `${S.zone} ${i / LIMITS.zoneChannels + 1}` : S.zone, channels: part, slot: null });
		}
	}

	const D = L.dtmf;
	const dtmfContacts = tree[D.list].filter((r) => r[D.text].length).map((r) => {
		record = `DTMF M${r.line}`;
		const code = latin(r[D.text]).replace(/[EF]/g, (c) => D.letters[c]);
		return { number: r.line, name: `M${r.line}`, code: validDtmf(code) ? code : refuse("digits") };
	});

	// The digital contact list: private calls go into the DMR ID database, each ID once
	const I = L.idList, users = new Map();
	for (const r of tree[I.list]) {
		record = `${I.as} ${r.line}`;
		const person = choice(r, I.type) === "private", id = number(r, I.id), [list, ...order] = I.texts, all = order.map((k) => r[list][k]).filter((s) => s).join(" "), shown = clean(all).slice(0, ID_TEXT);
		const whole = id && shown && person && !(byte(r, I.alert.at) & I.alert.mask) && !users.has(id) && shown === all && !I.more.some((k) => r[list][k]);
		if (!whole) note("id_list");
		if (id && shown && person && !users.has(id)) users.set(id, shown);
	}
	if (users.size) {
		writeIds(m.base, [...users].map(([id, s]) => ({ id, text: s })), { textLen: ID_TEXT });
		m.iddb = readHeader(m.base.bytes);
	}

	for (const [code, lists] of Object.entries(L.lost)) note(code, lists.reduce((n, id) => n + tree[id].length, 0));
	const unlike = ({ at: [id, at], n, blank }) => tree[id].subarray(at, at + n * blank.length).some((x, i) => x !== blank[i % blank.length]);
	if (L.keys.lists.some((id) => tree[id].length) || L.keys.tables.some(unlike)) note("encryption");
	// always: a file has many more settings than a codeplug has places for
	note("cps_settings");

	Object.assign(m, {
		channels: [...channels.values()], contacts: [...contacts.values()], rxLists: [...rxLists.values()], aprs: [...aprs.values()],
		zones: zones.slice(0, LIMITS.zones), dtmfContacts,
	});
	const counts = { channels: channels.size, contacts: contacts.size, rxLists: rxLists.size, zones: m.zones.length };
	return { from: L.id, counts, notes: [...notes].map(([code, n]) => ({ code, n })) };
}
