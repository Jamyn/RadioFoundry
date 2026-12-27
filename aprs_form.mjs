// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// node aprs_form.mjs RECORDS.js IN.g77 OUT.g77: replaces the APRS configurations of a file from the CPS with the same ones as RadioFoundry's editor writes them
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
const [records, from, to] = process.argv.slice(2);
if (records === "dump") {
	const b = readFileSync(from);
	for (let i = 0; i < 8; i++) console.log(`  ${i + 1} ${b.subarray(0x1588 + i * 64, 0x15C8 + i * 64).toString("hex").replace(/(..)/g, "$1 ")}`);
	process.exit(0);
}
const { APRS_SIZE, encodeAprs, decodeAprs } = await import(pathToFileURL(resolve(records)));
const BASE = 0x1588;	// layout/layout.md, APRS.csv
const file = new Uint8Array(readFileSync(from));
const hex = (r) => Buffer.from(r).toString("hex").replace(/(..)/g, "$1 ").trim();
JSON.parse(readFileSync(new URL("aprs_form.json", import.meta.url))).forEach((c, i) => {
	const r = file.subarray(BASE + i * APRS_SIZE, BASE + (i + 1) * APRS_SIZE);
	console.log(`${c.name}\n  the CPS     ${hex(r)}`);
	r.fill(0xFF);
	const a = { name: c.name, ssid: c.ssid, path1: c.path1, path2: c.path2, symTable: "/\\"[c.table], symCode: String.fromCharCode(33 + c.icon), comment: c.comment,
		lat: c.lat, lon: c.lon, txHz: Math.round(Number(c.mhz || 0) * 1e6), baud300: false, useFixed: true, qsy: false, silent: false, ambiguity: 0 };
	encodeAprs(a, r);
	console.log(`  RadioFoundry  ${hex(r)}`);
	const back = decodeAprs(r);
	for (const k of Object.keys(a)) if (back[k] !== a[k]) throw new Error(`${c.name} ${k}: ${a[k]} reads back as ${back[k]}`);
});
writeFileSync(to, file);
