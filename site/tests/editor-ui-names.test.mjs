// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// What a screen reader is given in the codeplug editor: a name for each table, cell editor, row control and dialog, and
// an announcement when a value is refused. The whole page in Node (editorpage.mjs): attributes only, no screen reader.

import assert from "node:assert/strict";
import { openEditor, codeplug, pageTest as test } from "./editorpage.mjs";

async function start(tab = "Channels") {
	const p = await openEditor();
	await p.open("a.bin", codeplug("Ch"));
	p.tab(tab);
	return p;
}
const label = (e) => e.attrs["aria-label"];
const cell = (p, i, key) => p.root.querySelector(`tr[data-i="${i}"] td[data-col="${p.S.grid.g.columns.findIndex((c) => c.key === key)}"]`);
const alerts = (at) => at.all().filter((e) => e.attrs.role === "alert" && !e.hidden && e.textContent).map((e) => e.textContent);
const dialog = (p) => p.dialogs().at(-1);
const byId = (at, id) => at.all().find((e) => e.id === id);

test("a cell's editor says its column and row, a text, a list and a tone alike", async () => {
	const p = await start();
	for (const [key, column] of [["name", "Name"], ["power", "Power"], ["rxTone", "RX Tone"]]) {
		await cell(p, 1, key).fire("dblclick");
		const input = p.root.querySelector("td.editing").all().find((e) => ["INPUT", "SELECT"].includes(e.tagName));
		assert.equal(label(input), `${column}: Ch 2`);
		await input.fire("keydown", { key: "Escape" });
	}
});

test("the searchable list's own text box takes the field's name", async () => {
	await start();	// combo.js reads the page's texts as it loads
	const { combo } = await import("../static/js/editor/combo.js");
	const box = document.createElement("input"), was = globalThis.TomSelect;
	globalThis.TomSelect = class {
		constructor() { Object.assign(this, { control_input: box, wrapper: document.createElement("div") }); }
		on() {}
		hook() {}
	};
	try {
		const input = document.createElement("input");
		document.createElement("div").append(input);
		input.setAttribute("aria-label", "RX Tone: Ch 2");
		combo(input, { values: [], accept: () => "", none: "None" });
	} finally {
		globalThis.TomSelect = was;
	}
	assert.equal(label(box), "RX Tone: Ch 2");
});

test("a table and each of its rows' controls have their own name, which follows a rename", async () => {
	const p = await start();
	assert.equal(label(p.root.querySelector("table.grid")), "Channels");
	const names = () => p.root.querySelectorAll("tbody tr").map((tr) => [label(tr.querySelector("input")), label(tr.querySelector("button"))]);
	assert.match(names()[0].join(), /: Ch 1,.*: Ch 1$/);
	assert.equal(new Set(names().flat()).size, 8);
	p.set(p.model.channels[0], "name", "Renamed");
	assert.match(names()[0].join(), /: Renamed,.*: Renamed$/);
});

test("a value a cell refuses marks the cell's editor", async () => {
	const p = await start();
	await cell(p, 0, "rxHz").fire("dblclick");
	const input = p.root.querySelector("td.editing input");
	input.value = "abc";
	await input.fire("keydown", { key: "Enter" });
	assert.equal(input.attrs["aria-invalid"], "true");
	await input.fire("input");
	assert.equal(input.attrs["aria-invalid"], "false");
});

test("every dialog has its title as its name", async () => {
	const p = await start(), named = () => assert.equal(label(dialog(p)), p.title());
	p.root.querySelector("td.grid-open button").click();
	assert.match(p.title(), /Ch 1/);
	named();
	p.cancel();
	cell(p, 0, "name").click();
	p.press("Move To");
	named();
	p.cancel();
	p.tab("Zones");
	p.press("Add");
	named();
	p.cancel();
});

test("a form that Save refuses announces why, and marks the field", async () => {
	const p = await start();
	p.root.querySelector("td.grid-open button").click();
	assert.deepEqual(alerts(dialog(p)), []);
	const rx = byId(dialog(p), "f-rxHz");
	rx.value = "abc";
	p.answer("Save");
	assert.match(alerts(dialog(p)).join(), /RX/);
	assert.equal(rx.attrs["aria-invalid"], "true");
	assert.notEqual(byId(dialog(p), "f-name").attrs["aria-invalid"], "true");
	const name = byId(dialog(p), "f-name");
	name.value = "";
	rx.value = "446.5";
	p.answer("Save");
	assert.deepEqual([rx.attrs["aria-invalid"], name.attrs["aria-invalid"]], ["false", "true"]);
});

test("Move To, Bulk Edit and the Radio tab announce a refused value too", async () => {
	const p = await start();
	cell(p, 0, "name").click();
	p.press("Move To");
	dialog(p).querySelector("input").value = "99";
	p.answer("Move");
	assert.equal(alerts(dialog(p)).length, 1);
	p.cancel();
	for (const box of p.root.querySelectorAll("tbody td.grid-check input").slice(0, 2)) { box.checked = true; box.fire("change"); }
	p.press("Bulk Edit (2)");
	const pick = dialog(p).querySelector("select");
	pick.selectedIndex = pick.querySelectorAll("option").findIndex((o) => /RX.*MHz|^RX$/.test(o.textContent));
	await pick.fire("change");
	dialog(p).querySelectorAll("input").at(-1).value = "abc";
	p.answer("Apply");
	assert.equal(alerts(dialog(p)).length, 1);
	p.cancel();
	p.tab("Radio");
	const id = byId(p.root, "g-dmrId");
	id.value = "abc";
	await id.fire("change");
	assert.equal(alerts(p.root).length, 1);
	assert.equal(id.attrs["aria-invalid"], "true");
	id.value = "42";
	await id.fire("change");
	assert.deepEqual([alerts(p.root), id.attrs["aria-invalid"]], [[], "false"]);
});
