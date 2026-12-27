// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// node make.mjs OUT.g77: an example codeplug, written byte by byte from docs/spec/codeplug-g77.md. Every name, ID and
// position is made up. Nothing here comes from a file saved by the CPS.
import { writeFileSync } from "node:fs";

const b = new Uint8Array(131072).fill(0xFF);
const put = (at, bytes) => b.set(bytes, at);
const text = (at, len, s) => { if (s.length > len) throw new Error(`too long: ${s}`); b.fill(0xFF, at, at + len); put(at, [...s].map((c) => c.charCodeAt(0))); };
const words = (at, list) => put(at, list.flatMap((n) => [n & 0xFF, n >> 8]));
const bcd = (n, digits = 8) => String(n).padStart(digits, "0").match(/../g).map((d) => parseInt(d, 16));	// high byte first
const mhz = (f) => bcd(Math.round(f * 1e5)).reverse();
const degrees = (v) => { const a = Math.round(Math.abs(v) * 1e4), n = (v < 0 ? 1 << 23 : 0) | Math.floor(a / 1e4) << 15 | a % 1e4; return [n >> 16, n >> 8 & 0xFF, n & 0xFF]; };
const tone = (t) => {
	if (!t) return [0xFF, 0xFF];
	const dcs = /^D(\d{3})([NI])$/.exec(t);
	const n = dcs ? parseInt(dcs[1], 16) | 0x8000 | (dcs[2] === "I" ? 0x4000 : 0) : parseInt(String(Math.round(t * 10)).padStart(4, "0"), 16);
	return [n & 0xFF, n >> 8];
};

const BANKS = [14224, 45504, 52688, 59872, 67056, 74240, 81424, 88608];
for (const at of BANKS) b.fill(0, at - 16, at);
b.fill(0, 32784, 32816);	// zones in use
b.fill(0, 120352, 120428);	// TG lists in use

const MODES = { Analog: 0, Digital: 1, "FM Broadcast": 2, AM: 3 };
function channel(n, name, mode, rx, tx, o = {}) {
	const bank = BANKS[(n - 1) >> 7], i = (n - 1) & 127, at = bank + i * 56, r = new Uint8Array(56);
	b[bank - 16 + (i >> 3)] |= 1 << (i & 7);
	r.set([...mhz(rx), ...mhz(tx)], 16);
	r[24] = MODES[mode]; r[25] = o.power ?? 0; r[27] = (o.tot ?? 0) / 15;
	r.set([...tone(o.rxTone), ...tone(o.txTone)], 32);
	const lat = degrees(o.lat ?? 0), lon = degrees(o.lon ?? 0);
	[r[29], r[28], r[26]] = lat; [r[36], r[31], r[30]] = lon;
	const digital = mode === "Digital";
	r[38] = (o.dmo ? 4 : 0) | ("lat" in o ? 8 : 0) | (o.noEco ? 0x20 : 0) | (o.noBeep ? 0x40 : 0) | (o.id ? 0x80 : 0);
	if (o.id) r.set([o.id >> 16, o.id >> 8 & 0xFF, o.id & 0xFF], 39);
	if (digital) { r[43] = o.list ?? 0; r[44] = o.cc ?? 1; r.set([(o.contact ?? 0) & 0xFF, (o.contact ?? 0) >> 8], 46); r[48] = (o.alias1 ?? 0) | (o.alias2 ?? 0) << 2; r[49] = o.slot === 2 ? 0x40 : 0; }
	r[45] = o.aprs ?? 0;
	r[51] = (o.wide && !digital ? 2 : 0) | (o.rxOnly ? 4 : 0) | (o.allSkip ? 0x10 : 0) | (o.zoneSkip ? 0x20 : 0) | (o.vox ? 0x40 : 0);
	r[55] = digital ? 0 : o.squelch ?? 0;
	put(at, r); text(at, 16, name);
}
function contact(n, name, id, type = 0, slot = 1) { const at = 95776 + (n - 1) * 24; text(at, 16, name); put(at + 16, [...bcd(id), type, 0, 0, slot]); }
function list(n, name, members) { const at = 120480 + (n - 1) * 80; b[120352 + n - 1] = members.length + 1; b.fill(0, at, at + 80); text(at, 16, name); words(at + 16, members); }
function zone(n, name, members) { const at = 32816 + (n - 1) * 176; b[32784 + ((n - 1) >> 3)] |= 1 << ((n - 1) & 7); b.fill(0, at, at + 176); text(at, 16, name); words(at + 16, members); }
function dtmf(n, name, code) { const at = 12168 + (n - 1) * 32; text(at, 16, name); b.fill(0xFF, at + 16, at + 32); put(at + 16, [...code].map((c) => "0123456789ABCD*#".indexOf(c))); }
function aprs(n, name, ssid, o) {
	const at = 5512 + (n - 1) * 64, r = new Uint8Array(64), str = (off, s) => r.set([...s].map((c) => c.charCodeAt(0)), off);
	r[8] = ssid; r.set(degrees(o.lat ?? 0).reverse(), 9); r.set(degrees(o.lon ?? 0).reverse(), 12);
	str(15, o.via1?.[0] ?? ""); r[21] = o.via1?.[1] ?? 0; str(22, o.via2?.[0] ?? ""); r[28] = o.via2?.[1] ?? 0;
	r[29] = o.table ?? 0; r[30] = o.icon.charCodeAt(0) - 0x21; str(31, o.comment ?? "");
	new DataView(r.buffer).setUint32(55, Math.round((o.mhz ?? 0) * 1e5), true);
	r[61] = (o.baud300 ? 1 : 0) | ("lat" in o ? 2 : 0) | (o.qsy ? 4 : 0) | (o.silent ? 8 : 0);
	r[62] = 0x53; r[63] = 0x41;
	put(at, r); text(at, 8, name);
}

text(224, 8, "Q0TEST"); put(232, bcd(1234567));
text(30016, 16, "Example codeplug"); text(30032, 16, "All data made up");

contact(1, "Group 1", 1); contact(2, "Group 2 any slot", 2); contact(3, "Group 3 slot 2", 3, 0, 2);
contact(4, "Private call", 7654321, 1); contact(5, "All call", 16777215, 2); contact(1024, "Last contact", 16777214);
b[95776 + 24 + 23] = 1;	// contact 2: no TS override
list(1, "Groups 1 to 3", [1, 2, 3]); list(2, "Group 1 only", [1]); list(76, "Last TG list", [1024, 1]);
dtmf(1, "All digits", "0123456789ABCD*#"); dtmf(2, "Short", "42"); dtmf(63, "Last DTMF", "*99#");
aprs(1, "Car", 9, { via1: ["WIDE1", 1], via2: ["WIDE2", 1], icon: ">", comment: "Example", mhz: 144.39 });
aprs(2, "House", 0, { via1: ["WIDE2", 2], icon: "-", comment: "Fixed position", mhz: 144.8, lat: 10.5, lon: -20.25, qsy: true });
aprs(8, "Last", 15, { table: 1, icon: "&", comment: "300 baud, silent", lat: -33.5, lon: 151.25, baud300: true, silent: true });

channel(1, "FM simplex", "Analog", 145.5, 145.5, { wide: true, tot: 180, squelch: 5, aprs: 1 });
channel(2, "FM CTCSS", "Analog", 145.6, 145, { tot: 180, rxTone: 88.5, txTone: 123, power: 1 });
channel(3, "FM DCS", "Analog", 433.5, 433.5, { tot: 60, rxTone: "D023N", txTone: "D754I", power: 9 });
channel(4, "FM all options", "Analog", 433.525, 433.525, { wide: true, tot: 495, squelch: 21, power: 10, vox: true, noBeep: true, noEco: true, allSkip: true, zoneSkip: true, lat: 10.5, lon: -20.25 });
channel(5, "FM receive only", "Analog", 446.1, 446.1, { rxOnly: true, tot: 60, squelch: 1 });
channel(6, "No TX timeout", "Analog", 145.525, 145.525, {});
channel(10, "DMR slot 1", "Digital", 439.5, 431.9, { cc: 1, contact: 1, list: 1, tot: 180 });
channel(11, "DMR slot 2", "Digital", 439.5, 431.9, { cc: 1, slot: 2, contact: 3, list: 2, tot: 180 });
channel(12, "DMR own ID", "Digital", 439.6, 432, { cc: 15, contact: 4, id: 1234568, alias1: 2, alias2: 3, tot: 60 });
channel(13, "DMR simplex", "Digital", 433.45, 433.45, { cc: 0, contact: 5, dmo: true, tot: 60 });
channel(20, "Broadcast FM", "FM Broadcast", 98.5, 98.5, { tot: 60 });
channel(21, "Air band AM", "AM", 121.85, 121.85, { tot: 60 });
channel(22, "AM on 145 MHz", "AM", 145.55, 145.55, { tot: 60 });	// RadioFoundry has no such channel: left out
channel(129, "Second block", "Analog", 145.575, 145.575, { tot: 60 });
channel(1024, "Last channel", "Digital", 439.7, 432.1, { cc: 7, contact: 1024, list: 76, tot: 60 });
zone(1, "FM", [1, 2, 3, 4, 5, 6]); zone(2, "DMR", [10, 11, 12, 13]); zone(3, "Receive only", [20, 21, 22, 5]); zone(68, "Last zone", [1024, 129, 1]);

writeFileSync(process.argv[2], b);
