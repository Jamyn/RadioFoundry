// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// An edit is committed as its field is left, before the browser gives the next field the focus or the mouse press its
// click: the elements the user can be moving to must still be the ones in the page then. The whole page in Node
// (editorpage.mjs), where an element that was replaced is no longer connected.

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, pageTest as test } from "./editorpage.mjs";
import { newContact } from "../static/js/codeplug/model.js";

async function start(tab = "Channels") {
	const p = await openEditor();
	await p.open("a.bin", codeplug("Ch"));
	p.tab(tab);
	return p;
}
const cell = (p, i, col) => p.root.querySelector(`tr[data-i="${i}"] td[data-col="${col}"]`);
const controls = (p) => p.root.all().filter((e) => ["BUTTON", "INPUT", "SELECT", "SUMMARY", "TD"].includes(e.tagName) && !e.closest("td.editing"));
const gone = (els) => els.filter((e) => !e.isConnected).map((e) => `${e.tagName} ${e.textContent || e.attrs["aria-label"] || e.id}`);
// Types text into a cell and leaves it: to (null: another part of the page), as a press of the mouse does
async function edit(p, i, col, text, to) {
	await cell(p, i, col).fire("dblclick");
	const input = p.root.querySelector("td.editing input");
	input.focus();
	input.value = text;
	if (to) to.focus();
	else await input.fire("blur");
}
const field = (p, id) => p.root.all().find((e) => e.id === `g-${id}`);

test("a cell left for another control: every control is still there, and the focus stays where it went", async () => {
	const p = await start(), before = controls(p);
	const add = before.find((e) => e.textContent === "Add");
	await edit(p, 0, 1, "Edited", add);
	assert.equal(p.model.channels[0].name, "Edited");
	assert.equal(cell(p, 0, 1).textContent, "Edited");
	assert.deepEqual(gone(before), []);
	assert.equal(document.activeElement, add);
	add.click();
	assert.equal(p.model.channels.length, 5);
});

test("a cell left for a cell of another row", async () => {
	const p = await start(), to = cell(p, 2, 1);
	await edit(p, 0, 1, "Edited", to);
	assert.ok(to.isConnected);
	assert.equal(document.activeElement, to);
	to.click();
	p.press("Delete");
	assert.deepEqual(p.model.channels.map((c) => c.name), ["Edited", "Ch 2", "Ch 4"]);
});

test("Undo comes on in place, and the tabs count in place", async () => {
	const p = await start(), before = controls(p);
	const undo = before.find((e) => e.textContent === "Undo");
	assert.equal(undo.disabled, true);
	await edit(p, 0, 1, "Edited");
	assert.equal(undo.disabled, false);
	undo.click();
	assert.equal(cell(p, 0, 1).textContent, "Ch 1");
	assert.equal(undo.disabled, true);
	const tab = p.root.querySelectorAll("button").find((b) => b.attrs.role === "tab" && b.textContent.startsWith("Contacts"));
	p.edit((m) => m.contacts.push(newContact({ name: "More", id: 100 })));
	assert.ok(tab.isConnected);
	assert.equal(tab.textContent, "Contacts2");
});

test("what an edit changes elsewhere in its row shows: a TX that follows RX, cells that no longer apply", async () => {
	const p = await start(), g = p.S.grid.g, at = (key) => g.columns.findIndex((c) => c.key === key);
	await edit(p, 0, at("rxHz"), "447.5");
	assert.equal(cell(p, 0, at("txHz")).textContent, cell(p, 0, at("rxHz")).textContent);
	p.set(p.model.channels[0], "mode", "dmr");
	assert.match(cell(p, 0, at("bw")).className, /c-na/);
	assert.doesNotMatch(cell(p, 0, at("colorCode")).className, /c-na/);
	p.undo();
	assert.doesNotMatch(cell(p, 0, at("bw")).className, /c-na/);
});

test("rows added, removed, moved and sorted are drawn again", async () => {
	const p = await start(), shown = () => p.root.querySelectorAll('tbody td[data-col="1"]').map((e) => e.textContent).join();
	p.press("Add");
	assert.equal(shown(), "Ch 1,Ch 2,Ch 3,Ch 4,Channel 5");
	p.undo();
	assert.equal(shown(), "Ch 1,Ch 2,Ch 3,Ch 4");
	cell(p, 0, 1).click();
	p.press("Move Down");
	assert.equal(shown(), "Ch 2,Ch 1,Ch 3,Ch 4");
	const head = () => p.root.querySelectorAll("th").find((e) => e.textContent === "Name");
	head().querySelector("button").click();
	assert.equal(head().attrs["aria-sort"], "ascending");
	assert.equal(shown(), "Ch 1,Ch 2,Ch 3,Ch 4");
	await edit(p, 0, 1, "Zed");
	assert.equal(shown(), "Ch 2,Ch 3,Ch 4,Zed");
});

test("a field of the Radio tab left for the next one", async () => {
	const p = await start("Radio"), before = controls(p), next = field(p, "radioName");
	const id = field(p, "dmrId");
	id.focus();
	id.value = " 0042 ";
	await id.fire("change");
	next.focus();
	assert.equal(p.model.general.dmrId, 42);
	assert.equal(id.value, "42", "as it was taken");
	assert.deepEqual(gone(before), []);
	assert.equal(document.activeElement, next);
	next.value = "N0CALL";
	await next.fire("change");
	assert.deepEqual([p.model.general.dmrId, p.model.general.radioName], [42, "N0CALL"]);
	const tone = field(p, "callEndTone");
	tone.value = "1";
	await tone.fire("change");
	assert.equal(p.model.general.callEndTone, true);
	assert.deepEqual(gone(before), []);
	p.undo();
	p.undo();
	p.undo();
	assert.equal(field(p, "dmrId").value, "9990001", "undo shows the old value");
});

test("a signaling tone's steps: the next cell stays, and the total, the dimmed steps and a value out of range follow", async () => {
	const p = await start("Radio");
	p.press("Customize");
	const card = p.root.querySelectorAll(".sig-card").find((e) => !e.classList.contains("sig-off"));
	const steps = () => card.querySelectorAll(".sig-steps input"), dim = () => card.querySelectorAll(".sig-dim").length;
	const before = controls(p);
	const type = async (n, v) => { steps()[n].value = v; await steps()[n].fire("change"); };
	assert.equal(dim(), 9);
	await type(0, "1000");
	await type(1, "50");
	await type(3, "70");
	assert.deepEqual(gone(before), []);
	assert.equal(dim(), 7);
	assert.match(card.querySelector(".sig-total").textContent, /120/);
	await type(1, "99990");
	assert.equal(steps()[1].attrs["aria-invalid"], "true");
	assert.match(card.querySelector(".sig-total").className, /ed-err/);
	await type(1, "60");
	assert.equal(steps()[1].attrs["aria-invalid"], "false");
	const name = Object.keys(p.model.general).find((k) => p.model.general[k]?.ms);
	assert.deepEqual([p.model.general[name].hz[0], ...p.model.general[name].ms.slice(0, 2)], [1000, 60, 70]);
	p.undo();
	assert.equal(p.model.general[name].ms[0], 99990);
});

test("Read and Write work again on the same buttons after a failure", async () => {
	const p = await openEditor(null);
	const read = p.root.querySelectorAll("button").find((b) => b.textContent === "Read from Radio");
	await p.read();
	assert.match(p.message(), /answer|respond/);
	p.cable.plug(new SimRadio({ image: codeplug("Radio") }));
	assert.match(await p.read(), /Read from the/);
	assert.ok(read.isConnected);
	p.rename(0, "Edited");
	await p.plan();
	p.cancel();
	assert.match(await p.write(), /now holds/);
});

const button = (p, label) => p.root.querySelectorAll(".ed-actions button").find((b) => b.textContent.startsWith(label));
const row = (p, name) => p.root.querySelectorAll('td[data-col="1"]').find((e) => e.textContent === name);
const heading = (p, name) => p.root.querySelectorAll("th").find((e) => e.textContent === name);
const boxes = (p) => p.root.querySelectorAll("tbody input").map((e) => e.checked);
async function check(p, i, on = true) {
	const box = p.root.querySelectorAll("tbody input")[i];
	box.checked = on;
	await box.fire("change");
}

test("an edit that moves its row as another one is clicked: the click is lost, so no row is the chosen one", async () => {
	for (const [col, text, place] of [[1, "Zed", -1], [7, "88.5", 0]]) {
		const p = await start();
		assert.equal(p.S.grid.g.columns[7].key, "rxTone");
		heading(p, p.S.grid.g.columns[col].label).querySelector("button").click();
		const to = cell(p, 1, 1);
		await edit(p, 2, col, text, to);
		assert.equal(p.S.grid.g.view.at(place).number, 3, "moved");
		assert.equal(to.isConnected, false);
		for (const b of ["Duplicate", "Delete", "Move Up", "Move Down", "Move To"]) assert.equal(button(p, b).disabled, true, b);
		row(p, "Ch 2").click();
		p.press("Delete");
		assert.deepEqual(p.model.channels.map((c) => c.number), [1, 3, 4]);
	}
});

test("a checked row that an edit hides: the buttons above the table are still there", async () => {
	const p = await start(), filter = p.root.querySelector(".ed-filter");
	filter.value = "Ch";
	await filter.fire("input");
	for (const i of [0, 1, 2]) await check(p, i);
	const add = button(p, "Add");
	await edit(p, 1, 1, "Other", add);
	assert.equal(button(p, "Bulk Edit").textContent, "Bulk Edit (2)");
	assert.ok(add.isConnected);
	add.click();
	assert.equal(p.model.channels.length, 5);
});

test("after a sort, a row's checkbox and pencil are for the record it shows", async () => {
	const p = await start();
	heading(p, "Name").querySelector("button").click();
	heading(p, "Name").querySelector("button").click();
	assert.equal(cell(p, 0, 1).textContent, "Ch 4");
	await check(p, 0);
	assert.deepEqual([...p.S.grid.g.selected].map((c) => c.name), ["Ch 4"]);
	p.root.querySelectorAll("td.grid-open button")[1].click();
	assert.equal(p.dialogs().at(-1).all().find((e) => e.id === "f-name").value, "Ch 3");
});

test("Select All shows in every row, and in none once cleared", async () => {
	const p = await start(), all = p.root.querySelector("thead input");
	for (const on of [true, false]) {
		all.checked = on;
		await all.fire("change");
		assert.deepEqual(boxes(p), [on, on, on, on]);
		assert.equal(p.root.querySelectorAll("tr.selected").length, on ? 4 : 0);
	}
});

test("the heading tells the order also when sorting moves no row", async () => {
	const p = await start(), mark = () => heading(p, "Name").attrs["aria-sort"], row = cell(p, 0, 1);
	assert.equal(mark(), "none");
	heading(p, "Name").querySelector("button").click();
	assert.ok(row.isConnected, "no row moved");
	assert.equal(mark(), "ascending");
});

test("the Save menu names the table shown, and none on a tab without one", async () => {
	const p = await start(), items = () => p.root.querySelectorAll(".ed-menu-list button").map((b) => b.textContent).filter((x) => /CSV/.test(x));
	const [first, ...rest] = items();
	assert.match(first, /Channels/);
	p.tab("Contacts");
	assert.deepEqual(items(), [first.replace("Channels", "Contacts"), ...rest]);
	p.tab("Radio");
	assert.deepEqual(items(), rest);
});
