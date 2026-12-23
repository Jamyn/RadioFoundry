// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The working codeplug kept in the browser: a copy that couldn't be made, or that another tab replaced, is said and
// asked about before the page is left, and a removed DMR ID database stays removed over a reload. The whole page
// (editorpage.mjs).

import assert from "node:assert/strict";
import { openEditor, SimRadio, codeplug, addSystem, both, pageTest, sleep } from "./editorpage.mjs";
import * as iddb from "../static/js/codeplug/iddb.js";
import { newSystem } from "../static/js/codeplug/channelmodes.js";
import { KV_ADDR } from "../static/js/codeplug/kv.js";

// The browser around the page: what stays over a reload, and the events a window gets. The harness gives each page its
// own, so these take their place
let store = null, on = {}, kept = null;
Object.defineProperty(globalThis, "indexedDB", { configurable: true, get: () => store, set: (v) => { store ??= v; } });
Object.defineProperty(globalThis, "addEventListener", { configurable: true, set() {}, get: () => (type, f) => { (on[type] ||= []).push(f); } });
Object.defineProperty(globalThis, "localStorage", { configurable: true, get: () => kept, set: (v) => { kept ??= v; } });

async function visit(radio = null) {
	on = {};
	return openEditor(radio);
}
async function first(radio) {
	await settle();	// the last test's page may still be about to save: here it would be another tab
	store = kept = null;
	return visit(radio);
}
const settle = () => sleep(1000);	// app.js draftSoon, and the save itself
const asked = () => {
	let no = false;
	for (const f of on.beforeunload || []) f({ preventDefault() { no = true; } });
	return no;
};
const page = (p) => p.root.textContent;
const LOST = /are lost/, KEY = "rfoundry-editor-draft-tab";

// Every later save fails: put throws, the transaction is aborted (a full disk), or it never answers; "full": only put
// throws, and the copy there can still be deleted
function failSaves(how) {
	const open = store.open;
	const wrap = (db) => ({ objectStoreNames: db.objectStoreNames, createObjectStore: db.createObjectStore, transaction(name, mode) {
		if (mode !== "readwrite") return db.transaction(name, mode);
		if (how === "full") {
			const real = db.transaction(name, mode), at = real.objectStore;
			return Object.assign(real, { objectStore: () => ({ ...at(), put() { throw new DOMException("full", "QuotaExceededError"); } }) });
		}
		const tx = { objectStore: () => ({ delete: () => ({}), put() {
			if (how === "throws") throw new DOMException("denied", "SecurityError");
			if (how === "aborts") setTimeout(() => tx.onabort?.(), 0);
			return {};
		} }) };
		return tx;
	} });
	store.open = () => { const r = open(); return new Proxy(r, { get: (o, k) => (k === "result" ? wrap(o.result) : o[k]), set: (o, k, v) => { o[k] = v; return true; } }); };
	return () => { store.open = open; };
}

pageTest("an edit is there after a reload, and leaving asks only until it is kept", async () => {
	let p = await first();
	await p.open("one.bin", codeplug("One"));
	await settle();
	assert.equal(asked(), false);
	p.rename(0, "Edited");
	assert.equal(asked(), true, "0.8 s after an edit it isn't kept yet");
	await sleep(50);
	assert.equal(asked(), false, "leaving saves it at once");
	assert.doesNotMatch(page(p), LOST);
	p = await visit();
	assert.equal(p.model.channels[0].name, "Edited");
	assert.equal(p.S.dirty, true);
	assert.equal(asked(), false);
});

for (const how of ["throws", "aborts"]) {
	pageTest(`a save that ${how}: said, asked before leaving, and gone once a save works again`, async () => {
		const p = await first();
		await p.open("one.bin", codeplug("One"));
		await settle();
		const repair = failSaves(how);
		p.rename(0, "Edited");
		await settle();
		assert.match(page(p), LOST);
		assert.equal(asked(), true);
		await sleep(50);
		p.rename(1, "More");
		repair();
		await settle();
		assert.doesNotMatch(page(p), LOST);
		assert.equal(asked(), false);
	});
}

pageTest("a save that never answers: leaving asks", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	await settle();
	failSaves("hangs");
	p.rename(0, "Edited");
	await settle();
	assert.equal(asked(), true);
});

pageTest("another tab's codeplug kept in place of this one: said and asked, until this tab keeps its own again", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	p.rename(0, "Edited");
	await settle();
	assert.ok(kept.getItem(KEY), "a save tells the other tabs");
	for (const f of on.storage) f({ key: KEY, newValue: "another tab" });
	assert.match(page(p), /another tab/);
	assert.equal(asked(), true);
	p.rename(0, "Again");
	await settle();
	assert.doesNotMatch(page(p), /another tab/);
	assert.equal(asked(), false);
});

pageTest("a tab with unsaved changes put back doesn't replace the copy by itself, and is told when another tab does", async () => {
	let p = await first();
	await p.open("one.bin", codeplug("One"));
	p.rename(0, "Edited");
	await settle();
	const was = store.stores.get("draft").get("current");
	p = await visit();
	await settle();
	assert.equal(store.stores.get("draft").get("current"), was);
	for (const f of on.storage || []) f({ key: KEY, newValue: "another tab" });
	assert.match(page(p), /another tab/);
	assert.equal(asked(), true, "they are kept nowhere else");
});

const withDb = () => {
	const img = codeplug("Db");
	iddb.write(img, Array.from({ length: 40 }, (_, i) => ({ id: 9900000 + i, text: `OLD${i}` })), { format: "N", textLen: 16 });
	return img;
};
// The radio's database removed by another program, which erases its header and leaves the records
const eraseHeader = (r) => r.store(0x50000, new Uint8Array(12).fill(0xFF));
const db = async (r) => iddb.read((await r.image(0x130000)).bytes)?.length ?? 0;
async function removed(fast) {
	const r = new SimRadio({ image: withDb(), fast, compact: false }), p = await first(r);
	await p.read();
	p.tab("DMR ID Database");
	p.press("Remove ID Database");
	p.answer("Remove ID Database");
	await settle();
	return { r, p };
}

both("an ID database removed, the page reloaded, an edit undone: the write still erases the radio's", async (fast) => {
	const { r } = await removed(fast), p = await visit(r);
	p.rename(0, "Edited");
	p.database(5, "NEW");
	p.undo();
	p.undo();
	assert.match(await p.plan(), /ID database is erased/);
	await p.confirm();
	assert.equal(await db(r), 0);
});

both("removed and written, then reloaded: a database the radio got since stays", async (fast) => {
	const { r, p } = await removed(fast);
	await p.write();
	assert.equal(await db(r), 0);
	await sleep(50);
	await r.store(0x50000, withDb().bytes.slice(0x50000, 0x51000));
	assert.equal(await db(r), 40);
	const q = await visit(r);
	assert.equal(q.S.dirty, false);
	q.rename(0, "Edited");
	assert.doesNotMatch(await q.plan(), /erased/);
	await q.confirm();
	assert.equal(await db(r), 40);
});

both("a write from a tab whose codeplug is no longer the one kept leaves the other tab's in place", async (fast) => {
	const r = new SimRadio({ image: codeplug("Radio"), fast }), p = await first(r);
	await p.read();
	p.rename(0, "Edited");
	await settle();
	const was = store.stores.get("draft").get("current");
	for (const f of on.storage) f({ key: KEY, newValue: "another tab" });
	assert.match(page(p), /another tab/);
	assert.match(await p.write(), /now holds/);
	await settle();
	assert.equal(store.stores.get("draft").get("current"), was);
	assert.doesNotMatch(page(p), /another tab/, "written, so nothing here is lost");
	assert.equal(asked(), false);
});

pageTest("told of another tab's, then saved as a file: the other tab's stays the one kept, and the notice goes", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	p.rename(0, "Edited");
	await settle();
	const was = store.stores.get("draft").get("current");
	for (const pending of [false, true]) {
		if (pending) p.rename(1, "More");	// its own save is still to come when the file is saved
		for (const f of on.storage) f({ key: KEY, newValue: `another tab ${pending}` });
		assert.match(page(p), /another tab/);
		p.press("Codeplug File (.bin)");
		await settle();
		assert.equal(store.stores.get("draft").get("current"), was);
		assert.doesNotMatch(page(p), /another tab/);
		assert.equal(asked(), false);
	}
});

pageTest("saves fail: no notice for a file only opened, one after an edit, none once it is saved as a file", async () => {
	const p = await first();
	failSaves("throws");
	await p.open("one.bin", codeplug("One"));
	await settle();
	assert.doesNotMatch(page(p), LOST);
	p.rename(0, "Edited");
	await settle();
	assert.match(page(p), LOST);
	p.press("Codeplug File (.bin)");
	await settle();
	assert.doesNotMatch(page(p), LOST);
	assert.equal(asked(), false);
});

// --- Two tabs: the other one's copy put in the store, and the event this page gets for it ---

const current = () => store.stores.get("draft").get("current");
const tell = (id) => { for (const f of on.storage) f({ key: KEY, newValue: id }); };
function otherTab({ dirty = true, id = "other 1", bytes = codeplug("Other").bytes } = {}) {
	store.stores.get("draft").set("current", { bytes, name: "other", dirty, iddbChanged: false, id, at: new Date().toISOString() });
	tell(id);
	return current();
}
const REPLACE = "Replace the Other Tab's Copy";

pageTest("another tab's unsaved work kept, this tab clean: opening a file or New leaves it there", async () => {
	const p = await first(), was = otherTab();
	assert.doesNotMatch(page(p), LOST, "nothing here to lose");
	await p.open("one.bin", codeplug("One"));
	await settle();
	assert.ok(current() === was, "a file opened");
	assert.equal(asked(), false);
	await p.create();
	await settle();
	assert.ok(current() === was, "New");
	assert.equal(asked(), false);
});

pageTest("an edit beside another tab's unsaved work: said, asked, and it takes the place only when told to", async () => {
	const p = await first(), was = otherTab();
	await p.open("one.bin", codeplug("One"));
	for (const name of ["Edited", "Again"]) {
		p.rename(0, name);
		await settle();
		assert.ok(current() === was);
		assert.match(page(p), /another tab/);
		assert.equal(asked(), true);
	}
	p.press(REPLACE);
	await sleep(100);
	assert.ok(current() !== was);
	assert.doesNotMatch(page(p), /another tab/);
	assert.equal(asked(), false);
	assert.equal((await visit()).model.channels[0].name, "Again");
});

pageTest("another tab's codeplug without unsaved changes: this tab's edit takes its place", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	const was = otherTab({ dirty: false });
	p.rename(0, "Edited");
	await settle();
	assert.ok(current() !== was);
	assert.doesNotMatch(page(p), /another tab/);
	assert.equal(asked(), false);
});

pageTest("every save is told to the other tabs: the same value twice makes no event", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	await settle();
	const was = kept.getItem(KEY);
	p.rename(0, "Edited");
	await settle();
	assert.ok(was);
	assert.notEqual(kept.getItem(KEY), was);
});

pageTest("work put back in a second tab, then edited on in the first: nothing is lost here, and an edit here doesn't replace it", async () => {
	let p = await first();
	await p.open("one.bin", codeplug("One"));
	p.rename(0, "Edited");
	await settle();
	p = await visit();
	const was = otherTab({ id: `${String(current().id).split(" ")[0]} newer` });
	assert.doesNotMatch(page(p), LOST);
	assert.equal(asked(), false);
	p.rename(0, "Here");
	await settle();
	assert.ok(current() === was);
	assert.match(page(p), /another tab/);
	assert.equal(asked(), true);
});

pageTest("another tab saves while this one does: the copy that is there decides what this tab says", async () => {
	for (const last of ["other", "own"]) {
		const p = await first();
		await p.open("one.bin", codeplug("One"));
		await settle();
		p.rename(0, "Edited");
		// this tab's put is done, but it hears so only at go()
		const open = store.open;
		let go = null;
		store.open = () => {
			const r = open();
			return new Proxy(r, { set: (o, k, v) => { o[k] = v; return true; }, get: (o, k) => (k !== "result" ? o[k] : { ...o.result, transaction(name, mode) {
				const tx = o.result.transaction(name, mode);
				if (mode !== "readwrite") return tx;
				return { objectStore: tx.objectStore, set oncomplete(f) { tx.oncomplete = () => { go ||= f; }; } };
			} }) });
		};
		await settle();
		assert.ok(go);
		store.open = open;
		if (last === "other") otherTab();
		else tell("other 1");
		go();
		await sleep(50);
		assert.equal(/another tab/.test(page(p)), last === "other", last);
		assert.equal(asked(), last === "other", last);
	}
});

// --- What a file left out isn't kept by it ---

const keyed = () => codeplug("Keys", { make: (m) => {
	addSystem(m, "Net");
	const s = newSystem(m, 5, "Club AES");
	s.trafficKeys = [{ id: 1, key: "5E6F7A8B".repeat(8) }];
	m.systems.push(s);
} });
const unreadable = () => {
	const img = keyed();
	img.bytes[KV_ADDR + 8] ^= 1;
	return img;
};
for (const [what, make] of [["keys", keyed], ["an unreadable settings area", unreadable]]) {
	for (const why of ["another tab", "could not keep"]) {
		pageTest(`"${why}", then saved without ${what}: still said and asked; with them it isn't`, async () => {
			const p = await first();
			await p.open("one.bin", make());
			await settle();
			if (why !== "another tab") failSaves("throws");
			p.rename(0, "Edited");
			await settle();
			if (why === "another tab") otherTab();
			for (const all of [false, true]) {
				p.press("Codeplug File (.bin)");
				p.dialogs().at(-1).querySelector("#keep-secrets").checked = all;
				p.answer("Save");
				await settle();
				assert.equal(page(p).includes(why), !all);
				assert.equal(asked(), !all);
				assert.equal(p.S.dirty, !all);
			}
		});
	}
}

// --- A failed save ---

pageTest("a failed save is tried again on leaving", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	await settle();
	const repair = failSaves("throws");
	p.rename(0, "Edited");
	await settle();
	assert.match(page(p), LOST);
	repair();
	assert.equal(asked(), true, "not known yet whether it works now");
	await sleep(50);
	assert.doesNotMatch(page(p), LOST);
	assert.equal(asked(), false);
	assert.equal((await visit()).model.channels[0].name, "Edited");
});

both("an ID database removed and written, but the copy can't be saved: the old one, which would erase it again, goes", async (fast) => {
	const { r, p } = await removed(fast);
	assert.equal(current().iddbChanged, true);
	failSaves("full");
	assert.match(await p.write(), /now holds/);
	await sleep(100);
	assert.equal(await db(r), 0);
	assert.ok(!current()?.iddbChanged);
	assert.doesNotMatch(page(p), LOST);
});

pageTest("fast: a removed ID database the radio no longer had either: the copy says so after a write with nothing to send", async () => {
	const { r, p } = await removed(true);
	await eraseHeader(r);
	assert.match(await p.write(), /already holds/);
	await sleep(100);
	assert.equal(current().iddbChanged, false);
});

pageTest("another tab's unsaved work this tab wasn't told of (storage events blocked): found before a save or New, and left there", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	await settle();
	const quiet = () => {
		const tells = on.storage;
		on.storage = [];
		const was = otherTab({ id: `other ${Math.random()}` });
		on.storage = tells;
		return was;
	};
	let was = quiet();
	p.rename(0, "Edited");
	await settle();
	assert.ok(current() === was, "an edit");
	assert.match(page(p), /another tab/);
	assert.equal(asked(), true);
	p.press(REPLACE);
	await sleep(100);
	assert.equal(asked(), false);
	was = quiet();
	await p.create();
	await settle();
	assert.ok(current() === was, "New");
});

pageTest("another tab's save right after this one's (storage events blocked): not said to be kept", async () => {
	const p = await first();
	await p.open("one.bin", codeplug("One"));
	await settle();
	const kept = store.stores.get("draft"), set = kept.set, bytes = codeplug("Other").bytes;
	kept.set = function (k, v) {
		kept.set = set;
		set.call(kept, k, v);
		return set.call(kept, k, { bytes, name: "other", dirty: true, iddbChanged: false, id: "other 2", at: new Date().toISOString() });
	};
	p.rename(0, "Edited");
	await settle();
	assert.equal(current().id, "other 2");
	assert.match(page(p), /another tab/);
	assert.equal(asked(), true);
});
