// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The open-firmware CPS's codeplug file, .g77 (docs/spec/open-firmware-cps.md 7.8): the records of the image as they
// are, with the flash image's codeplug moved down to follow the EEPROM image's.

import { CodeplugImage, REGIONS, FL } from "./image.js";
import { zoneLayout, ZONE_BITMAP } from "./records.js";
import { classify, hasSettings } from "./detect.js";

export const G77_SIZE = 0x20000;
const MOVED = 0x90000;	// a flash codeplug address in the image, less its address in the file
const FLASH_CODEPLUG = FL + 0x7B000;

// The codeplug image in a .g77 file, or null when the bytes aren't one
export function g77Image(bytes) {
	if (bytes.length !== G77_SIZE) return null;
	const image = CodeplugImage.blank();
	for (const [lo, hi] of REGIONS) {
		if (lo >= FL && lo < FLASH_CODEPLUG) continue;	// the custom data: not in the file
		const from = lo < FL ? lo : lo - MOVED;
		image.bytes.set(bytes.subarray(from, from + hi - lo), lo);
	}
	const b = image.bytes, { layout } = classify(b);
	if (layout !== "openfw" && !(layout === "blank" && hasSettings(b))) return null;
	// only files with 80-channel zones have been seen (7.8), so one with the older zones isn't guessed at
	const zones = b.subarray(ZONE_BITMAP, ZONE_BITMAP + 9).some((x) => x);
	return zones && zoneLayout(b) !== 80 ? null : image;
}
