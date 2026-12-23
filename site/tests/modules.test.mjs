// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Every module of the codeplug editor loads by itself, whichever a page or a tool starts from.

import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readdirSync } from "node:fs";

test("each codeplug module loads first", () => {
	const dir = new URL("../static/js/codeplug/", import.meta.url);
	const files = readdirSync(dir).filter((f) => f.endsWith(".js"));
	assert.ok(files.length > 10);
	const bad = files.filter((f) => {
		try {
			execFileSync(process.execPath, ["--input-type=module", "-e", `await import(${JSON.stringify(new URL(f, dir).href)})`], { stdio: "pipe", timeout: 20000 });
			return false;
		} catch { return true; }
	});
	assert.deepEqual(bad, []);
});
