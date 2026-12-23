// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The browser's own USB and serial errors in the codeplug editor: the page has the text of each in every language, so
// none shows as its key. The page's texts are the ones the site's build puts into it (build.py codeplug_page).

import assert from "node:assert/strict";
import { test } from "node:test";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { browserErrorKey } from "../static/js/flasher/link.js";

// codeplug_page with the site's catalogs, its template and output left out: {language: the texts in the page}
const PAGE = `
import json, re
from types import SimpleNamespace
from rfoundrysite import i18n
from rfoundrysite.build import Site
site, texts = Site.__new__(Site), {}
site.i18n, site.asset_version, site.sentry_dsn = i18n.Catalogs("i18n"), "", ""
site.tpl = SimpleNamespace(render=lambda *a: "", partial=lambda *a: "")
site.page = lambda lang, *a, scripts, **k: texts.update({lang: json.loads(re.search(r'id="i18n">(.*?)</script>', scripts, re.S)[1])})
for lang in site.i18n.codes:
	site.codeplug_page(lang)
print(json.dumps(texts))
`;

const errors = [
	["NetworkError", "Failed to open serial port."],
	["NetworkError", "The device has been lost."],
	["NetworkError", "Unable to claim interface."],
	["InvalidStateError", "The port is already open."],
	["SecurityError", "Failed to execute 'requestPort' on 'Serial': Must be handling a user gesture to show a permission request."],
	["SecurityError", "Access denied."],
	["SecurityError", "The request was blocked."],
	["NotAllowedError", "Permission denied."],
	["NotFoundError", "The device was disconnected."],
	["BreakError", "Break received."],
	["NotSupportedError", "Not a serial device this page can use."],
];

test("every USB and serial error of the browser has its text in the editor page", () => {
	const pages = JSON.parse(execFileSync("python3", ["-c", PAGE], { cwd: fileURLToPath(new URL("..", import.meta.url)), encoding: "utf8" }));
	assert.ok(Object.keys(pages).length > 1 && pages.en["editor.title"], "the pages' texts");
	const missing = [];
	for (const [name, message] of errors) {
		const key = browserErrorKey(new DOMException(message, name));
		assert.ok(key, `${name}: ${message}`);
		for (const [lang, texts] of Object.entries(pages)) if (!texts[key]) missing.push(`${lang} ${key}`);
	}
	assert.deepEqual(missing, []);
});
