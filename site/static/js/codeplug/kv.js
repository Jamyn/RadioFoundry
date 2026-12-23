// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The codeplug settings area (docs/spec/codeplug-settings.md): keyed values in one 4 KB sector of the EEPROM image,
// for settings the open-firmware layout has no field for. Entries are {key, value: Uint8Array}, in the area's order.
// A writer keeps the keys it doesn't know byte for byte and never writes over an area of a version it doesn't know.

import { EE } from "./image.js";
import { crc32 } from "../flasher/bytes.js";
import { KINDS } from "./modes.js";
import { ID_MAX } from "./modebytes.js";

export { ID_MAX };

export const KV_ADDR = EE + 0x0E000;
export const KV_SIZE = 0x1000;
export const KV_VERSION = 1;
export const KV_HDR = 16;	// the header length this version writes
const MAGIC = [0x52, 0x46, 0x4B, 0x56];	// "RFKV"

// The scalar keys the editor knows (3), one row each: the codeplug model's field, the key, its type (3.1: uint, int,
// bool, enum or id), the bytes a writer stores and the setting's range. A key's meaning never changes. A new key is
// a row here, a row in the spec's table and a field on the Radio tab; decoding, encoding and validation follow the row
export const KEYS = [
	{ name: "arsServer", key: 0x0001, type: "id", size: 4, min: 0, max: ID_MAX },
	{ name: "ipGateway", key: 0x0002, type: "id", size: 4, min: 0, max: ID_MAX },
	{ name: "callEndTone", key: 0x0003, type: "bool", size: 1, min: 0, max: 1 },
	{ name: "totWarnTone", key: 0x0004, type: "bool", size: 1, min: 0, max: 1 },
	{ name: "batteryTone", key: 0x0005, type: "bool", size: 1, min: 0, max: 1 },
	{ name: "txDenyTone", key: 0x0006, type: "bool", size: 1, min: 0, max: 1 },
];
export const KEY = Object.fromEntries(KEYS.map((k) => [k.name, k.key]));

// The record keys the editor knows (3.2): one per signaling tone event (Settings > Signaling tones), 32 bytes each: the
// outputs for DMR and FM (0 the radio's own sound, 1 off, 2 speaker, 3 on air, 4 both), then ten frequencies (u16) and ten
// lengths in 10 ms units; the first five of each come first, as the first version's 17 byte record had them, and the
// other five follow. In the model a record is {dmr, fm, hz: [10], ms: [10]}, the lengths in ms (0 ends the chain);
// null is an absent key. air: the event has an on-air copy (the end of a reception has none); fmAir: and FM sends it
export const SIG_STEPS = 10;
export const SIG_BASE = 5;	// the steps laid out as the first version's record had them
export const SIG_HZ_MAX = 3400;
export const SIG_HZ_UNIT = 10;	// frequencies are multiples of this
export const SIG_MS_MAX = 900;	// a step's length, and the chain's total: the radio cuts it to this
export const SIG_REC_LEN = 2 + 3 * SIG_STEPS;
// Byte offsets of step i's frequency and length in a record
const recHz = (i) => i < SIG_BASE ? 2 + 2 * i : 2 + 3 * SIG_BASE + 2 * (i - SIG_BASE);
const recMs = (i) => i < SIG_BASE ? 2 + 2 * SIG_BASE + i : 2 + 3 * SIG_BASE + 2 * (SIG_STEPS - SIG_BASE) + (i - SIG_BASE);
export const RECORD_KEYS = [
	{ name: "sigBegin", key: 0x0007, type: "record", air: true, fmAir: true },
	{ name: "sigEnd", key: 0x0008, type: "record", air: true, fmAir: true },
	{ name: "sigIdle", key: 0x0009, type: "record", air: false, fmAir: false },
];
const SCALAR_MAX = 8;	// a scalar's widest value

const u16 = (b, o) => b[o] | (b[o + 1] << 8);
const u32 = (b, o) => (b[o] | (b[o + 1] << 8) | (b[o + 2] << 16) | (b[o + 3] << 24)) >>> 0;

// The area in an image's bytes: {state, entries}. state: "valid"; "empty" (an erased sector); "bad" (anything else
// that isn't a valid area, version 0 too); "newer" (our magic with a later version). Only a valid area has entries
export function decodeArea(bytes) {
	const s = bytes.subarray(KV_ADDR, KV_ADDR + KV_SIZE);
	if (s.length < KV_SIZE) return { state: "empty", entries: [] };
	if (!MAGIC.every((x, i) => s[i] === x)) return { state: s.every((x) => x === 0xFF) ? "empty" : "bad", entries: [] };
	// no version 0 was ever written: a damaged byte, not a later version's area that must be left alone
	if (s[4] !== KV_VERSION) return { state: s[4] > KV_VERSION ? "newer" : "bad", entries: [] };
	const hdr = s[5], len = u16(s, 6);
	if (hdr < KV_HDR || hdr + len > KV_SIZE) return { state: "bad", entries: [] };
	const data = s.subarray(hdr, hdr + len);
	if (crc32(data) !== u32(s, 8)) return { state: "bad", entries: [] };
	const entries = [];
	for (let o = 0; o < len;) {
		if (o + 4 > len) return { state: "bad", entries: [] };
		const key = u16(data, o), n = u16(data, o + 2);
		if (o + 4 + n > len) return { state: "bad", entries: [] };
		entries.push({ key, value: data.slice(o + 4, o + 4 + n) });
		o += 4 + n;
	}
	return { state: "valid", entries };
}

// A key's value: the first entry's (4, "one entry per key"), or null when absent
export function getValue(entries, key) {
	return entries.find((e) => e.key === key)?.value ?? null;
}

// Entries with key set to value: replaced in place, appended when new; later entries of the key dropped
export function setValue(entries, key, value) {
	const out = [];
	let done = false;
	for (const e of entries) {
		if (e.key !== key) out.push(e);
		else if (!done) {
			out.push({ key, value: Uint8Array.from(value) });
			done = true;
		}
	}
	if (!done) out.push({ key, value: Uint8Array.from(value) });
	return out;
}

// Entries without key (every entry of it)
export function deleteValue(entries, key) {
	return entries.filter((e) => e.key !== key);
}

// Entries as a writer keeps them: the first of each key, in order
export function dedupe(entries) {
	const seen = new Set();
	return entries.filter((e) => !seen.has(e.key) && seen.add(e.key));
}

// Whether v is a value row's setting takes: a bool is true or false, the others an integer in the row's range
export function keyValid(row, v) {
	return row.type === "bool" ? typeof v === "boolean" : Number.isInteger(v) && v >= row.min && v <= row.max;
}

// A scalar key's setting as row describes it: a number, or true or false for a bool; null when the key is absent or
// holds a value the setting can't take (empty, longer than a scalar, past 32 bits, outside the range), which reads as
// absent (3.1). A shorter value zero-extends, an int sign-extends from its stored length
export function getKey(entries, row) {
	const v = getValue(entries, row.key);
	if (!v || v.length === 0 || v.length > SCALAR_MAX) return null;
	if (row.type === "bool") return v.some((x) => x !== 0);
	const fill = row.type === "int" && (v[v.length - 1] & 0x80) ? 0xFF : 0;
	let n = 0;
	for (let i = 0; i < 4; i++) n += (i < v.length ? v[i] : fill) * 2 ** (8 * i);
	for (let i = 4; i < v.length; i++) if (v[i] !== fill) return null;
	if (row.type === "int") {
		if (v.length > 4 && (n >= 2 ** 31) !== (fill !== 0)) return null;
		if (n >= 2 ** 31) n -= 2 ** 32;
	}
	return keyValid(row, n) ? n : null;
}

// The value a writer stores for a scalar: row.size bytes, little endian. A scalar is written whole (4)
export function keyValue(row, v) {
	const n = row.type === "bool" ? (v ? 1 : 0) : v;
	return Uint8Array.from({ length: row.size }, (_, i) => Math.floor(n / 2 ** (8 * i)) & 0xFF);
}

export function idValue(id) {
	return Uint8Array.of(id & 0xFF, (id >>> 8) & 0xFF, (id >>> 16) & 0xFF, (id >>> 24) & 0xFF);
}

// Whether rec is a record row's setting takes: the outputs the event has, a frequency up to 3400 Hz in steps of 10, each
// length a multiple of 10 ms up to 900
export function recordValid(row, rec) {
	if (!rec || !Array.isArray(rec.hz) || !Array.isArray(rec.ms) || rec.hz.length !== SIG_STEPS || rec.ms.length !== SIG_STEPS) return false;
	const out = (v, air) => Number.isInteger(v) && v >= 0 && v <= 4 && (air || (v !== 3 && v !== 4));
	return out(rec.dmr, row.air) && out(rec.fm, row.fmAir)
		&& rec.hz.every((x) => Number.isInteger(x) && x >= 0 && x <= SIG_HZ_MAX && x % SIG_HZ_UNIT === 0)
		&& rec.ms.every((x) => Number.isInteger(x) && x >= 0 && x <= SIG_MS_MAX && x % 10 === 0);
}

// A record key's setting: null when the key is absent or holds what the setting can't take, which reads as absent
// (3.1). A shorter value reads with the missing fields zero, a longer one (a later version's) from the front
export function getRecord(entries, row) {
	const v = getValue(entries, row.key);
	if (!v || v.length === 0) return null;
	const b = new Uint8Array(SIG_REC_LEN);
	b.set(v.subarray(0, SIG_REC_LEN));
	const rec = { dmr: b[0], fm: b[1], hz: [], ms: [] };
	for (let i = 0; i < SIG_STEPS; i++) {
		rec.hz.push(u16(b, recHz(i)));
		rec.ms.push(b[recMs(i)] * 10);
	}
	return recordValid(row, rec) ? rec : null;
}

// The value a writer stores for a record: its 32 bytes. A stored value longer than that keeps the bytes after them (4)
export function recordValue(rec, old = null) {
	const b = new Uint8Array(Math.max(SIG_REC_LEN, old ? old.length : 0));
	if (old) b.set(old);
	b[0] = rec.dmr;
	b[1] = rec.fm;
	for (let i = 0; i < SIG_STEPS; i++) {
		b[recHz(i)] = rec.hz[i] & 0xFF;
		b[recHz(i) + 1] = rec.hz[i] >> 8;
		b[recMs(i)] = rec.ms[i] / 10;
	}
	return b;
}

export const sameRecord = (a, b) => a === b || (a != null && b != null && a.dmr === b.dmr && a.fm === b.fm
	&& a.hz.every((x, i) => x === b.hz[i]) && a.ms.every((x, i) => x === b.ms[i]));

// The sector for entries (duplicates dropped): header, entries, 0xFF to the end. Throws when they don't fit. prev, a
// valid area's sector, gives its header length and the header bytes past the CRC, kept as found (2.4: a later
// version's fields and the continuation); a new area has them 0
export function encodeArea(entries, prev = null) {
	entries = dedupe(entries);
	const hdr = prev ? prev[5] : KV_HDR;
	const len = entries.reduce((n, e) => n + 4 + e.value.length, 0);
	if (hdr + len > KV_SIZE) throw new RangeError("codeplug settings area full");
	const s = new Uint8Array(KV_SIZE).fill(0xFF);
	let o = hdr;
	for (const e of entries) {
		s[o] = e.key & 0xFF;
		s[o + 1] = e.key >> 8;
		s[o + 2] = e.value.length & 0xFF;
		s[o + 3] = e.value.length >> 8;
		s.set(e.value, o + 4);
		o += 4 + e.value.length;
	}
	s.set(MAGIC, 0);
	s[4] = KV_VERSION;
	s[5] = hdr;
	s[6] = len & 0xFF;
	s[7] = len >> 8;
	const crc = crc32(s.subarray(hdr, hdr + len));
	s.set(idValue(crc), 8);
	if (prev) s.set(prev.subarray(12, hdr), 12);
	else s.fill(0, 12, hdr);
	return s;
}

// Write entries into an image's bytes as the area, only when the sector's bytes change. Refuses (returns false,
// writes nothing) over an area of a newer version. True when the sector holds the entries afterwards
export function putArea(bytes, entries) {
	const state = decodeArea(bytes).state;
	if (state === "newer") return false;
	const have = bytes.subarray(KV_ADDR, KV_ADDR + KV_SIZE);
	const s = encodeArea(entries, state === "valid" ? have : null);
	if (!s.every((x, i) => x === have[i])) have.set(s);
	return true;
}

// Entries with the keys an edit changes: vals is {name: value, or null for absent}, the names KEYS' and RECORD_KEYS'.
// The same array when every key already reads as asked
export function keyEntries(entries, vals) {
	let out = entries;
	for (const row of KEYS) {
		if (!(row.name in vals)) continue;
		const v = vals[row.name] ?? null;
		if (getKey(entries, row) === v) continue;
		out = v === null ? deleteValue(out, row.key) : setValue(out, row.key, keyValue(row, v));
	}
	for (const row of RECORD_KEYS) {
		if (!(row.name in vals)) continue;
		const v = vals[row.name] ?? null;
		if (sameRecord(getRecord(entries, row), v)) continue;
		out = v === null ? deleteValue(out, row.key) : setValue(out, row.key, recordValue(v, getValue(out, row.key)));
	}
	return out;
}

// keyEntries written onto the area, which is left alone when they change nothing, and refused when it is newer (false)
export function putKeys(bytes, vals) {
	const area = decodeArea(bytes);
	// an invalid area starts a new one: nothing in it could be read (4)
	const entries = dedupe(area.entries), out = keyEntries(entries, vals);
	return out === entries || putArea(bytes, out);
}

const sameBytes = (a, b) => a === b || (a != null && b != null && a.length === b.length && a.every((x, i) => x === b[i]));

// The keys that name systems by number, or are kept by that number (channel-modes.md 4): systems, entries, secrets, tags
// and the types' own records, then targets, target lists, traffic keys and zone tags. One group: a part of it on
// another codeplug's systems would attach to the wrong one
export const inGroup = (key) => (key >= 0x0100 && key < 0x0A00) || (key >= 0x1000 && key < 0x1E00);
const SYSTEM = 0x0100, SETTING = 0x0A00, SYS_BLOCK = 28;

// Which systems, entries and traffic keys an area has, as text. A system counts by its type and its identity
// (channel-modes.md 7.1: the first L octets of its block), or by its name when it has none: another one at the same
// number is another system
function systemsIn(entries) {
	const out = [];
	for (const { key, value: v } of entries) {
		if (key >= SYSTEM && key < SYSTEM + 0x100) out.push(`${key}:${v[0]}:${(v[3] ? v.subarray(SYS_BLOCK, SYS_BLOCK + v[3]) : v.subarray(12, SYS_BLOCK)).join()}`);
		else if ((key >= 0x0200 && key < 0x0300) || (key >= 0x1900 && key < 0x1D00)) out.push(String(key));
	}
	return out.sort();
}

// Whether the editor shows a key's setting, so that a codeplug without it means "not set"
const shown = (key) => inGroup(key) || KEYS.some((k) => k.key === key) || RECORD_KEYS.some((k) => k.key === key) ||
	KINDS.some((k) => k.module.settings && key === SETTING + k.id);

const sector = (b) => b.subarray(KV_ADDR, KV_ADDR + KV_SIZE);
const keysThatDiffer = (a, b) => [...new Set([...a, ...b].map((e) => e.key))].filter((k) => !sameBytes(getValue(a, k), getValue(b, k)));

// An image's settings area alone, in place: small enough to keep for each radio
export const areaOf = (bytes) => bytes.slice(0, KV_ADDR + KV_SIZE);

// The bytes that hold a radio's own area: radio, as read now, or cut, as it was right before a write that didn't
// finish, when that write left no valid area there
export function ownArea(radio, cut) {
	const lost = cut && ["empty", "bad"].includes(decodeArea(radio).state) && decodeArea(cut).state === "valid";
	return lost ? cut : radio;
}

// The area a write to a radio sends, by the rules of docs/spec/codeplug-settings.md 7, put into file's bytes. base: the
// codeplug as encoded when this radio was last read or written, null when unknown; held: the radio's area then; cut:
// its area right before a write that didn't finish since. Throws RangeError when the keys don't fit together. Returns
// what to tell the user:
// replaced (systems of the radio that neither base nor file has are gone), undone (else: records of the systems group
// changed on the radio are gone), changed (settings changed on the radio since
// held stay), left (keys the editor doesn't know were left out), blocked (the radio's newer area takes no settings)
export function areaForWrite(file, radio, base = null, held = null, cut = null) {
	const own = ownArea(radio, cut);
	const f = decodeArea(file), r = decodeArea(own), b = base && decodeArea(base), h = base && held && decodeArea(held);
	const now = dedupe(f.entries), was = b ? dedupe(b.entries) : [], had = dedupe(r.entries);
	const told = { replaced: false, undone: false, changed: false, left: false, blocked: r.state === "newer" && now.length > 0 };
	const radios = () => { sector(file).set(sector(own)); return told; };
	if (r.state === "newer" || f.state === "bad" || f.state === "newer") return radios();
	const edited = new Set(b ? keysThatDiffer(was, now).filter(shown) : []);
	const since = new Set(h ? keysThatDiffer(dedupe(h.entries), had) : []);
	if (r.state !== "valid") {
		if (f.state !== "valid" || (b && !edited.size && !since.size)) return radios();
		// a key the editor doesn't know goes only back to the radio that held it
		const mine = (e) => shown(e.key) || (h ? sameBytes(getValue(h.entries, e.key), e.value) : !!b);
		if (now.every(mine)) return told;
		sector(file).set(encodeArea(now.filter(mine), sector(file)));
		return { ...told, left: true };
	}
	if (!b && f.state === "empty") return radios();
	const there = systemsIn(had).join();
	// a codeplug that never had anything of the group says nothing about the radio's
	const moved = [...since].some(inGroup) && [...was, ...now].some((e) => inGroup(e.key));
	const group = !b || ([...edited].some(inGroup) && there !== systemsIn(was).join()) || (moved && there !== systemsIn(dedupe(h.entries)).join());
	// a key of the group changed on the radio goes back to the codeplug's, unless it was one the codeplug doesn't show
	const undone = (key) => moved && since.has(key) && inGroup(key) && (getValue(was, key) || getValue(now, key) || !getValue(h.entries, key));
	const fromFile = (key) => edited.has(key) || (group && inGroup(key)) || (!b && shown(key)) || undone(key);
	let entries = had.filter((e) => !fromFile(e.key) || getValue(now, e.key));
	for (const e of now) if (fromFile(e.key)) entries = setValue(entries, e.key, e.value);
	const known = new Set([...systemsIn(was), ...systemsIn(now)]);
	told.replaced = group && systemsIn(had).some((x) => x.includes(":") && !known.has(x));
	told.undone = !!b && !told.replaced && (had.some((e) => inGroup(e.key) && (!edited.has(e.key) || since.has(e.key)) &&
		!sameBytes(e.value, getValue(entries, e.key))) || entries.some((e) => inGroup(e.key) && since.has(e.key) && !getValue(had, e.key)));
	told.left = !b && now.some((e) => !shown(e.key) && !sameBytes(getValue(had, e.key), e.value));
	told.changed = [...since].some((k) => shown(k) && !fromFile(k) && !inGroup(k) && !sameBytes(getValue(had, k), getValue(now, k)));
	const same = entries.length === had.length && entries.every((e, i) => e.key === had[i].key && sameBytes(e.value, had[i].value));
	if (same) return radios();
	sector(file).set(encodeArea(entries, sector(own)));
	return told;
}

// Whether a write of want's area replaces or removes settings of the radio that the editor shows; systems: whether the
// systems group counts
export function settingsLost(radio, want, systems) {
	const [had, now] = [radio, want].map((x) => dedupe(decodeArea(x).entries));
	return had.some((e) => shown(e.key) && (systems || !inGroup(e.key)) && !sameBytes(e.value, getValue(now, e.key)));
}

// An area known of a radio (its baseline, or its own as last held) after a write to it that didn't finish: tried is what
// that write sent, radio the bytes the radio holds now. A key that reads as tried has it was written. With no valid
// area left on the radio, nothing was
export function settledBase(base, tried, radio) {
	if (decodeArea(radio).state !== "valid") return base.slice();
	const area = (b) => dedupe(decodeArea(b).entries);
	const [was, sent, now] = [area(base), area(tried), area(radio)];
	let entries = was;
	for (const key of keysThatDiffer(was, sent)) {
		const v = getValue(sent, key);
		if (!sameBytes(v, getValue(now, key))) continue;
		entries = v ? setValue(entries, key, v) : deleteValue(entries, key);
	}
	const out = base.slice();
	if (entries !== was) putArea(out, entries);
	return out;
}
