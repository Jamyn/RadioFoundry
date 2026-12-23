// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The buttons above a table (Delete, Duplicate, Move, Bulk Edit) act on the rows the user sees checked, else on the row
// the user went to, wherever sorting, filtering or an edit has put it since. The whole page in Node (editorpage.mjs).

import assert from "node:assert/strict";
import { openEditor, codeplug, pageTest as test } from "./editorpage.mjs";

const names = (p) => p.model.channels.map((c) => c.name).join();
const ALL = "Ch 1,Ch 2,Ch 3,Ch 4,Ch 5,Ch 6";
async function start() {
	const p = await openEditor();
	await p.open("a.bin", codeplug("Ch", { channels: 6 }));
	p.tab("Channels");
	return p;
}
const row = (p, name) => p.root.querySelectorAll("tbody tr").find((tr) => tr.querySelectorAll("td").some((td) => td.textContent === name));
const cell = (p, name, col = 1) => row(p, name).querySelector(`td[data-col="${col}"]`);
function check(p, name) {
	const box = row(p, name).querySelector("input");
	box.checked = !box.checked;
	box.fire("change");
}
function filter(p, text) {
	const el = p.root.querySelector(".ed-filter");
	el.value = text;
	el.fire("input");
}
const sort = (p) => p.root.querySelectorAll("th button").find((b) => b.textContent === "Name").click();
const button = (p, label) => p.root.querySelectorAll(".ed-actions button").find((b) => b.textContent.startsWith(label));
const ON_ROWS = ["Duplicate", "Delete", "Move Up", "Move Down", "Move To"];
const enabled = (p) => ON_ROWS.filter((l) => !button(p, l).disabled);

test("no row checked and none gone to: the buttons that need a row are off", async () => {
	const p = await start();
	assert.deepEqual(enabled(p), []);
	cell(p, "Ch 2").click();
	assert.deepEqual(enabled(p), ON_ROWS);
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 2,", ""));
	assert.deepEqual(enabled(p), [], "the row is gone, and no other one takes its place");
	p.undo();
	assert.equal(names(p), ALL);
});

test("a cell reached with the keyboard counts as a row gone to", async () => {
	const p = await start();
	await cell(p, "Ch 1", 0).fire("focusin");
	assert.deepEqual(enabled(p), ON_ROWS);
	await cell(p, "Ch 1", 0).fire("keydown", { key: "ArrowDown" });
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 2,", ""));
});

test("a checked row hidden by the filter is left alone: the row clicked is deleted", async () => {
	const p = await start();
	check(p, "Ch 1");
	filter(p, "Ch 5");
	assert.deepEqual(enabled(p), [], "nothing visible is checked or gone to");
	cell(p, "Ch 5").click();
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 5,", ""));
	filter(p, "");
	assert.equal(row(p, "Ch 1").querySelector("input").checked, true, "still checked once it shows again");
});

test("sorting after the click: the row clicked is deleted, not the one now in its place", async () => {
	const p = await start();
	cell(p, "Ch 1").click();
	sort(p);
	sort(p);
	assert.equal(p.S.grid.g.view[0].name, "Ch 6");
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 1,", ""));
});

test("Bulk Edit counts and changes only the checked rows that show", async () => {
	const p = await start();
	for (const n of ["Ch 1", "Ch 2", "Ch 3"]) check(p, n);
	assert.equal(button(p, "Bulk Edit").textContent, "Bulk Edit (3)");
	filter(p, "Ch 1");
	assert.equal(button(p, "Bulk Edit").textContent, "Bulk Edit (1)");
	assert.equal(button(p, "Bulk Edit").disabled, true);
	filter(p, "");
	assert.equal(button(p, "Bulk Edit").textContent, "Bulk Edit (3)");
});

test("Move Down twice moves the same row twice", async () => {
	const p = await start();
	cell(p, "Ch 1").click();
	p.press("Move Down");
	p.press("Move Down");
	assert.equal(names(p), "Ch 2,Ch 3,Ch 1,Ch 4,Ch 5,Ch 6");
});

test("an edit that moves its row in a sorted table, or out of the filter: the buttons stay with that row", async () => {
	const p = await start();
	sort(p);
	const edit = async (from, to) => {
		await cell(p, from).fire("dblclick");
		const input = p.root.querySelector("td.editing input");
		input.value = to;
		await input.fire("blur");
	};
	await edit("Ch 1", "Zed");
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 1,", ""));
	filter(p, "Ch");
	await edit("Ch 3", "Other");
	assert.deepEqual(enabled(p), [], "the edited row is hidden, and the one in its place wasn't gone to");
});

test("a row opened with its pencil is the row gone to", async () => {
	const p = await start();
	cell(p, "Ch 1").click();
	row(p, "Ch 5").querySelector("td.grid-open button").click();
	p.answer("Save");
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 5,", ""));
	check(p, "Ch 2");
	check(p, "Ch 2");
	assert.deepEqual(enabled(p), [], "checking a row and clearing it doesn't");
});

// The cell Tab goes to is passed on the way from a row back to the buttons, and counts as gone to
test("the table has one tab stop, in the row gone to: also after its pencil, and after a filter took the last one", async () => {
	const p = await start(), stops = () => p.root.querySelectorAll('td[tabindex="0"]').map((td) => td.parentNode.querySelector('td[data-col="1"]').textContent).join();
	assert.equal(stops(), "Ch 1");
	const open = async (name) => {
		await row(p, name).querySelector("td.grid-open button").click();
		p.answer("Save");
	};
	await open("Ch 5");
	assert.equal(stops(), "Ch 5");
	cell(p, "Ch 6").click();
	assert.equal(stops(), "Ch 6");
	filter(p, "Ch 2");
	assert.equal(stops(), "Ch 2");
	filter(p, "Ch");
	await open("Ch 4");
	assert.equal(stops(), "Ch 4");
	filter(p, "Ch 2");
	cell(p, "Ch 2").click();
	filter(p, "");
	assert.equal(stops(), "Ch 2");
});

test("a refused value takes the cursor back to its cell: the row clicked is still the one, until the cell is used again", async () => {
	const p = await start();
	const refuse = async () => {
		await cell(p, "Ch 1", 3).fire("dblclick");
		const input = p.root.querySelector("td.editing input");
		input.reportValidity = () => input.fire("focusin");	// a browser's focuses the field
		input.value = "abc";
		await cell(p, "Ch 4").click();
		assert.equal(input.isConnected, true);
		return input;
	};
	await refuse();
	p.press("Delete");
	assert.equal(names(p), ALL.replace("Ch 4,", ""));
	p.undo();
	for (const use of ["focusin", "mousedown", "keydown", "input"]) {
		await (await refuse()).fire(use, { key: "4" });
		p.press("Delete");
		assert.equal(names(p), ALL.replace("Ch 1,", ""), use);
		p.undo();
	}
});

test("an edit ended with Enter: the buttons act on the next row, where the cursor is; with Escape on the same one", async () => {
	const p = await start();
	for (const [col, key, gone] of [[1, "Enter", "Ch 2,"], [2, "Enter", "Ch 2,"], [1, "Escape", "Ch 1,"]]) {
		await cell(p, "Ch 1", col).fire("dblclick");
		await p.root.querySelector("td.editing input, td.editing select").fire("keydown", { key });
		assert.equal(p.root.querySelector("td.editing"), null);
		p.press("Delete");
		assert.equal(names(p), ALL.replace(gone, ""), `${col} ${key}`);
		p.undo();
	}
});
