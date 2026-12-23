// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// A list cell of a table by keyboard: the arrow keys and letters only choose, Enter, Tab or leaving the cell takes the
// choice as one change, and Escape drops it. A row picked with the mouse is taken at once. The page in Node
// (editorpage.mjs), with the events a browser gives a closed list: a key, then "change".

import assert from "node:assert/strict";
import { openEditor, codeplug, pageTest as test } from "./editorpage.mjs";

async function start() {
	const p = await openEditor();
	await p.open("a.bin", codeplug("Ch"));
	p.tab("Channels");
	const col = p.S.grid.g.columns.findIndex((c) => c.key === "power");
	const td = () => p.root.querySelector(`tr[data-i="0"] td[data-col="${col}"]`);
	const list = () => p.root.querySelector("td.editing select");
	return { p, td, list, power: () => p.model.channels[0].power, steps: () => p.S.history.past.length,
		// a key the browser answers by choosing row i
		choose: async (key, i) => {
			await list().fire("keydown", { key });
			if (!list()) return;
			list().selectedIndex = i;
			await list().fire("change");
		} };
}

test("two arrow keys, then Enter: one change, of the row chosen last", async () => {
	const { p, td, list, power, steps, choose } = await start();
	await td().fire("keydown", { key: "Enter" });
	await choose("ArrowDown", 1);
	await choose("ArrowDown", 2);
	assert.ok(list(), "still open");
	assert.deepEqual([power(), steps()], [0, 0]);
	await list().fire("keydown", { key: "Enter" });
	assert.deepEqual([power(), steps(), list()], [2, 1, null]);
	p.undo();
	assert.equal(power(), 0);
});

test("a name typed: the row its last letter found, taken by Tab", async () => {
	const { td, list, power, steps, choose } = await start();
	await td().fire("keydown", { key: "Enter" });
	for (const [key, i] of [["L", 1], ["e", 4], ["v", 6]]) await choose(key, i);
	await list().fire("keydown", { key: "Tab" });
	assert.deepEqual([power(), steps()], [6, 1]);
});

test("Escape drops the choice", async () => {
	const { td, list, power, steps, choose } = await start();
	await td().fire("keydown", { key: "Enter" });
	await choose("ArrowDown", 3);
	await list().fire("keydown", { key: "Escape" });
	assert.deepEqual([power(), steps(), list()], [0, 0, null]);
});

test("leaving the cell takes the choice", async () => {
	const { td, list, power, steps, choose } = await start();
	await td().fire("keydown", { key: "Enter" });
	await choose("ArrowDown", 3);
	await list().fire("blur");
	assert.deepEqual([power(), steps(), list()], [3, 1, null]);
});

test("a row picked with the mouse is taken at once, also after a key", async () => {
	const { td, list, power, steps, choose } = await start();
	await td().fire("dblclick");
	list().selectedIndex = 5;
	await list().fire("change");
	assert.deepEqual([power(), steps(), list()], [5, 1, null]);
	await td().fire("dblclick");
	await choose("ArrowDown", 6);
	await list().fire("mousedown");
	list().selectedIndex = 2;
	await list().fire("change");
	assert.deepEqual([power(), steps(), list()], [2, 2, null]);
});

test("a letter on the cell opens the list and is left for the browser, which looks it up there", async () => {
	const { p, td, list } = await start();
	const kept = async (at, key) => {
		let prevented = false;
		await at.fire("keydown", { key, preventDefault() { prevented = true; } });
		return !prevented;
	};
	assert.equal(await kept(td(), "L"), true);
	list().selectedIndex = 1;
	await list().fire("change");
	assert.ok(list(), "the letter only chose a row");
	await list().fire("keydown", { key: "Escape" });
	assert.equal(await kept(p.root.querySelector('tr[data-i="0"] td[data-col="1"]'), "L"), false, "a text cell has it already");
	assert.equal(p.root.querySelector("td.editing input").value, "L");
});

test("Space on a locked list cell is kept from the page, which would scroll", async () => {
	const { p, press } = await start();
	const g = p.S.grid.g, j = g.columns.findIndex((c) => c.type === "select" && g.locked(c, g.view[0]));
	let kept = 0;
	await p.root.querySelector(`tr[data-i="0"] td[data-col="${j}"]`).fire("keydown", { key: " ", preventDefault: () => { kept++; } });
	assert.equal(p.root.querySelector("td.editing"), null);
	assert.equal(kept, 1);
});
