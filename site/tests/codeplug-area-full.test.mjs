// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// A nearly full settings area (docs/spec/codeplug-settings.md 7): Problems judges the area as it will be written, the
// signaling tones included, and encode() writes it once, so what fits in the end never fails on the way.

import { test } from "node:test";
import assert from "node:assert/strict";
import { decode, encode, empty, newChannel, remove, validate } from "../static/js/codeplug/model.js";
import { setKind } from "../static/js/codeplug/channelmodes.js";
import { CodeplugImage } from "../static/js/codeplug/image.js";
import { crc32 } from "../static/js/flasher/bytes.js";
import { KV_ADDR, KV_SIZE, KV_HDR, KEYS, RECORD_KEYS, decodeArea, encodeArea, getValue, getKey, getRecord } from "../static/js/codeplug/kv.js";

const TONES = RECORD_KEYS.map((row) => row.name), SCALARS = KEYS.map((row) => row.name);
const tone = () => ({ dmr: 2, fm: 2, hz: [1000, 0, 0, 0, 0, 0, 0, 0, 0, 0], ms: [100, 0, 0, 0, 0, 0, 0, 0, 0, 0] });
const set = (m, names, v) => names.forEach((k) => (m.general[k] = v()));
const again = (m) => decode(encode(m));
const full = (m) => validate(m).filter((p) => p.code === "settings_area_full");
const used = (m) => decodeArea(encode(m).bytes).entries.reduce((n, e) => n + 4 + e.value.length, 0);
const MAX = KV_SIZE - KV_HDR;

function addP25(m, n) {
	const from = m.channels.length;
	for (let i = from; i < from + n; i++) {
		const c = newChannel({ number: i + 1, name: `P25 ${i + 1}`, rxHz: 451000000 + i * 12500, txHz: 451000000 + i * 12500 });
		m.channels.push(c);
		setKind(m, c, 2);
	}
	return m;
}
const TAG = used(addP25(empty(), 1));	// one channel's tag in the area
const room = (left) => Math.floor((MAX - left) / TAG);	// the channels that leave at least left bytes
// A codeplug whose area holds one key the editor doesn't know, of the given length
const withUnknown = (len) => {
	const { bytes } = CodeplugImage.blank();
	bytes.set(encodeArea([{ key: 0x7001, value: new Uint8Array(len).fill(0xAA) }]), KV_ADDR);
	return decode(new CodeplugImage(bytes));
};

test("signaling tones that don't fit beside the channels' tags are an error, not a failed save", () => {
	const m = again(addP25(empty(), room(40)));
	assert.deepEqual(full(m), []);
	set(m, TONES, tone);
	const [p, ...more] = full(m);
	assert.ok(p, "Problems names the full area");
	assert.deepEqual([p.level, p.params.max, more.length], ["error", MAX, 0]);
	assert.ok(p.params.used > MAX);
	assert.throws(() => encode(m), RangeError);
});

test("channels deleted and tones set in one go: the room the tags leave counts", () => {
	const m = again(addP25(empty(), room(0)));
	remove(m, "channels", m.channels.slice(0, 100));
	set(m, TONES, tone);
	assert.deepEqual(full(m), []);
	const d = again(m);
	assert.equal(d.channels.filter((c) => c.kind === 2).length, room(0) - 100);
	assert.deepEqual(d.general.sigIdle, tone());
});

test("tones and settings cleared and channels added in one go: the room the keys leave counts", () => {
	let m = addP25(empty(), room(160));
	set(m, TONES, tone);
	set(m, SCALARS.filter((k) => k.endsWith("Tone")), () => true);
	m = again(m);
	set(m, [...TONES, ...SCALARS], () => null);
	addP25(m, room(0) - m.channels.length);
	assert.deepEqual(full(m), []);
	const d = again(m);
	assert.equal(d.channels.filter((c) => c.kind === 2).length, room(0));
	assert.ok([...TONES, ...SCALARS].every((k) => d.general[k] === null));
});

test("exactly full is fine, one byte more is an error; without any channel mode it is shown for the radio's settings", () => {
	const tones = TONES.length * (4 + 32);
	for (const [over, codes] of [[0, []], [1, ["general"]]]) {
		const m = withUnknown(MAX - 4 - tones + over);
		assert.deepEqual(full(m), []);
		set(m, TONES, tone);
		assert.deepEqual(full(m).map((p) => p.table), codes);
		if (over) assert.throws(() => encode(m), RangeError);
		else assert.equal(used(m), MAX);
	}
});

test("a value the setting can't take isn't written, and isn't counted", () => {
	const m = withUnknown(MAX - 4);
	m.general.sigEnd = { ...tone(), dmr: 9 };
	m.general.arsServer = -1;
	assert.deepEqual(full(m), []);
	assert.deepEqual(validate(m).filter((p) => p.level === "error").map((p) => p.field).sort(), ["arsServer", "sigEnd"]);
	const { entries } = decodeArea(encode(m).bytes);
	assert.deepEqual(entries.map((e) => e.key), [0x7001]);
});

test("a longer record of a later version keeps its bytes, and they count", () => {
	const row = RECORD_KEYS[0], { bytes } = CodeplugImage.blank();
	const long = new Uint8Array(60).fill(0x55);
	long.set(new Uint8Array(32));
	bytes.set(encodeArea([{ key: row.key, value: long }, { key: 0x7001, value: new Uint8Array(MAX - 4 - 64) }]), KV_ADDR);
	const m = decode(new CodeplugImage(bytes));
	m.general[row.name] = tone();
	assert.deepEqual(full(m), []);
	const { entries } = decodeArea(encode(m).bytes);
	assert.deepEqual(getRecord(entries, row), tone());
	assert.deepEqual([...getValue(entries, row.key).slice(32)], [...long.slice(32)]);
	m.general.callEndTone = true;
	assert.equal(full(m).length, 1);
});

test("an area of a newer version is left alone, and an unedited one keeps its bytes, repeated keys included", () => {
	const m = addP25(empty(), 3), area = (b) => b.slice(KV_ADDR, KV_ADDR + KV_SIZE);
	const stored = encode(m).bytes;
	const newer = stored.slice();
	newer[KV_ADDR + 4] = 2;
	const n = decode(new CodeplugImage(newer));
	set(n, TONES, tone);
	assert.deepEqual(full(n), []);
	assert.deepEqual(area(encode(n).bytes), area(newer));
	// two entries of one key, as a foreign writer could leave them
	const twice = stored.slice(), s = encodeArea([{ key: 3, value: Uint8Array.of(1) }, { key: 4, value: Uint8Array.of(0) }]);
	s[KV_HDR + 5] = 3;
	const crc = crc32(s.subarray(KV_HDR, KV_HDR + 10));
	s.set([crc & 0xFF, (crc >>> 8) & 0xFF, (crc >>> 16) & 0xFF, crc >>> 24], 8);
	twice.set(s, KV_ADDR);
	const d = decode(new CodeplugImage(twice));
	d.channels.forEach((c) => (c.name += "x"));
	assert.equal(getKey(decodeArea(twice).entries, KEYS.find((k) => k.key === 3)), true);
	assert.deepEqual(area(encode(d).bytes), area(twice));
});
