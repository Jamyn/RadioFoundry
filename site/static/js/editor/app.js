// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The Codeplug Editor page: a codeplug from a file or a radio, edited in tables and forms, saved to a file or
// written back to the radio. Everything runs in the page; the codeplug never leaves it unless the user puts it in a
// bug report (report.js). The working codeplug is kept in this browser (IndexedDB) so a reload doesn't lose edits.

import { h, t, ROOT, HOME, API, button, notice, download, progressBar, num as fmtNum, date as fmtDate } from "../flasher/dom.js";
import { equal } from "../flasher/bytes.js";
import { SerialStream, serialSupported, choosePort, RFOUNDRY_USB, CABLES, browserErrorKey, noDeviceChosen, knownRadioPort } from "../flasher/link.js";
import { CodeplugImage, IDDB_HEADER } from "../codeplug/image.js";
import { decode, encode, empty, remove, moveTo, validate, newChannel, newContact, numberAll, assignNumbers, followListen } from "../codeplug/model.js";
import { LIMITS, decodeGeneral } from "../codeplug/records.js";
import { fitName } from "../codeplug/fields.js";
import { CpsSerial, TransportError, estimate, keepIdentity, identityDiffers, iddbRanges, idDbEnd, sameCodeplug, writeRanges, codeplugBytes, sectorErased, changes, VFOS } from "../codeplug/transport.js";
import { FastError } from "../codeplug/fastlink.js";
import { areaForWrite, areaOf, ownArea, settingsLost, settledBase, decodeArea, inGroup, getValue, getKey, getRecord, sameRecord, KEYS, RECORD_KEYS, SIG_HZ_MAX, SIG_HZ_UNIT, SIG_MS_MAX, SIG_STEPS } from "../codeplug/kv.js";
import { toSerial, CLICK_WAIT_MS } from "../flasher/netmode.js";
import { convert as convertDb, readHeader as dbHeader } from "../codeplug/iddb.js";
import { convertIddb, fitIddb, eraseIddb, iddbEnd } from "../codeplug/sources/output.js";
import { FakeCpsRadio } from "../codeplug/fakecps.js";
import { Grid } from "./grid.js";
import { History } from "./undo.js";
import { bulkColumns, columns, channelForm, formDialog, membersDialog, refLabel, parseAreaKey } from "./views.js";
import { systemsTab, systemsShown, modeSettingsPart } from "./modesview.js";
import { syncModes, unitIds, keepUnitIds, countSecrets, withoutSecrets, MODE_KEY } from "../codeplug/channelmodes.js";
import { KINDS } from "../codeplug/modes.js";
import { sameValue } from "../codeplug/modebytes.js";
import { openFile, saveBytes, tftpBytes, datedName, FileError, imageFrom, areaUnreadable, dropUnreadable, saveDraft, loadDraft, clearDraft, saveRadioImage, loadRadioImage } from "./files.js";
import { extensions } from "./extensions.js";
import "./parts.js";
import * as diag from "../diag.js";
import { initReporting, reportedLine } from "../report.js";
import { updateFor } from "../flasher/version.js";

const TABS = ["radio", "channels", "zones", "contacts", "rxLists", "dtmfContacts", "aprs", "systems", "iddb", "problems"];
const TABLE_MAX = { channels: LIMITS.channels, zones: LIMITS.zones, contacts: LIMITS.contacts, rxLists: LIMITS.rxLists, dtmfContacts: LIMITS.dtmfContacts, aprs: LIMITS.aprs };

const S = {
	model: null,
	history: new History(),
	fileName: "codeplug",
	dirty: false,
	tab: "channels",
	grid: null,
	radios: [],
	conn: null,		// {transport, radio, image: the radio's bytes as last read or written, cable}
	lastRadioImage: null,	// the last connection's image, for a bug report after it closed
	// what the codeplug held when a radio was last read or written, encoded: the edits since are what differs. By chip
	// UID; never part of the model or its undo. tried: what a write that didn't finish was sending: own the codeplug,
	// want what the radio was to hold, held the radio's settings area before it
	baselines: new Map(),
	tried: new Map(),
	areaSource: null,	// the baseline of the radio on the line, null when it has none
	areaHeld: null,	// and that radio's settings area then
	lastUid: null,	// chip UID of the radio the codeplug was last read from or written to
	iddbChanged: false,
	iddbUnread: null,	// the model's base while the radio's ID database in it is one a read skipped
	iddbUnreadOn: null,	// and that radio's chip UID
	iddbOffer: null,	// what iddbSkipped says of that database, for an undo back to it
	iddbClean: null,	// the model's base when iddbChanged was last false: loaded so, or sent
	sim: location.hash.startsWith("#sim"),		// #sim-foreign: a radio still holding stock data in its settings area
	filter: {},
};

const root = document.getElementById("editor");
const toolbar = h("div", { class: "ed-toolbar" });
const status = h("div", { class: "ed-status small muted", "aria-live": "polite" });
const tabs = h("nav", { class: "ed-tabs", role: "tablist", "aria-label": t("editor.tabs") });
const view = h("div", { class: "ed-view" });
const messages = h("div", { class: "ed-messages", "aria-live": "polite" });

// --- Model changes ---

function load(model, name, { fromRadio = false } = {}) {
	S.model = model;
	S.areaSource = fromRadio ? model.base : null;	// readRadio puts the model's own encoding in place
	S.areaHeld = null;
	S.lastUid = null;
	S.baselines = new Map();
	S.tried = new Map();
	S.fileName = name;
	S.history.reset();
	S.dirty = false;
	S.iddbChanged = false;
	S.iddbSkipped = null;
	S.iddbUnread = null;
	S.iddbOffer = null;
	S.iddbClean = model.base;
	S.grid = null;	// its columns hold the records of the codeplug it was built for
	if (S.conn) S.conn.anon = null;
	if (!fromRadio && S.conn) S.conn.dbKnown = false;
	refresh();
	draftSoon();
}

// Run fn as one undoable change. A channel it left in a listen band (an import, a pasted RX) gets TX on RX in the same
// step, as decode gives a loaded one. drawn: the part of the page the change was made in shows it already
function change(label, fn, { drawn = false } = {}) {
	S.history.record(S.model, label);
	const r = fn();
	if (r === false) {
		S.history.cancel();
		return false;
	}
	for (const c of S.model.channels) followListen(c);
	S.dirty = true;
	refresh({ drawn });
	draftSoon();
	return true;
}

// The draft: the working codeplug kept in this browser (files.js). One for all tabs, the last one changed. pending: this
// tab's codeplug isn't in it yet; lost: why it isn't ("failed", or "other_tab" took its place); other: the ID of another
// tab's draft that is there. A draft's ID is its work's, new for every codeplug loaded, and its own; id: the last one this
// tab saved or put back. n: changes since the start, 0 while this tab only shows what it put back
const DRAFT_TAB = "rfoundry-editor-draft-tab";
const newId = () => `${Date.now()}-${Math.random()}`;
const D = { timer: null, n: 0, pending: false, lost: null, other: null, model: null, work: null, id: null };
const draftNote = h("div", { "aria-live": "polite" });

function draftLost(why) {
	if (why === D.lost) return;
	D.lost = why;
	draftNote.replaceChildren(...(why ? [notice(t(`editor.draft.${why}`), "warn")] : []),
		...(why === "other_tab" ? [button(t("editor.draft.replace"), () => keepDraft(true))] : []));
}

function draftSoon() {
	clearTimeout(D.timer);
	if (S.model !== D.model) Object.assign(D, { model: S.model, work: newId() });	// another codeplug loaded
	Object.assign(D, { n: D.n + 1, pending: true, timer: setTimeout(keepDraft, 800) });
}

// The codeplug is safe elsewhere, in a file or on the radio: the draft says so too, unless another tab's is there
function draftSafe() {
	if (!D.other) return keepDraft();
	clearTimeout(D.timer);
	Object.assign(D, { timer: null, pending: false });
	draftLost(null);
}

// The draft there, when it is another tab's unsaved work
async function othersDraft() {
	const d = await loadDraft();
	return d?.dirty && d.id !== D.id ? d : null;
}

// replace: the user gave up the unsaved work of another tab that is there. Without that it is never replaced
async function keepDraft(replace = false) {
	clearTimeout(D.timer);
	D.timer = null;
	D.pending = true;
	const { n, other } = D, id = `${D.work} ${newId()}`;
	let kept = false, why = "failed";
	try {
		const draft = { bytes: saveBytes(encode(S.model)), name: S.fileName, dirty: S.dirty, iddbChanged: S.iddbChanged, id, at: new Date().toISOString() };
		// looked at every time: a tab that can't use localStorage tells nobody
		const theirs = replace ? null : await othersDraft();
		if (theirs) [why, D.other] = ["other_tab", D.other ?? theirs.id];
		else kept = await saveDraft(draft);
	} catch {
		// an invalid model can't be encoded yet; the next change saves it
	}
	if (kept) {
		D.id = id;
		// another tab saved meanwhile, told or not: whose came last?
		const now = await loadDraft();
		if (now ? now.id !== id : D.other !== other) [kept, why] = [false, "other_tab"];
	}
	if (n !== D.n) return;	// changed since: that save says how it went
	D.pending = !kept;
	if (kept) D.other = null;
	draftLost(kept || !S.dirty ? null : why);
	// nothing unsaved, so the older draft goes: put back, it could erase a radio's ID database again
	if (!kept && !S.dirty && !D.other && D.id !== null) clearDraft();
	try {
		if (kept) localStorage.setItem(DRAFT_TAB, id);	// tells the other tabs (the storage event)
	} catch {
		// storage blocked: they can't be told
	}
}

addEventListener("storage", (e) => {
	if (e.key !== DRAFT_TAB || !e.newValue) return;
	D.other = e.newValue;
	// a newer copy of the work this tab only put back: nothing of its own is lost
	if (S.dirty && (D.n || !e.newValue.startsWith(`${D.work} `))) draftLost("other_tab");
});
// Leaving the page: what isn't kept yet is saved now. Whether that ends in time isn't known, so unsaved changes are
// asked about until it has
const leaving = () => {
	if (D.timer || D.pending) keepDraft();	// pending without a timer: a save that failed, tried again
};
addEventListener("pagehide", leaving);
addEventListener("beforeunload", (e) => {
	leaving();
	if (!S.dirty || (!D.pending && !D.lost)) return;
	e.preventDefault();
	e.returnValue = "";
});

// report: a failure worth a bug report gets the way to make one
// report: the record of the error shown (diag.error's return): under the message, that it was sent automatically, or
// how to report it
function say(text, kind = "info", { report = null } = {}) {
	if (kind === "bad") diag.note(`shown: ${text}`);
	const n = h("div", { class: `notice ${kind}` }, h("p", {}, text));
	const line = report ? reportedLine(report) : null;
	if (line) n.append(line);
	const close = button("×", () => n.remove(), { quiet: true });
	close.setAttribute("aria-label", t("editor.dismiss"));
	n.prepend(close);
	close.classList.add("ed-dismiss");
	messages.replaceChildren(n);
}

// --- Rendering ---

function problems() {
	return validate(S.model, { bands: S.conn?.radio?.bands_hz || null, features: features() });
}

// The connected radio's firmware features (its probe), which say the channel modes it runs; null without a radio
function features() {
	return S.conn ? S.conn.probe?.features ?? "" : null;
}

// An edit is committed as its field is left, before the next field has the focus and before a mouse press is a click: what
// the user can be moving to is brought up to date in place, never replaced
function refresh({ drawn = false } = {}) {
	const p = problems();
	const errors = p.filter((x) => x.level === "error").length;
	renderToolbar();
	const counts = {
		channels: S.model.channels.length, zones: S.model.zones.length, contacts: S.model.contacts.length,
		rxLists: S.model.rxLists.length, dtmfContacts: S.model.dtmfContacts.length, aprs: S.model.aprs.length,
		systems: S.model.systems?.length || 0, iddb: S.model.iddb?.count || 0, problems: p.length,
	};
	// the Systems tab only where a mode that has systems is offered, or the codeplug has systems
	const shown = TABS.filter((k) => k !== "systems" || systemsShown(S.model, features()));
	if (shown.join() !== [...tabs.children].map((b) => b.dataset.tab).join()) {
		tabs.replaceChildren(...shown.map((k) => h("button", { type: "button", role: "tab", "data-tab": k, onclick: () => show(k) },
			t(`editor.tab.${k}`), k in counts ? h("span", { class: "ed-count" }) : null)));
	}
	for (const b of tabs.children) {
		const k = b.dataset.tab;
		b.setAttribute("aria-selected", String(S.tab === k));
		b.className = k === "problems" && errors ? "has-errors" : "";
		if (k in counts) b.querySelector(".ed-count").textContent = String(counts[k]);
	}
	const conn = S.conn ? t("editor.status.connected", { radio: S.conn.radio.name }) : "";
	status.textContent = [S.fileName, S.dirty ? t("editor.status.unsaved") : t("editor.status.saved"), conn].filter(Boolean).join(" · ");
	if (!drawn) renderView(p);
}

function show(tab) {
	S.tab = tab;
	S.grid = null;
	refresh();
}

let bar = null;	// the toolbar's undo and redo buttons, and the Save items it was built with

function renderToolbar() {
	const items = extensions.saveItems(api()), key = items.map(([label]) => label).join("\n");
	if (bar?.key !== key) buildToolbar(items, key);
	bar.undo.disabled = !S.history.canUndo;
	bar.redo.disabled = !S.history.canRedo;
}

function buildToolbar(items, key) {
	const save = h("details", { class: "ed-menu" }, h("summary", { class: "btn" }, t("editor.save")),
		h("div", { class: "ed-menu-list" },
			button(t("editor.save.bin"), () => saveFile("bin")),
			button(t("editor.save.tftp"), () => saveFile("tftp")),
			...items.map(([label, fn]) => button(label, fn))));
	save.addEventListener("click", (e) => {
		if (e.target.closest(".ed-menu-list button")) save.open = false;
	});
	const input = h("input", { type: "file", accept: ".bin,.zip,.yaml,.yml,.csv,.txt", hidden: true, onchange: async () => {
		const f = input.files?.[0];
		input.value = "";
		if (f) await openPicked(f.name, new Uint8Array(await f.arrayBuffer()));
	} });
	bar = { key, undo: button(t("editor.undo"), undo, { quiet: true }), redo: button(t("editor.redo"), redo, { quiet: true }) };
	toolbar.replaceChildren(
		h("div", { class: "ed-group" },
			button(t("editor.new"), newCodeplug),
			button(t("editor.open"), () => input.click()), input,
			save),
		h("div", { class: "ed-group" },
			button(t("editor.read"), readRadio),
			button(t("editor.write"), writeRadio, { primary: true })),
		h("div", { class: "ed-group" },
			bar.undo, bar.redo),
	);
}

function renderView(p) {
	const tab = S.tab;
	if (tab === "radio") return view.replaceChildren(radioTab());
	if (tab === "iddb") return view.replaceChildren(extensions.iddbTab(api()));
	if (tab === "systems") return view.replaceChildren(systemsTab(api(), features()));
	if (tab === "problems") return view.replaceChildren(problemsTab(p));
	// a table: keep the grid (focus, sort, selection) when only its rows changed
	if (S.grid && S.grid.table === tab) {
		// the modes offered follow the radio connected and the channels
		S.grid.g.columns = columns(tab, S.model, t, { features: features() });
		S.grid.g.setRows(S.model[tab]);
		S.grid.update();
		return;
	}
	const g = new Grid({
		columns: columns(tab, S.model, t, { features: features() }), rows: S.model[tab], t, empty: t(`editor.empty.${tab}`), label: t(`editor.tab.${tab}`),
		onChange: (row, col, value) => {
			let err = null;
			change(t("editor.undo.edit"), () => {
				err = col.set(row, value);
				return err ? false : undefined;
			});
			return err;
		},
		onSelect: () => S.grid?.update(),
		onOpen: tab === "channels" || tab === "zones" || tab === "rxLists" ? (r) => openRecord(tab, r) : null,
	});
	g.filter = S.filter[tab] || "";
	g.render();
	const filter = h("input", { type: "search", class: "ed-filter", placeholder: t("editor.filter"), "aria-label": t("editor.filter"), value: g.filter,
		oninput: (e) => {
			S.filter[tab] = e.target.value;
			g.setFilter(e.target.value);
			S.grid?.update();	// what its buttons act on
		} });
	const actions = h("div", { class: "ed-actions" });
	const update = () => {
		const next = tableActions(tab, g), now = [...actions.children];
		if (next.length !== now.length) return actions.replaceChildren(...next);
		// the same buttons: only Bulk Edit's text changes, with its count
		now.forEach((b, i) => {
			if (b.textContent !== next[i].textContent) b.textContent = next[i].textContent;
			b.disabled = next[i].disabled;
		});
	};
	S.grid = { table: tab, g, update };
	update();
	view.replaceChildren(h("div", { class: "ed-bar" }, actions, filter), g.el);
}

function tableActions(tab, g) {
	const sel = g.selection();
	const full = S.model[tab].length >= TABLE_MAX[tab];
	const numbered = tab !== "zones";
	const out = [
		// first, so it sits above the row checkboxes it acts on; not on a table with nothing it can set (zones, RX lists)
		bulkColumns(tab, S.model, t, { features: features() }).length ? button(sel.length ? t("editor.bulk_edit_n", { n: sel.length }) : t("editor.bulk_edit"), () => bulkSet(tab, g), { disabled: sel.length < 2 }) : null,
		button(t("editor.add"), () => addRecord(tab, g), { disabled: full }),
		button(t("editor.duplicate"), () => duplicate(tab, g), { disabled: full || !g.targets().length }),
		button(t("editor.delete"), () => del(tab, g), { disabled: !g.targets().length, danger: true }),
		button(t("editor.move_up"), () => move(tab, g, -1), { disabled: !g.targets().length, quiet: true }),
		button(t("editor.move_down"), () => move(tab, g, 1), { disabled: !g.targets().length, quiet: true }),
		button(t("editor.move_to"), () => moveToDialog(tab, g), { disabled: !g.targets().length, quiet: true }),
	].filter(Boolean);
	if (numbered) out.push(button(t("editor.renumber"), () => renumber(tab), { quiet: true }));
	out.push(...extensions.tableActions(tab, api()));
	return out;
}

// --- Table actions ---

function blank(tab) {
	const n = (base) => {
		const names = new Set(S.model[tab].map((x) => x.name));
		let i = S.model[tab].length + 1;
		while (names.has(`${base} ${i}`)) i++;
		return `${base} ${i}`;
	};
	switch (tab) {
	case "channels": return newChannel({ name: n(t("editor.new.channel")) });
	case "contacts": return newContact({ name: n(t("editor.new.contact")), id: 9 });
	case "zones": return { name: n(t("editor.new.zone")), channels: [] };
	case "rxLists": return { number: null, name: n(t("editor.new.rx_list")), contacts: [] };
	case "dtmfContacts": return { number: null, name: n(t("editor.new.dtmf")), code: "0" };
	case "aprs": return { number: null, name: "APRS", ssid: 7, lat: 0, lon: 0, path1: "WIDE1-1", path2: "", symTable: "/", symCode: ">", comment: "", txHz: 0, baud300: false, useFixed: false, qsy: false, silent: false, ambiguity: 0 };
	}
}

function addRecord(tab, g) {
	const r = blank(tab);
	change(t("editor.undo.add"), () => {
		S.model[tab].push(r);
		if (tab !== "zones") assignNumbers(S.model[tab], TABLE_MAX[tab]);
	});
	g.focusRow(r);
	if (tab === "zones" || tab === "rxLists") openRecord(tab, r);
}

function duplicate(tab, g) {
	const src = g.targets();
	const room = TABLE_MAX[tab] - S.model[tab].length;
	change(t("editor.undo.duplicate"), () => {
		for (const r of src.slice(0, room)) {
			const c = { ...r, number: null, name: fitName(r.name + " +", tab === "aprs" ? LIMITS.aprsName : LIMITS.name) };
			for (const k of Object.keys(c)) if (Array.isArray(c[k])) c[k] = c[k].slice();
			S.model[tab].push(c);
		}
		if (tab !== "zones") assignNumbers(S.model[tab], TABLE_MAX[tab]);
	});
}

function del(tab, g) {
	const items = g.targets();
	if (!items.length) return;
	const go = () => change(t("editor.undo.delete"), () => remove(S.model, tab, items));
	if (items.length === 1) return go();
	confirmDialog(t("editor.delete_confirm", { n: items.length }), t("editor.delete"), go);
}

function move(tab, g, d) {
	const items = g.targets();
	change(t("editor.undo.move"), () => {
		if (tab === "zones") {
			const list = S.model.zones;
			const idx = items.map((x) => list.indexOf(x)).sort((a, b) => (d < 0 ? a - b : b - a));
			for (const i of idx) {
				const j = i + d;
				if (j < 0 || j >= list.length || items.includes(list[j])) continue;
				[list[i], list[j]] = [list[j], list[i]];
			}
			return;
		}
		// numbered records swap numbers with their neighbor in number order
		const list = [...S.model[tab]].sort((a, b) => a.number - b.number);
		const idx = items.map((x) => list.indexOf(x)).sort((a, b) => (d < 0 ? a - b : b - a));
		for (const i of idx) {
			const j = i + d;
			if (j < 0 || j >= list.length || items.includes(list[j])) continue;
			[list[i].number, list[j].number] = [list[j].number, list[i].number];
			[list[i], list[j]] = [list[j], list[i]];
		}
		S.model[tab].sort((a, b) => a.number - b.number);
	});
	g.sort = null;
	g.render();
}

// The targets to a number (a zone has none: its place in the list), as one block and one undo step
function moveToDialog(tab, g) {
	const items = g.targets(), list = S.model[tab], zones = tab === "zones";
	const places = zones ? list.map((_, i) => i + 1) : list.map((r) => r.number);
	const max = Math.max(...places);
	const input = h("input", { type: "number", min: "1", max: String(max), value: String(Math.min(...items.map((r) => places[list.indexOf(r)]))) });
	const errs = h("p", { class: "notice bad", role: "alert", hidden: true });
	const go = (close) => {
		const at = Number(input.value);
		if (!Number.isInteger(at) || at < 1 || at > max) {
			errs.textContent = t("editor.err.range", { min: 1, max });
			errs.hidden = false;
			return;
		}
		close();
		change(t("editor.undo.move"), () => moveTo(S.model, tab, items, at));
		g.sort = null;
		g.render();
		g.focusRow(items[0]);
	};
	const d = dialog(t("editor.move_to"), [h("label", {}, t(zones ? "editor.move_to_place" : "editor.move_to_number"), " ", input),
		h("p", { class: "small muted" }, t("editor.move_to_help")), errs], t("editor.undo.move"), go);
	input.addEventListener("keydown", (e) => {
		if (e.key !== "Enter") return;
		e.preventDefault();
		go(() => d.close());
	});
	input.select();
}

function renumber(tab) {
	change(t("editor.undo.renumber"), () => {
		const list = [...S.model[tab]].sort((a, b) => a.number - b.number);
		list.forEach((r, i) => (r.number = i + 1));
		S.model[tab] = list;
	});
}

function bulkSet(tab, g) {
	const rows = g.selection();
	const cols = bulkColumns(tab, S.model, t, { features: features() });
	if (!cols.length) return;
	const pickCol = h("select", {}, ...cols.map((c, i) => h("option", { value: String(i) }, c.label)));
	const slot = h("div");
	const errs = h("p", { class: "notice bad", role: "alert", hidden: true });
	let input;
	const fill = () => {
		const c = cols[pickCol.selectedIndex];
		if (c.type === "select") {
			const opts = c.options(rows[0]);
			input = h("select", {}, ...opts.map(([, label], i) => h("option", { value: String(i) }, label)));
			input._opts = opts;
		} else if (c.type === "bool") {
			input = h("select", {}, h("option", { value: "1" }, t("editor.yes")), h("option", { value: "0" }, t("editor.no")));
		} else input = h("input", { type: "text" });
		slot.replaceChildren(h("label", {}, t("editor.value"), input));
	};
	pickCol.addEventListener("change", fill);
	fill();
	dialog(t("editor.bulk_edit_n", { n: rows.length }), [h("label", {}, t("editor.field"), pickCol), slot, errs], t("editor.apply"), (close) => {
		const c = cols[pickCol.selectedIndex];
		const v = c.type === "select" ? input._opts[input.selectedIndex][0] : c.type === "bool" ? input.value === "1" : input.value;
		let err = null;
		change(t("editor.undo.edit"), () => {
			for (const r of rows) {
				err = c.set(r, v);
				if (err) return false;
			}
		});
		if (err) {
			errs.hidden = false;
			errs.textContent = err;
			return;
		}
		close();
	});
}

function openRecord(tab, r) {
	if (tab === "channels") {
		// a channel of a kind keeps its stand-in record (channelmodes.js syncModes), whatever the form's hidden fields hold
		formDialog(t("editor.channel_title", { name: r.name }), channelForm(S.model, t, { features: features() }), r, t, (work) => change(t("editor.undo.edit"), () => {
			Object.assign(r, work);
			syncModes(S.model);
		}));
	} else if (tab === "zones") {
		membersDialog(t("editor.zone_title", { name: r.name }), r.channels, [...S.model.channels].sort((a, b) => a.number - b.number), LIMITS.zoneChannels, t,
			(c) => `${c.number} · ${c.name}`, (list) => change(t("editor.undo.edit"), () => (r.channels = list)));
	} else if (tab === "rxLists") {
		membersDialog(t("editor.rx_list_title", { name: r.name }), r.contacts, S.model.contacts.filter((c) => c.type === "group"), LIMITS.rxListContacts, t,
			(c) => `${c.name} (${c.id})`, (list) => change(t("editor.undo.edit"), () => (r.contacts = list)));
	}
}

// --- Radio tab: the radio-wide settings ---

function radioTab() {
	const g = S.model.general;
	const field = (key, label, max, help, parse) => {
		const input = h("input", { type: "text", value: g[key] ?? "", maxlength: max, id: "g-" + key, spellcheck: "false" });
		const err = h("span", { class: "small ed-err", role: "alert" });
		input.addEventListener("change", () => {
			const res = parse(input.value);
			input.setAttribute("aria-invalid", String(!!res.error));
			if (res.error) {
				err.textContent = res.error;
				return;
			}
			err.textContent = "";
			change(t("editor.undo.edit"), () => (S.model.general = { ...S.model.general, [key]: res.value }), { drawn: true });
			input.value = res.value ?? "";
		});
		return h("div", { class: "form-row" }, h("label", { for: "g-" + key }, label), input, help ? h("span", { class: "small muted" }, help) : null, err);
	};
	const text = (max) => (v) => (v.length > max ? { error: t("editor.err.too_long", { max }) } : { value: v });
	const num = (lo, hi) => (v) => {
		const n = Number(v.trim() || 0);
		return Number.isInteger(n) && n >= lo && n <= hi ? { value: n } : { error: t("editor.err.range", { min: lo, max: hi }) };
	};
	// a number kept as a key of the settings area (kv.js KEYS): the row gives its range, empty is an absent key
	const areaKey = (name) => (v) => parseAreaKey(KEYS.find((row) => row.name === name), v, t);
	// a bool kept as a key of the settings area: Not set (an absent key, the radio keeps its own), On or Off
	const onOff = (key, label) => {
		const sel = h("select", { id: "g-" + key },
			h("option", { value: "" }, t("editor.general.not_set")),
			h("option", { value: "1" }, t("editor.general.on")),
			h("option", { value: "0" }, t("editor.general.off")));
		sel.value = g[key] == null ? "" : g[key] ? "1" : "0";
		sel.addEventListener("change", () => change(t("editor.undo.edit"),
			() => (S.model.general = { ...S.model.general, [key]: sel.value === "" ? null : sel.value === "1" }), { drawn: true }));
		return h("div", { class: "form-row" }, h("label", { for: "g-" + key }, label), sel,
			h("span", { class: "small muted" }, t("editor.general.tone_help")));
	};
	// a signaling tone record of the settings area (kv.js RECORD_KEYS, codeplug-settings.md 3.3): Not set, or Set with the
	// outputs and the ten steps. A value out of range is the Problems tab's to say
	const sigBlock = (row) => {
		let rec = g[row.name];
		const id = `g-${row.name}`;
		const put = (next, opts) => change(t("editor.undo.edit"), () => (S.model.general = { ...S.model.general, [row.name]: next }), opts);
		const title = h("h4", { class: "sig-title" }, t(`editor.sig.${row.name.slice(3).toLowerCase()}`));
		if (rec == null) {
			return h("section", { class: "sig-card sig-off" }, h("div", { class: "sig-head" }, title,
				h("span", { class: "small muted sig-state" }, t("editor.sig.unset")),
				button(t("editor.sig.customize"), () => put({ dmr: 0, fm: 0, hz: Array(SIG_STEPS).fill(0), ms: Array(SIG_STEPS).fill(0) }), { quiet: true })));
		}
		const edit = (next) => {
			rec = next;
			put(rec, { drawn: true });
			draw();
		};
		const outputs = (key, air) => {
			const o = h("select", { id: `${id}-${key}` },
				...[0, 1, 2, 3, 4].filter((v) => air || (v !== 3 && v !== 4)).map((v) => h("option", { value: String(v) }, t(`editor.sig.out.${v}`))));
			o.value = String(rec[key]);
			o.addEventListener("change", () => edit({ ...rec, [key]: Number(o.value) }));
			return h("div", { class: "form-row" }, h("label", { for: o.id }, t(`editor.sig.${key}`)), o);
		};
		// a step's cell: a number that stays as typed until it is valid; an out of range one is marked, never clamped
		const cell = (key, i, max, step) => {
			const inp = h("input", { type: "number", min: "0", max: String(max), step: String(step), value: String(rec[key][i]), inputmode: "numeric",
				"aria-label": `${t("editor.sig.step", { n: i + 1 })} ${t(`editor.sig.${key === "hz" ? "hz" : "ms"}`)}` });
			inp.addEventListener("change", () => {
				const n = Math.trunc(Number(inp.value));
				edit({ ...rec, [key]: rec[key].map((x, j) => (j === i ? (Number.isFinite(n) && n >= 0 ? n : 0) : x)) });
			});
			cells.push(() => {
				const bad = rec[key][i] > max || rec[key][i] % step !== 0;
				if (inp.value !== String(rec[key][i])) inp.value = String(rec[key][i]);
				inp.className = bad ? "sig-bad" : "";
				inp.setAttribute("aria-invalid", String(bad));
			});
			return h("td", {}, inp);
		};
		const cells = [];
		const rows = Array.from({ length: SIG_STEPS }, (_, i) => h("tr", {}, h("th", { scope: "row" }, String(i + 1)),
			cell("hz", i, SIG_HZ_MAX, SIG_HZ_UNIT), cell("ms", i, SIG_MS_MAX, 10)));
		const sum = h("p"), roll = h("div", { class: "sig-roll", role: "img" });
		// what follows from the steps. The chain ends at the first step of 0 ms (kv.js, sigtone.h), so the steps after it are
		// shown dimmed
		const draw = () => {
			for (const f of cells) f();
			const end = rec.ms.indexOf(0), ran = end < 0 ? rec.ms : rec.ms.slice(0, end);
			rows.forEach((tr, i) => { tr.className = i > ran.length ? "sig-dim" : ""; });
			const total = ran.reduce((a, m) => a + m, 0);
			sum.className = "small sig-total" + (total > SIG_MS_MAX ? " ed-err" : " muted");
			sum.textContent = total === 0 ? t("editor.sig.empty") : t(total > SIG_MS_MAX ? "editor.sig.over" : "editor.sig.total", { ms: total, max: SIG_MS_MAX });
			roll.setAttribute("aria-label", t("editor.sig.roll", { ms: total }));
			roll.innerHTML = sigRollSvg(rec);
		};
		draw();
		const play = button(t("editor.sig.play"), () => sigPlay(rec, play, t), { quiet: true });
		return h("section", { class: "sig-card" },
			h("div", { class: "sig-head" }, title, play, button(t("editor.sig.reset"), () => put(null), { quiet: true })),
			h("div", { class: "sig-body" },
				h("div", { class: "sig-side" }, h("div", { class: "sig-outs" }, outputs("dmr", row.air), outputs("fm", row.fmAir)), roll, sum),
				h("div", { class: "sig-tables" }, ...[rows.slice(0, SIG_STEPS / 2), rows.slice(SIG_STEPS / 2)].map((half) =>
					h("table", { class: "sig-steps" },
						h("thead", {}, h("tr", {}, h("th", {}, t("editor.sig.step_col")), h("th", {}, t("editor.sig.hz")), h("th", {}, t("editor.sig.ms")))),
						h("tbody", {}, ...half))))));
	};
	const parts = [
		h("div", { class: "form-grid ed-radio-form" },
			field("dmrId", t("editor.general.dmr_id"), 8, t("editor.general.dmr_id_help"), num(0, 0xFFFFFF)),
			field("radioName", t("editor.general.radio_name"), LIMITS.radioName, t("editor.general.radio_name_help"), text(LIMITS.radioName)),
			field("bootLine1", t("editor.general.boot1"), LIMITS.bootText, null, text(LIMITS.bootText)),
			field("bootLine2", t("editor.general.boot2"), LIMITS.bootText, null, text(LIMITS.bootText)),
			field("groupHang", t("editor.general.group_hang"), 3, t("editor.general.hang_help"), num(0, 255)),
			field("privateHang", t("editor.general.private_hang"), 3, t("editor.general.hang_help"), num(0, 255)),
			field("arsServer", t("editor.general.ars_server"), 8, t("editor.general.ars_server_help"), areaKey("arsServer")),
			field("ipGateway", t("editor.general.ip_gateway"), 8, t("editor.general.ip_gateway_help"), areaKey("ipGateway")),
			onOff("callEndTone", t("editor.general.call_end_tone")),
			onOff("totWarnTone", t("editor.general.tot_warn_tone")),
			onOff("batteryTone", t("editor.general.battery_tone")),
			onOff("txDenyTone", t("editor.general.tx_deny_tone")),
			...modeSettingsPart(api(), features())),
		h("h3", {}, t("editor.sig.title")),
		h("p", { class: "small muted" }, t("editor.sig.help")),
		h("div", { class: "sig-grid" }, ...RECORD_KEYS.map(sigBlock)),
	];
	if (S.conn) {
		const p = S.conn.probe;
		parts.push(h("h3", {}, t("editor.connected_radio")), h("dl", { class: "specs" },
			h("dt", {}, t("editor.radio_model")), h("dd", {}, S.conn.radio.name),
			h("dt", {}, t("editor.firmware")), h("dd", {}, p?.git || "?")));
	}
	return h("div", {}, ...parts);
}

// --- Signaling tone roll and preview ---

// The chain as a pitch against time: a bar a step, as wide as it lasts on a fixed axis of SIG_MS_MAX and as high as its
// frequency (0 to SIG_HZ_MAX). A pause is a tick on the baseline. Steps after the first of 0 ms are not drawn; what is
// past the limit is marked. Numbers only, so it is safe to set as markup
function sigRollSvg(rec) {
	const W = 900, H = 72, pad = 2;
	let x = 0, out = "";
	for (let i = 0; i < SIG_STEPS && rec.ms[i] > 0; i++) {
		const w = rec.ms[i], hz = Math.min(rec.hz[i], SIG_HZ_MAX);
		const over = x + w > SIG_MS_MAX;
		const cls = over ? "sig-r-over" : "sig-r-bar";
		if (hz === 0) out += `<rect class="sig-r-pause" x="${x}" y="${H - 3}" width="${Math.max(w - 2, 1)}" height="3"/>`;
		else {
			const bh = Math.max(4, Math.round((hz / SIG_HZ_MAX) * (H - pad * 2)));
			out += `<rect class="${cls}" x="${x}" y="${H - bh}" width="${Math.max(w - 2, 1)}" height="${bh}" rx="2"/>`;
		}
		x += w;
	}
	const grid = [300, 600].map((g) => `<line class="sig-r-grid" x1="${g}" x2="${g}" y1="0" y2="${H}"/>`).join("");
	return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" focusable="false"><rect class="sig-r-bg" width="${W}" height="${H}" rx="4"/>${grid}${out}</svg>`;
}

let sigAudio = null;
// Plays the chain on the browser's speaker: a sine a step with 2 ms fades, as the radio makes it (sigtone.c)
function sigPlay(rec, btn, t) {
	try {
		sigAudio = sigAudio || new (window.AudioContext || window.webkitAudioContext)();
		const ctx = sigAudio;
		const now = ctx.currentTime + 0.05;
		let at = now;
		for (let i = 0; i < SIG_STEPS && rec.ms[i] > 0; i++) {
			const d = Math.min(rec.ms[i], SIG_MS_MAX) / 1000;
			if (rec.hz[i] > 0) {
				const o = ctx.createOscillator(), g = ctx.createGain();
				o.frequency.value = Math.min(rec.hz[i], SIG_HZ_MAX);
				g.gain.setValueAtTime(0, at);
				g.gain.linearRampToValueAtTime(0.25, at + 0.002);
				g.gain.setValueAtTime(0.25, Math.max(at + 0.002, at + d - 0.002));
				g.gain.linearRampToValueAtTime(0, at + d);
				o.connect(g).connect(ctx.destination);
				o.start(at);
				o.stop(at + d + 0.01);
			}
			at += d;
		}
		btn.disabled = true;
		setTimeout(() => { btn.disabled = false; }, Math.max(100, (at - now) * 1000 + 100));
	} catch {
		btn.textContent = t("editor.sig.no_audio");
	}
}

// --- Problems tab ---

function problemsTab(p) {
	if (!p.length) return notice(t("editor.problems.none"), "ok");
	const rows = p.map((x) => {
		const what = x.item ? (x.item.number ? `${t(`editor.tab.${x.table}`)} ${x.item.number} · ${x.item.name}` : `${t(`editor.tab.${x.table}`)} · ${x.item.name}`) : t(`editor.tab.${x.table === "general" ? "radio" : x.table}`);
		const go = x.item ? button(t("editor.problems.show"), () => {
			show(x.table);
			S.grid?.g.focusRow(x.item);
		}, { quiet: true }) : button(t("editor.problems.show"), () => show(x.table === "general" ? "radio" : x.table), { quiet: true });
		return h("tr", {}, h("td", {}, h("span", { class: `badge ${x.level === "error" ? "badge-bad" : "badge-testing"}` }, t(`editor.level.${x.level}`))),
			h("td", {}, what), h("td", {}, t(`editor.problem.${x.code}`, { ...x.params, field: x.field ? t(`editor.field.${x.field}`) : "" })), h("td", {}, go));
	});
	return h("div", { class: "table-wrap" }, h("table", { class: "data" }, h("tbody", {}, ...rows)));
}

// --- Files ---

// A codeplug read from a file in place of the one open, after a question when that has unsaved changes: load() drops
// its undo and its draft
function replaceWith(image, name, then) {
	const model = decode(image);
	const go = () => {
		load(model, name.replace(/\.[^.]+$/, ""));
		then();
	};
	if (S.dirty) confirmDialog(t("editor.open_confirm", { name }), t("editor.open"), go);
	else go();
}

async function openPicked(name, bytes) {
	try {
		const f = await openFile(name, bytes);
		if (f.kind === "image") {
			replaceWith(f.image, name, () => say(t("editor.opened", { name }), "ok"));
		} else if (f.kind === "converted") {
			// another firmware's codeplug (a stock radio's backup, say): converted, never shown as raw bytes
			replaceWith(f.image, name, () => {
				const c = f.counts;
				diag.note("codeplug converted", { from: f.from, ...c, notes: f.notes });
				say(t("editor.converted", { name, format: t(`editor.format.${f.from}`), channels: c.channels, zones: c.zones, contacts: c.contacts, rxLists: c.rxLists }),
					f.notes.length ? "warn" : "ok");
				if (f.notes.length) {
					dialog(t("editor.converted_left_out"), [h("ul", {}, ...f.notes.map((x) => h("li", {}, t(`editor.qdmr.note.${x.code}`, { n: x.n }))))],
						null, null, () => {}, { cancel: t("editor.close") });
				}
			});
		} else if (f.kind === "foreign") {
			diag.note("codeplug not readable", { format: f.format, size: bytes.length });
			say(f.format === "tyt-uv380-rdt" ? t("editor.err.foreign_rdt") : t("editor.err.foreign", { format: t(`editor.format.${f.format}`) }), "bad");
		} else {
			const handled = await extensions.openText(f, name, api());
			if (!handled) say(t("editor.err.unknown_file", { name }), "bad");
		}
	} catch (e) {
		const rec = diag.error("open file", e, { name, size: bytes?.length });
		say(e instanceof FileError ? t(`editor.err.${e.code}`, { name }) : t("editor.err.open_failed", { error: e.message }), "bad", { report: rec });
	}
}

function saveFile(kind) {
	const errors = problems().filter((p) => p.level === "error");
	if (errors.length) return say(t("editor.err.fix_first", { n: errors.length }), "bad");
	const img = encode(S.model);
	// keys (channel-modes.md 8) go into a file only when the user turns them on for this export
	const n = countSecrets(img.bytes), unread = areaUnreadable(img.bytes);
	if (!n && !unread) {
		withoutSecrets(img.bytes);	// one left behind the area's entries isn't counted
		return saveImage(kind, img);
	}
	const box = h("input", { type: "checkbox", id: "keep-secrets" });
	dialog(t("editor.secrets.title"), [h("p", {}, unread ? t("editor.secrets.unreadable") : t("editor.secrets.text", { n })),
		h("div", { class: "form-row form-check" }, h("label", { for: "keep-secrets" }, t("editor.secrets.include")), box)],
	t("editor.save"), (close) => {
		close();
		if (!box.checked) {
			withoutSecrets(img.bytes);
			dropUnreadable(img.bytes);
		}
		saveImage(kind, img, box.checked);
	});
}

// whole: nothing was left out of the file
function saveImage(kind, img, whole = true) {
	if (kind === "tftp") {
		download("codeplug.bin", tftpBytes(img, iddbEnd(S.conn?.radio)));
		say(t("editor.saved_tftp"), "info");
		return;
	}
	download(`${datedName(S.fileName)}.bin`, saveBytes(img));
	if (!whole) return;	// the keys are in no file: still unsaved
	S.dirty = false;
	refresh();
	draftSafe();
}

function newCodeplug() {
	const go = () => {
		load(empty(), "codeplug");
		if (!D.other) othersDraft().then((d) => d ?? clearDraft());
	};
	if (S.dirty) confirmDialog(t("editor.new_confirm"), t("editor.new"), go);
	else go();
}

// --- Radio ---

async function connect() {
	// a connection whose port went away (a radio unplugged, or restarted after a write) is made again: kept, every
	// later read or write went to nothing and failed with no answer
	if (S.conn?.transport.lost) {
		diag.note("radio connection lost: connecting again");
		await dropConnection();
	}
	if (S.conn) return S.conn;
	let stream, cable = false;
	if (S.sim) {
		// #sim-compact: firmware that reads a format C ID database; &release=vYY.M: a radio that runs that release;
		// &git_time=N: a build of a commit from that time (Unix seconds)
		const hash = location.hash;
		S.fake = S.fake || new FakeCpsRadio({ board: "DM-1701", image: CodeplugImage.blank().bytes, foreign: hash === "#sim-foreign",
			// #sim-modes: firmware that runs every channel mode the editor knows (modes.js)
			features: hash.startsWith("#sim-compact") ? "FM,DMR,IDDB_COMPACT" : hash.startsWith("#sim-modes") ? "FM,DMR,DMR_TRUNK,P25,P25_TRUNK,NXDN,YSF" : "FM,DMR", release: hash.match(/[#&]release=([\w.]+)/)?.[1],
			gitTime: Number(hash.match(/[#&]git_time=(\d+)/)?.[1]) || 0 });
		stream = S.fake.stream();
	} else {
		if (!serialSupported()) throw new TransportError("no_serial");
		// one chooser for both links: the radio's own USB port, or a programming cable, told apart by the port's USB ID.
		// A port granted before where RadioFoundry answers needs no chooser. A radio in USB network mode is asked for
		// its serial port first, where WebUSB reaches it (netmode.js); it goes back when it restarts. The wait is short:
		// the chooser below must still open in this click
		await toSerial({ http: false, ms: CLICK_WAIT_MS });
		const known = await knownRadioPort([RFOUNDRY_USB, ...CABLES]);
		let port = known?.port;
		if (!port) {
			try {
				port = await choosePort({ filters: [RFOUNDRY_USB, ...CABLES] });
			} catch (e) {
				if (e?.name !== "NotFoundError") throw e;
				say(t("editor.connect.none"), "warn");
				// the message says a radio in network mode isn't listed: the radio's own page switches it where
				// WebUSB couldn't (netmode.js). A tab, so from a click
				const go = button(t("flash.net.switch"), async () => {
					go.disabled = true;
					const r = await toSerial();
					say(t(r.back ? "flash.net.switched" : "flash.net.switch_unseen"), r.back ? "info" : "warn");
				});
				messages.firstChild?.append(h("p", {}, go), h("p", { class: "small" }, t("flash.net.not_secure")));
				return null;
			}
		}
		const info = port.getInfo?.() || {};
		cable = !(info.usbVendorId === RFOUNDRY_USB.usbVendorId && info.usbProductId === RFOUNDRY_USB.usbProductId);
		diag.note(known ? "port known" : "port chosen", { cable, ...info });
		stream = known?.stream || await SerialStream.open(port);
	}
	const tr = new CpsSerial(stream, { cable });
	try {
		const { radio, probe } = await tr.identify(S.radios);
		diag.note("radio found", { radio: radio.id, board: probe.board, git: probe.git, features: probe.features });
		// dbKnown: the radio's ID database is the model's (read or written since the model was loaded)
		S.conn = { transport: tr, radio: sizedRadio(tr), probe, image: null, uid: null, cable, dbKnown: false };
		return S.conn;
	} catch (e) {
		await tr.close();
		throw e;
	}
}

// The radio as radios.json has it, its codeplug's room cut to what this one says it has (transport.js end), so the ID
// database is sized for it
function sizedRadio(tr) {
	const r = tr.radio, cp = r.codeplug;
	return tr.end < cp.end - cp.base ? { ...r, codeplug: { ...cp, end: cp.base + tr.end } } : r;
}

function radioError(e) {
	if (e instanceof TransportError) {
		const p = { ...e.params };
		if (typeof p.addr === "number") p.addr = `0x${p.addr.toString(16).toUpperCase()}`;
		return t(`editor.radio_err.${e.code}`, p);
	}
	if (e instanceof FastError && e.status === "no answer") return t("editor.radio_err.no_answer");
	if (noDeviceChosen(e)) return null;	// the user closed the port chooser
	// the browser's own serial errors (a port another program holds, a radio unplugged): what to do, then its words
	const key = browserErrorKey(e);
	if (key) return `${t(key)} (${e.message})`;
	return t("editor.radio_err.other", { error: e?.message || String(e) });
}

const preparedText = (c) => (c?.prepared ? `${t("editor.storage.done", { radio: c.radio.name })} ` : "");

// A failure with a radio: into the log and the console with what was being done, then shown with the way to report it.
// prepared: preparedText() before a write, said ahead of "nothing has been written"
async function fail(stage, e, prepared = "") {
	const rec = diag.error(stage, e);
	await dropConnection();
	if (e?.code === "radio_changed" && e.sent === false) return say(prepared + t("editor.write_changed"), "bad");
	// only a write puts sent on its errors: a stopped read sent nothing either
	if (e?.message === "stopped" && !e.sent) return say(prepared + t("editor.write_stopped"), "warn");
	const msg = e?.code === "write_refused" && e.sent === false ? prepared + t("editor.write_not_taken") : radioError(e);
	if (msg) say(msg, "bad", { report: rec });
}

// A radio fresh from its original firmware may still hold that firmware's data where RadioFoundry keeps its settings: it then
// refuses every write (settings-store.md 5). Offer to prepare it, then claim a foreign ID database range; true when the
// radio can take the write, "changed" when another radio is there once the user agreed (nothing is erased then)
async function ensureStorage(c, changed) {
	if (c.storage?.region === "ours" && (!c.storage.rangeForeign || c.rangeTried)) return true;
	c.storage = await c.transport.storage();
	diag.note("storage region", c.storage);
	if (c.storage?.region === "foreign") {
		const claimed = await claimRegion(c, changed);
		if (claimed !== true) return claimed;
	}
	if (c.storage?.region === "ours" && c.storage.rangeForeign && !c.rangeTried) {
		// the ID database's range holds foreign data: claimed without asking, as the flasher does after an update; until
		// then the radio offers the database less room. One try a connection, so a range that won't mount isn't erased
		// again before every write
		c.rangeTried = true;
		const done = await c.transport.claimStorage(c.uid).catch((e) => {
			if (e.code === "radio_changed") throw e;
			return false;
		});
		diag.note("storage range claim", { done });
		c.storage = { ...c.storage, rangeForeign: !done };
	}
	return true;
}

// The settings region, after the user agrees; c.storage read again after it, since the range reads as ours only once
// the region is. False when the user declines, "changed" when another radio is on the line by then
async function claimRegion(c, changed) {
	const asked = c.transport.target(c.uid);
	const go = await new Promise((resolve) => {
		let ok = false;
		dialog(t("editor.storage.title"), [...changedLine(changed), h("p", {}, t("editor.storage.text", { radio: c.radio.name })), h("p", {}, t("editor.storage.text2"))],
			t("editor.storage.prepare"), (close) => { ok = true; close(); }, () => resolve(ok));
	});
	if (!go) return false;
	await onLine(c);
	if (!sameValue(c.transport.target(c.uid), asked)) return "changed";
	const done = await withProgress(t("editor.storage.preparing", { radio: c.radio.name }), async (bar) => {
		bar.set(0, 1);
		return c.transport.claimStorage(c.uid);
	});
	diag.note("storage claim", { done });
	if (!done) throw new TransportError("storage_claim_failed");
	c.storage = (await c.transport.storage()) ?? { region: "ours" };
	say(t("editor.storage.done", { radio: c.radio.name }), "ok");
	c.prepared = true;	// said again with the write's outcome, which replaces this message
	return true;
}

async function withProgress(title, fn) {
	const bar = progressBar();
	const ctrl = new AbortController();
	const d = dialog(title, [bar.el], null, null, () => ctrl.abort(), { cancel: t("editor.stop") });
	try {
		return await fn(bar, ctrl.signal);
	} finally {
		d.close();
	}
}

// One radio operation at a time. Connecting shows no dialog while it probes (up to 2 s), so a second click on Read
// started a second connection to the same port: it failed with "The port is already open", and its failure dropped
// the first connection too
let radioBusy = false;
async function exclusive(fn) {
	if (radioBusy) return diag.note("radio busy: click ignored");
	radioBusy = true;
	try {
		return await fn();
	} finally {
		radioBusy = false;
	}
}

// The radio on the line now. A write sends only the bytes that differ from c.image, so c.image must be this radio's:
// a programming cable stays open while one radio is swapped for the next, and nothing learned from the last one holds
// for the new one. A different chip UID, or none (firmware that doesn't say), drops it all and the write reads first
async function onLine(c) {
	const uid = await c.transport.who(S.radios);
	c.radio = sizedRadio(c.transport);
	c.probe = c.transport.probe;
	if (!uid || uid !== c.uid) {
		if (c.image) diag.note("radio changed: read before write", { was: c.uid, now: uid });
		Object.assign(c, { image: null, dbKnown: false, storage: null, rangeTried: false, prepared: false });
		if (uid !== c.uid) c.rate = null;
	}
	const known = uid && S.baselines?.get(uid);
	S.areaSource = known?.base ?? null;
	S.areaHeld = known?.held ?? null;
	// this radio's bytes from an earlier session (files.js): only with the fast protocol, which trusts a block of it
	// only where the radio's CRC matches; the CPS would trust it whole
	if (uid !== c.cacheUid) {
		const bytes = uid && c.transport.fast ? await loadRadioImage(uid) : null;
		c.cache = bytes ? new CodeplugImage(bytes) : null;
		c.cacheUid = uid;
		if (c.cache) diag.note("radio image from an earlier session", { bytes: bytes.length });
	}
	c.uid = uid;
}

// The radio's bytes as now known kept for the next session; the ID database's from the cache when this session
// didn't read it (the fast protocol checks each block anyway)
function keepRadioImage(c) {
	if (!c.uid || !c.transport.fast || !c.image) return;
	let img = c.image;
	if (!c.dbKnown) {
		// without the header of a database that wasn't read: with it the next read takes the database for known
		img = c.image.clone();
		if (dbHeader(img.bytes)) img.bytes.fill(0xFF, IDDB_HEADER[0], IDDB_HEADER[1]);
		for (const [a, b] of c.cache && dbHeader(c.cache.bytes) ? iddbRanges(c.cache) : []) {
			img.ensure(b);
			img.bytes.set(c.cache.bytes.subarray(a, b), a);
		}
	}
	c.cache = img.clone();
	saveRadioImage(c.uid, c.cache.bytes);
}

// The offer to convert a format N database to C, after a read: at most once in 12 hours for each radio model,
// whatever the answer (a converted database isn't offered again anyway)
const CONVERT_QUIET = 12 * 3600 * 1000;

function convertDue(radio) {
	const key = `rfoundry-editor-iddb-convert:${radio}`;
	try {
		if (Date.now() - Number(localStorage.getItem(key) || 0) < CONVERT_QUIET) return false;
		localStorage.setItem(key, String(Date.now()));
	} catch { /* without storage the offer comes after every read */ }
	return true;
}

// A read of the ID database expected to take this long or longer (seconds) is offered, not made
const IDDB_ASK = 20;

function askIddb(c, db, bytes, seconds) {
	return new Promise((done) => {
		let yes = false;
		dialog(t("editor.iddb_read.title"), [h("p", {}, t("editor.iddb_read.text", { radio: c.radio.name, n: db.count,
			size: kb(bytes), time: duration(seconds) })), h("p", {}, t("editor.iddb_read.skip_help"))],
		t("editor.iddb_read.read"), (close) => {
			yes = true;
			close();
		}, () => done(yes), { cancel: t("editor.iddb_read.skip") });
	});
}

const kb = (n) => n >= 1e6 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.ceil(n / 1024)} KB`;

function duration(s) {
	return s < 90 ? t("editor.about_seconds", { n: Math.ceil(s / 5) * 5 }) : t("editor.about_minutes", { n: Math.round(s / 60) });
}

// The baseline of the radio on the line: base, the codeplug's own encoding, now that the radio holds it, and held, the
// radio's settings area then: a later difference was made elsewhere. A radio that gives no chip UID has one only as
// long as its codeplug still reads the same (stillAnon)
function setBaseline(c, base, held = areaOf(c.image.bytes), baselines = S.baselines) {
	if (c.uid) baselines.set(c.uid, { base, held, seen: codeplugBytes(c.image) });
	else c.anon = { image: c.image, base };
	S.areaSource = base;
	S.areaHeld = held;
}

// A radio without a chip UID is taken for the one last read or written here when its codeplug reads the same
function stillAnon(c) {
	if (c.uid || !c.anon || !sameCodeplug(c.image, c.anon.image)) return;
	S.areaSource = c.anon.base;
	S.areaHeld = areaOf(c.anon.image.bytes);
}

// Whether a write of want replaces parts outside the settings area that were changed on the radio since it was last read
// or written here
function partsReplaced(c, want) {
	const seen = c.uid && S.baselines.get(c.uid)?.seen;
	if (!seen) return false;
	const [now, next] = [c.image, want].map(codeplugBytes);
	return now.some((x, i) => x !== seen[i] && x !== next[i]);
}

const vfosOf = ({ bytes }) => bytes.subarray(VFOS[0], VFOS[1]);
const sameIddbHeader = (a, b) => equal(...[a, b].map(({ bytes }) => bytes.subarray(IDDB_HEADER[0], IDDB_HEADER[1])));

// The codeplug of the radio on the line, without its ID database
const readCodeplug = (c, title, cache = null) => withProgress(t(title, { radio: c.radio.name }), async (bar, signal) => {
	const img = await c.transport.read({ iddb: false, signal, cache, progress: (n, total) => bar.set(n, total) });
	if (signal.aborted) throw new TransportError("stopped");	// at the last request, which looks no more
	return img;
});

// c.image as the radio is now: its menus, a pairing or another program can change it while the port stays open. The ID
// database isn't read: it stays known while its header reads the same
async function readAgain(c) {
	const was = c.image, now = await readCodeplug(c, "editor.comparing", was);
	c.dbKnown = c.dbKnown && !!was && sameIddbHeader(now, was);
	for (const [a, b] of c.dbKnown ? iddbRanges(was) : []) {
		now.ensure(b);
		now.bytes.set(was.bytes.subarray(a, b), a);
	}
	c.image = now;
	stillAnon(c);
}

// The ID database a read skipped, read now into the codeplug (the DMR ID Database tab's button)
function readSkippedIddb() {
	return exclusive(async () => {
		const c = S.conn;
		try {
			if (!c?.image || !S.iddbSkipped || S.iddbChanged) return;
			const [was, known] = [c.image, c.dbKnown];
			await onLine(c);
			// firmware that doesn't give its chip UID: the codeplug read again (with the fast protocol only the blocks that
			// changed move) and unchanged is the same radio
			if (!c.image && !c.uid && sameCodeplug(await readCodeplug(c, "editor.reading", was), was)) {
				c.image = was;
				c.dbKnown = known;
				stillAnon(c);
			}
			if (!c.image) return say(t("editor.iddb_read.swapped"), "warn");
			// the header from the radio, not from c.image: a write since the read left the model's erased header there
			const img = await withProgress(t("editor.reading_iddb", { radio: c.radio.name }), async (bar, signal) =>
				c.transport.readIddb(await c.transport.readIddbHeader({ signal }), { signal, cache: c.image,
					progress: (n, total) => bar.set(n, total) }));
			// the database's bytes into the codeplug being edited (its other edits kept), into the radio's as last read, into
			// its baseline and into what a write cut short was sending: reading it is no edit
			if (dbHeader(img.bytes)) {
				for (const [a, b] of iddbRanges(img)) {
					for (const dst of [S.model.base, c.image, S.areaSource, S.tried.get(c.uid)?.own].filter(Boolean)) {
						dst.ensure(b);
						dst.bytes.set(img.bytes.subarray(a, b), a);
					}
				}
			}
			S.model.iddb = dbHeader(S.model.base.bytes);
			c.dbKnown = true;
			keepRadioImage(c);
			S.iddbSkipped = null;
			S.iddbUnread = null;
			S.iddbOffer = null;
			diag.note("iddb read", { bytes: img.bytes.length });
			refresh();
			draftSoon();
		} catch (e) {
			await fail("read ID database", e);
		}
	});
}

async function readRadio() {
	const go = () => exclusive(async () => {
		try {
			const c = await connect();
			if (!c) return;
			await onLine(c);
			// the ID database can be megabytes: its header first, and a long read of it offered, not made. Then one read
			// (one progress bar) of the codeplug and, when wanted, the database
			// a database known from this session, or from an earlier one's image with the same header: only changed blocks move
			const head = await c.transport.readIddbHeader();
			const cached = (!!c.image && c.dbKnown) || (!!c.cache && equal(c.cache.bytes.subarray(IDDB_HEADER[0], IDDB_HEADER[1]),
				head.bytes.subarray(IDDB_HEADER[0], IDDB_HEADER[1])));
			const db = dbHeader(head.bytes);
			const dbBytes = c.transport.iddbBytes(head);
			const rate = c.rate || (c.cable ? 9000 : 30000);
			const seconds = cached ? 0 : Math.ceil(dbBytes / rate);
			const readDb = dbBytes > 0 && (seconds < IDDB_ASK || await askIddb(c, db, dbBytes, seconds));
			const t0 = performance.now(), moved = c.transport.moved;
			// the header just read serves as the cache for its own block on a first read
			const img = await withProgress(t("editor.reading", { radio: c.radio.name }), (bar, signal) =>
				c.transport.read({ iddb: readDb, signal, cache: c.image || c.cache || head, progress: (n, total) => bar.set(n, total) }));
			// how fast this radio and cable read, for the next estimate (a read from the cache says nothing): by the bytes
			// that crossed the link, not the progress, which also counts blank blocks the fast protocol skips. A read of a
			// few blocks is mostly round trips: too few to tell
			const took = c.transport.moved - moved;
			if (!c.image && took >= 65536) c.rate = took / Math.max(0.25, (performance.now() - t0) / 1000);
			diag.note("read done", { bytes: img.bytes.length, iddb: readDb, dbBytes, seconds });
			c.image = img.clone();
			c.dbKnown = !db || readDb;
			keepRadioImage(c);
			if (db && !readDb) {
				// the model without the database (its header erased): a write leaves the radio's as it is
				img.bytes.fill(0xFF, IDDB_HEADER[0], IDDB_HEADER[1]);
			}
			// a write cut short left no settings area: the radio's own, known only here, stay for the next write
			const cut = c.uid && S.tried.get(c.uid), mine = ownArea(c.image.bytes, cut?.held);
			load(decode(img), `${c.radio.id}-codeplug`, { fromRadio: true });
			setBaseline(c, encode(S.model), areaOf(mine));
			S.lastUid = c.uid;
			if (mine !== c.image.bytes) S.tried.set(c.uid, { own: S.areaSource, want: c.image, held: S.areaHeld });
			if (db && !readDb) [S.iddbUnread, S.iddbUnreadOn] = [S.model.base, c.uid];
			S.iddbSkipped = db && !readDb ? { count: db.count, bytes: dbBytes, seconds } : null;
			S.iddbOffer = S.iddbSkipped;
			if (S.iddbSkipped) refresh();
			say(t("editor.read_done", { radio: c.radio.name, channels: S.model.channels.length, contacts: S.model.contacts.length }), "ok");
			// the database's format against what this radio's firmware reads (iddb-compact.md 6)
			const fmt = S.model.iddb?.format;
			if (fmt === "C" && !c.transport.compact) {
				S.iddbChanged = true;
				S.iddbClean = null;
				say(t("editor.iddb.old_radio_reads_none"), "warn");
			} else if (fmt === "N" && c.transport.compact && convertDue(c.radio.id)) {
				confirmDialog(t("editor.iddb.upgrade", { radio: c.radio.name }), t("editor.iddb.convert"), upgradeIddb,
					{ onClose: () => offerUpdate(c) });
				return;
			}
			offerUpdate(c);
		} catch (e) {
			await fail("read codeplug", e);
		}
	});
	if (S.dirty) confirmDialog(t("editor.read_confirm"), t("editor.read"), go);
	else go();
}

// Features a newer release may add that change what the editor can do with the radio, with what each gains
const UPDATE_GAINS = ["CPS_FAST", "IDDB_COMPACT", "DMR_TRUNK", "P25", "P25_TRUNK", "NXDN", "YSF"];
let releaseList = null;

// After a read: a newer release for this radio (releases.json, updateFor), offered once per tab for each radio, running
// build and release
async function offerUpdate(c) {
	const v = c.transport.probe?.version || {};
	const gitTime = Number(v.git_time) || 0;
	if (!v.release && !gitTime) return;
	if (!releaseList) {
		try {
			releaseList = (await (await fetch(`${ROOT}data/releases.json`)).json()).releases || [];
		} catch {
			return;
		}
	}
	const rel = updateFor(releaseList, c.radio.id, v.release, gitTime);
	if (!rel) return;
	// a release by its name, any other build by its commit and that commit's date
	const running = v.release || t("editor.update.build", { git: v.git, date: fmtDate(new Date(gitTime * 1000), { dateStyle: "medium" }) });
	const key = `rfoundry-editor-update:${c.radio.id}:${v.release || v.git}:${rel.version}`;
	try {
		if (sessionStorage.getItem(key)) return;
		sessionStorage.setItem(key, "1");
	} catch { /* without storage the offer comes after every read */ }
	const has = String(c.transport.probe.features || "").split(",");
	const gains = UPDATE_GAINS.filter((f) => String(rel.features || "").split(",").includes(f) && !has.includes(f));
	diag.note("update offered", { running: v.release || v.git, release: rel.version, gains });
	const body = [h("p", {}, t("editor.update.text", { radio: c.radio.name, version: rel.version, running }))];
	if (gains.length) body.push(h("p", {}, t("editor.update.gains")), h("ul", {}, ...gains.map((f) => h("li", {}, t(`editor.update.gain.${f}`)))));
	dialog(t("editor.update.title"), body, t("editor.update.go"), async (close) => {
		// the flasher's tab needs the port: this one lets go of it (opened first, in the click, so no popup blocker stops it)
		window.open(`${HOME}flash/index.html#update`, "_blank", "noopener");
		close();
		if (S.conn === c) await dropConnection();
	}, () => {}, { cancel: t("editor.update.later") });
}

function writeRadio() {
	return exclusive(() => planWrite());
}

// Says in a dialog that the radio isn't the one the user was asked about before
const changedLine = (changed) => (changed ? [h("p", {}, t("editor.write_changed"))] : []);

function sameIddb(a, b) {
	const db = ({ bytes }) => (dbHeader(bytes) ? iddbRanges({ bytes }).map(([x, y]) => bytes.subarray(x, y)) : []);
	return sameValue(db(a), db(b));
}

// After a write to this radio that didn't finish, the keys it did write belong to the baseline and are no change made
// elsewhere: the radio holds them. The write sent want, which can hold the radio's own IDs where the codeplug has others
function settleBaseline(c, file) {
	const tried = c.uid && S.tried.get(c.uid);
	if (!tried) return;
	const held = settledBase(S.areaHeld ?? tried.held, tried.want.bytes, c.image.bytes);
	const base = S.areaSource ?? (decodeArea(file.bytes).state === "empty" ? CodeplugImage.blank() : null);
	if (!base) return void (S.areaHeld = held);
	const seen = S.baselines.get(c.uid)?.seen, [now, sent] = [c.image, sentOrErased(tried, c.image)].map(codeplugBytes);
	setBaseline(c, new CodeplugImage(settledBase(base.bytes, tried.own.bytes, c.image.bytes)), held);
	// what that write sent, or erased, wasn't changed on the radio; the rest is still to be said
	S.baselines.get(c.uid).seen = seen?.map((x, i) => (now[i] === sent[i] ? now[i] : x));
}

// What a write that didn't finish sent, with the sectors it was changing that now read erased as erased: its doing. A
// single 0xFF isn't: the radio deletes a contact by erasing its record
function sentOrErased({ want, over }, now) {
	const out = want.clone();
	for (const [s] of over === undefined ? [] : changes(want.bytes, over?.bytes ?? null, writeRanges())) {
		if (sectorErased(now, s)) out.bytes.fill(0xFF, s, s + 4096);
	}
	return out;
}

// Whether the radio, holding want after a write, keeps settings, systems or channel modes the codeplug (own) doesn't show.
// ids: the user chose to keep its unit IDs
function keepsUnseen(want, own, ids) {
	const [a, b] = [want, own].map((x) => decodeArea(x.bytes).entries);
	// a tag counts only while it is its channel's (channel-modes.md 2.3): the kinds below
	const system = (k) => inGroup(k) && !(k >= MODE_KEY.tag && k < MODE_KEY.tag + 0x400);
	if (KEYS.some((k) => getKey(a, k) !== getKey(b, k)) || RECORD_KEYS.some((k) => !sameRecord(getRecord(a, k), getRecord(b, k)))) return true;
	if (a.some((e) => system(e.key) && !sameValue(e.value, getValue(b, e.key)))) return true;
	const [x, y] = [want, own].map(decode);
	return x.channels.some((ch, i) => ch.kind !== y.channels[i]?.kind) || KINDS.some(({ id, module }) => module.settings &&
		!sameValue(x.modeSettings[id], ids && "unitId" in x.modeSettings[id] ? { ...y.modeSettings[id], unitId: x.modeSettings[id].unitId } : y.modeSettings[id]));
}

// What the radio's settings area keeps although the codeplug differs, said after a write or when there is none to make.
// area: what areaForWrite told
function keptNote(area, want, own, ids) {
	const key = area.blocked ? "editor.write_area_newer" : area.changed ? "editor.write_radio_changed" :
		keepsUnseen(want, own, ids) ? "editor.write_kept" : null;
	return key ? ` ${t(key)}` : "";
}

// changed: another radio is on the line than the one the user was asked about, and the new question says so
async function planWrite(changed = false) {
	const errors = problems().filter((p) => p.level === "error");
	if (errors.length) {
		say(t("editor.err.fix_first", { n: errors.length }), "bad");
		return show("problems");
	}
	let stage = "connect";
	try {
		const ran = features();
		const c = await connect();
		if (!c) return;
		stage = "check radio";
		await onLine(c);
		stage = "prepare radio";
		const ready = await ensureStorage(c, changed);
		if (ready === "changed") return await planWrite(true);
		if (!ready) return;
		c.radio = sizedRadio(c.transport);	// preparing can move the end of its room
		const target = c.transport.target(c.uid);
		if (changed || features() !== ran) refresh();
		stage = "encode codeplug";
		// own: the codeplug as planned, the baseline once it is written; file becomes what this radio gets
		const { model, baselines, tried } = S, own = encode(model), file = own.clone();
		stage = "read before write";
		await readAgain(c);
		if (S.model !== model) return await planWrite(changed);	// another codeplug was opened meanwhile
		settleBaseline(c, file);
		// the live VFOs the codeplug didn't change are the radio's: it was tuned since
		const tuned = !!S.areaSource && equal(vfosOf(own), vfosOf(S.areaSource));
		if (tuned) vfosOf(file).set(vfosOf(c.image));
		// the ID database goes when it was edited (an undone edit too), or when this radio's may differ: a file or draft
		// opened since, or another radio on the cable. The fast protocol then sends only its blocks that differ
		const undone = S.iddbUnread !== model.base && [S.areaSource, S.tried.get(c.uid)?.own].some((x) => x && !sameIddb(own, x));
		const iddb = S.iddbChanged || (!!dbHeader(file.bytes) && !c.dbKnown) || undone;
		const dbStays = !iddb && !dbHeader(file.bytes) && !!dbHeader(c.image.bytes) &&
			(!S.iddbSkipped || S.iddbUnreadOn !== c.uid || !S.areaSource);
		// a compact database to a radio that reads only format N goes as format N (iddb-compact.md 6)
		let older = null;
		if (iddb && dbHeader(file.bytes)?.format === "C" && !c.transport.compact) older = convertDb(file, "N", { end: c.transport.end });
		// a database past this radio's room (a file or draft made for a bigger radio, or built with no radio chosen) is
		// never sent: it is offered cut to fit, or removed
		if (iddb && !older && idDbEnd(file.bytes) > c.transport.end) return offerFit(c);
		stage = "merge settings";
		// the radio's own settings and the edits since its baseline (kv.js areaForWrite). An opened file or restored draft
		// has no baseline: it is a replacement, and one taken for it would drop unchanged channel tags and systems
		const area = areaForWrite(file.bytes, c.image.bytes, S.areaSource?.bytes ?? null, S.areaHeld, S.tried.get(c.uid)?.held);
		// what the radio had, for the next write if this one is cut short too
		const had = ownArea(areaOf(c.image.bytes), S.tried.get(c.uid)?.held), first = !S.areaSource;
		// the same codeplug with this radio's own name, ID and boot text kept, and what each would send
		// (compared byte for byte: two plans can send the same number of bytes. The second is planned only when there
		// is something to keep: each plan is a pass over every block's CRC)
		let kept = file;
		try {
			kept = keepIdentity(file, c.image);
		} catch (e) {
			// the file's settings area has no room for the radio's unit IDs: that stops only a write that keeps them
			if (!(e instanceof RangeError) || keepPref()) throw e;
		}
		stage = "plan write";
		const differs = identityDiffers(file, kept);
		const plans = { file: await c.transport.plan(file, c.image, { iddb, cache: c.cache }) };
		plans.kept = differs ? await c.transport.plan(kept, c.image, { iddb, cache: c.cache }) : plans.file;
		let keep = keepPref() && differs;
		const choice = () => (keep ? { want: kept, ...plans.kept } : { want: file, ...plans.file });
		diag.note("write plan", { bytes: choice().bytes, sectors: choice().plan.length, iddb, keep });
		if (S.model !== model || !unedited(own).all) return await planWrite(changed);	// opened or edited meanwhile
		const prepared = preparedText(c);
		c.prepared = false;
		// by the plan, not its bytes: a block written blank counts no bytes
		if (!choice().plan.length) {
			const holds = keep ? withUnitIds(own, kept) : own;
			setBaseline(c, holds);
			S.lastUid = c.uid;
			tried.delete(c.uid);
			if (iddb) {	// the radio's was compared, and is the one sent: as after a write
				const { want } = choice();
				for (const [a, b] of iddbRanges(want)) {
					c.image.ensure(b);
					c.image.bytes.set(want.bytes.subarray(a, b), a);
				}
				c.dbKnown = true;
				S.iddbChanged = false;
				S.iddbOffer = null;
				S.iddbClean = model.base;
				if (!D.other) keepDraft();
			}
			return say(prepared + t("editor.write_nothing", { radio: c.radio.name }) + keptNote(area, choice().want, holds, keep) +
				(area.left ? ` ${t("editor.write_left_out")}` : "") + (dbStays ? ` ${t("editor.write_iddb_stays")}` : ""), "ok");
		}
		const summary = h("p", {});
		const summarize = () => {
			const { bytes } = choice();
			const text = [t("editor.write_summary", { radio: c.radio.name, bytes: fmtNum(bytes), seconds: estimate(bytes, c.cable, choice().blocks) })];
			// no database in the file: its header goes erased, and the radio's database with it
			if (iddb) text.push(dbHeader(file.bytes) ? t(c.transport.fast ? "editor.write_iddb_fast" : "editor.write_iddb", { n: dbHeader(file.bytes).count }) : t("editor.write_iddb_erase"));
			if (dbStays) text.push(t("editor.write_iddb_stays"));
			if (area.replaced) text.push(t("editor.write_systems_replaced"));
			if (area.undone || (first && settingsLost(had, choice().want.bytes, !area.replaced))) text.push(t("editor.write_settings_replaced"));
			if (area.changed) text.push(t("editor.write_radio_changed"));
			if (partsReplaced(c, choice().want)) text.push(t("editor.write_parts_replaced"));
			if (area.left) text.push(t("editor.write_left_out"));
			if (area.blocked) text.push(t("editor.write_area_newer"));
			if (older) text.push(t("editor.write_iddb_older"));
			if (older?.dropped) text.push(t("editor.write_iddb_cut", { dropped: fmtNum(older.dropped) }));
			summary.textContent = text.join(" ");
		};
		summarize();
		const body = [...changedLine(changed), summary];
		if (!changed && c.uid && S.lastUid && c.uid !== S.lastUid) body.unshift(h("p", {}, t("editor.write_other_radio")));
		// offered only when the radio's identity differs from the file's: otherwise there's nothing to keep
		if (differs) {
			const g = decodeGeneral(c.image.bytes), none = t("editor.keep_identity_none");
			const box = h("input", { type: "checkbox", checked: keep, onchange: () => {
				keep = box.checked;
				keepPref(keep);
				summarize();
			} });
			body.push(h("label", {}, box, " ", t("editor.keep_identity")),
				h("p", { class: "small muted" }, t("editor.keep_identity_help", { name: g.radioName || none, id: g.dmrId || none })));
			const own = unitIds(c.image.bytes), files = unitIds(file.bytes);
			if ([own, files].some((x) => x.P25 || x.NXDN))
				body.push(h("p", { class: "small muted" }, t("editor.keep_identity_units", { p25: own.P25 || none, nxdn: own.NXDN || none })));
		}
		dialog(t("editor.write"), body, t("editor.write"), (close) => {
			close();
			if (S.model !== model) return writeRadio();	// another codeplug was opened behind the dialog
			writeChosen({ c, target, held: c.image, had, area, model, own, want: choice().want, tuned, keep, iddb, prepared, baselines, tried });
		});
	} catch (e) {
		if (stage === "merge settings" && e instanceof RangeError) return say(t("editor.write_area_full", { radio: S.conn.radio.name }), "bad");
		await fail(stage, e, preparedText(S.conn));
	}
}

// The ID database rewritten in format C for a radio that reads it, as one undoable change; Write to Radio sends it
function upgradeIddb() {
	let r = null;
	change(t("editor.iddb.convert"), () => {
		r = convertIddb(S.model, "C", iddbEnd(S.conn?.radio));
		return r ? undefined : false;
	});
	if (!r) return;
	S.iddbChanged = true;
	say(t("editor.iddb.converted", { n: r.count }), "ok");
}

// The ID database cut to the names this radio has room for, or removed when the editor can't read its records, as
// one undoable change; then the write starts again
function offerFit(c) {
	const db = S.model.iddb;
	const cut = db?.format === "N" || db?.format === "C";
	const label = t(cut ? "editor.iddb.fit" : "editor.rid.remove_db");
	confirmDialog(t("editor.iddb.too_big", { n: fmtNum(db?.count ?? 0), radio: c.radio.name }), label, () => {
		let r = null;
		change(label, () => {
			if (cut) r = fitIddb(S.model, c.transport.end);
			else eraseIddb(S.model);
		});
		S.iddbChanged = true;
		if (r) say(t("editor.iddb.fitted", { n: fmtNum(r.count), dropped: fmtNum(r.dropped) }), "warn");
		writeRadio();
	});
}

// Whether the last write kept the radio's own identity: remembered in this browser for the next radio
function keepPref(v) {
	const k = "rfoundry-editor-keep-identity";
	try {
		if (v === undefined) return localStorage.getItem(k) === "1";
		localStorage.setItem(k, v ? "1" : "0");
	} catch {
		// private mode: not remembered
	}
	return !!v;
}

// The codeplug with the radio's unit IDs, which a write that kept them left there (kept)
function withUnitIds(own, kept) {
	const out = own.clone();
	keepUnitIds(out.bytes, kept.bytes);
	return out;
}

// Whether the codeplug being edited is still as it was when own was encoded
function unedited(own) {
	try {
		const now = encode(S.model);
		return { all: equal(now.bytes, own.bytes), iddb: sameIddb(now, own) };
	} catch {
		return { all: false, iddb: false };	// edited into one that can't be encoded yet
	}
}

// The write the user agreed to, only to the radio it was planned for: any doubt and nothing is sent
function writeChosen({ c, target, held, had, area, model, own, want, tuned, keep, iddb, prepared, baselines, tried }) {
	return exclusive(async () => {
		let step = "check radio", before, known = null;
		try {
			const [base, baseHeld] = [S.areaSource, S.areaHeld];
			await onLine(c);
			const now = sameValue(c.transport.target(c.uid), target) && await readCodeplug(c, "editor.comparing", held);
			if (!now || !sameCodeplug(now, held) || !sameIddbHeader(now, held)) {
				diag.note("another radio, or another codeplug on it, than the write was planned for: asking again");
				return await planWrite(true);
			}
			if (S.model !== model || !unedited(own).all) return await planWrite();	// opened or edited since the dialog
			for (const x of tuned ? [held, want] : [held]) vfosOf(x).set(vfosOf(now));	// tuned since the plan
			c.image = held;
			// the CPS rewrites the whole codeplug with a database; the fast protocol checks every block's CRC itself
			const over = iddb && !c.transport.fast ? null : held;
			before = tried.get(c.uid);
			if (c.uid) tried.set(c.uid, { own, want, held: had, over });
			else [S.areaSource, S.areaHeld] = [base, baseHeld];
			const sent = S.model.base;
			// from here the radio's own database may be gone: an undo can't promise it any more
			if (iddb) {
				known = [S.iddbOffer, S.iddbClean];
				S.iddbOffer = S.iddbClean = null;
			}
			step = "write codeplug";
			const res = await withProgress(t("editor.writing", { radio: c.radio.name }), async (bar, signal) => {
				const r = await c.transport.write(want, over, { iddb, signal, cache: c.cache, target, held, progress: (n, total) => bar.set(n, total, t("editor.progress.write")) });
				step = "verify codeplug";
				await c.transport.verify(want, r.plan, { progress: (n, total) => bar.set(n, total, t("editor.progress.verify")) });
				step = "finish write";
				await c.transport.finish();
				return r;
			});
			diag.note("write done", { bytes: res.bytes, sectors: res.sectors });
			// the radio's bytes now: what it had, with only what was sent changed
			c.image = held.clone();
			for (const [a, b] of [...writeRanges(), ...(iddb ? iddbRanges(want) : [])]) {
				c.image.ensure(b);
				c.image.bytes.set(want.bytes.subarray(a, b), a);
			}
			const holds = keep ? withUnitIds(own, want) : own;
			const same = unedited(own);
			// another codeplug may have been opened after Stop: this write says nothing about that one
			if (S.model === model) {
				if (iddb) {
					c.dbKnown = true;
					S.iddbClean = sent;
				}
				setBaseline(c, holds, areaOf(c.image.bytes), baselines);
				S.lastUid = c.uid;
				tried.delete(c.uid);
				if (same.iddb) S.iddbChanged = false;
				if (same.all) S.dirty = false;
				// at once: a draft that still says the ID database was removed would erase it again
				if (!S.dirty) draftSafe();
				else if (!D.other) keepDraft();
			}
			keepRadioImage(c);
			refresh();
			const since = !same.all;	// not S.dirty: an edit saved as a file isn't on the radio either
			say(prepared + t("editor.write_done", { radio: c.radio.name, bytes: fmtNum(res.bytes) }) + keptNote(area, want, holds, keep) +
				(since ? ` ${t("editor.write_since")}` : ""), since ? "warn" : "ok");
		} catch (e) {
			// nothing was sent: what an earlier write left is all there is
			if (e?.sent === false && known && S.model === model) [S.iddbOffer, S.iddbClean] = known;
			if (e?.sent === false && c.uid) before ? tried.set(c.uid, before) : tried.delete(c.uid);
			await fail(step, e, prepared);
		}
	});
}

async function dropConnection() {
	if (!S.conn) return;
	S.lastRadioImage = S.conn.image || S.lastRadioImage;	// a bug report can still offer it
	await S.conn.transport.close();
	S.conn = null;
	refresh();
}

// --- Undo ---

// The ID database's state after an undo or redo, which put back the image it is in (undo.js); was: the image before
function iddbRestored(was) {
	const { base } = S.model;
	S.model.iddb = dbHeader(base.bytes);	// a skipped database read since went into this same image
	if (base === was) return;
	S.iddbSkipped = base === S.iddbUnread ? S.iddbOffer : null;
	S.iddbChanged = base !== S.iddbUnread && base !== S.iddbClean;
}

function undo() {
	const was = S.model.base;
	if (S.history.undo(S.model) !== null) {
		iddbRestored(was);
		S.dirty = true;
		refresh();
		draftSoon();
	}
}

function redo() {
	const was = S.model.base;
	if (S.history.redo(S.model) !== null) {
		iddbRestored(was);
		S.dirty = true;
		refresh();
		draftSoon();
	}
}

document.addEventListener("keydown", (e) => {
	if (!(e.ctrlKey || e.metaKey) || e.target.closest("input, select, textarea, dialog")) return;
	const k = e.key.toLowerCase();
	if (k === "z" && !e.shiftKey) {
		e.preventDefault();
		undo();
	} else if ((k === "z" && e.shiftKey) || k === "y") {
		e.preventDefault();
		redo();
	}
});

// --- Dialogs ---

function dialog(title, body, okLabel, onOk, onClose = () => {}, { cancel = t("editor.cancel"), primary = true } = {}) {
	const d = h("dialog", { class: "confirm editor-dialog", "aria-label": title });
	const close = () => d.close();
	const acts = h("div", { class: "confirm-actions" }, button(cancel, close));
	if (okLabel) acts.append(button(okLabel, () => onOk(close), { primary }));
	d.append(h("h2", {}, title), ...body, acts);
	d.addEventListener("close", () => {
		d.remove();
		onClose();
	});
	document.body.append(d);
	d.showModal();
	return d;
}

function confirmDialog(text, okLabel, onOk, { onClose = () => {}, ...opts } = {}) {
	return dialog(okLabel, [h("p", {}, text)], okLabel, (close) => {
		close();
		onOk();
	}, onClose, opts);
}

// --- What other modules (CSV, YAML, contacts) get from the page ---

function api() {
	return {
		get model() { return S.model; },
		t, h, button, notice, say, change, load, refresh, download, dialog, confirmDialog,
		get fileName() { return S.fileName; },
		get tab() { return S.tab; },
		show,
		get radio() { return S.conn?.radio || null; },
		// whether the connected radio reads a format C ID database; null without a radio
		get compact() { return S.conn ? S.conn.transport.compact : null; },
		upgradeIddb,
		get radios() { return S.radios; },
		root: ROOT,
		markIddb() {
			S.iddbChanged = true;
			S.iddbSkipped = null;
		},
		// the radio's ID database when a read skipped it ({count, bytes, seconds}), and reading it now
		get iddbSkipped() { return S.iddbSkipped; },
		readSkippedIddb,
		encode: () => encode(S.model),
		decode, numberAll,
	};
}

// --- Start ---

// What a bug report says about the editor: no names, callsigns or IDs (automatic error reports carry it too)
function reportContext() {
	const c = S.conn, m = S.model;
	return {
		sim: S.sim,
		radio: c ? { id: c.radio?.id, board: c.probe?.board, git: c.probe?.git, features: c.probe?.features, codec: c.probe?.codec, cable: c.cable, storage: c.storage?.region } : null,
		codeplug: m ? { channels: m.channels.length, zones: m.zones.length, contacts: m.contacts.length, iddb: m.iddb?.count || 0,
			dirty: S.dirty, iddbChanged: S.iddbChanged, errors: problems().filter((p) => p.level === "error").length } : null,
		tab: S.tab,
	};
}

// What the user may add to a report: the codeplug being edited and the one last read from the radio
function reportCodeplug(image) {
	const copy = image.clone();
	withoutSecrets(copy.bytes);
	dropUnreadable(copy.bytes);
	return saveBytes(copy);
}

// What a report sent from Report a Problem says about the editor (problemreport.js reportBody)
function reportMeta() {
	const last = diag.lastError();
	return {
		tool: "editor", board: S.conn?.radio?.id || "", task: "codeplug", step: last?.stage || S.tab || "",
		result: last ? "failed" : "problem", error: last ? diag.scrub(`${last.stage}: ${last.message}`) : undefined,
	};
}

function reportFiles() {
	const out = [];
	if (S.model) out.push({ name: "codeplug-edited.bin", label: t("report.attach_codeplug"), data: () => reportCodeplug(encode(S.model)) });
	const radio = S.conn?.image || S.lastRadioImage;
	if (radio) out.push({ name: "codeplug-radio.bin", label: t("report.attach_radio"), data: () => reportCodeplug(radio) });
	return out;
}

async function start() {
	initReporting({ tool: "editor", context: reportContext, attachments: reportFiles,
		backend: { api: API, meta: reportMeta, lead: "report.text_backend_editor", practice: () => S.sim } });
	root.replaceChildren(h("div", { class: "ed-head" }, toolbar, status), draftNote, messages, tabs, view);
	try {
		const r = await fetch(`${ROOT}data/radios.json`);
		S.radios = (await r.json()).radios || [];
	} catch {
		S.radios = [];
	}
	const draft = await loadDraft();
	if (draft?.bytes) {
		load(decode(imageFrom(draft.bytes)), draft.name || "codeplug");
		S.dirty = !!draft.dirty;
		D.id = draft.id;
		D.work = draft.id?.split(" ")[0] ?? D.work;
		if (draft.iddbChanged) {
			S.iddbChanged = true;
			S.iddbClean = null;	// no image this tab knows is the radio's
		}
		refresh();
		say(t("editor.draft_restored", { time: fmtDate(new Date(draft.at), { dateStyle: "medium", timeStyle: "short" }) }), "info");
	} else load(empty(), "codeplug");
	// nothing of this tab's to keep yet: a copy of the draft put back would take the place of another tab's newer one
	clearTimeout(D.timer);
	Object.assign(D, { timer: null, pending: false, n: 0 });
	if (!serialSupported() && !S.sim) say(t("editor.no_serial"), "info");
	if (S.sim) say(t("editor.sim"), "info");
}

start();

export { S, refLabel };
