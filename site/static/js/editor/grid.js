// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// The codeplug editor's table: one row per record, cells shown as text and edited in place (double-click, Enter or
// typing on a focused cell), sorting by a column, a filter, row selection for bulk edits, and keyboard movement
// between cells. Only the cell being edited holds an input, so a table of 1024 channels stays light.

import { h } from "../flasher/dom.js";
import { combo, comboValue } from "./combo.js";

// The row's edit button icon: a pencil drawn in the text color, so it follows the theme.
const SVG = "http://www.w3.org/2000/svg";
function pencil() {
	const svg = document.createElementNS(SVG, "svg");
	svg.setAttribute("viewBox", "0 0 16 16");
	svg.setAttribute("aria-hidden", "true");
	svg.setAttribute("class", "pencil");
	const path = document.createElementNS(SVG, "path");
	path.setAttribute("d", "M11.5 1.5l3 3L5 14H2v-3l9.5-9.5zM10 3l3 3");
	path.setAttribute("fill", "none");
	path.setAttribute("stroke", "currentColor");
	path.setAttribute("stroke-width", "1.4");
	path.setAttribute("stroke-linejoin", "round");
	svg.append(path);
	return svg;
}

// A column: {key, label, type: "text" | "number" | "select" | "bool", get(row), set(row, value) -> error string or
// undefined, format(value), options(row) -> [[value, label]], width, readOnly}
export class Grid {
	constructor({ columns, rows, onChange, onSelect, onOpen, t, empty = "", label = null }) {
		Object.assign(this, { columns, rows, onChange, onSelect, onOpen, t, empty });
		this.filter = "";
		this.sort = null;	// {key, dir}
		this.selected = new Set();
		this.focus = { row: 0, col: 0 };
		this.at = null;	// the row last gone to, as its record: sorting, filtering and edits move it
		this.el = h("div", { class: "grid-wrap" });
		this.table = h("table", { class: "grid", role: "grid", "aria-label": label });
		this.el.append(this.table);
		this.table.addEventListener("keydown", (e) => this.key(e));
		this.table.addEventListener("click", (e) => {
			const td = e.target.closest("td.grid-open");
			if (td) this.goTo(this.view[Number(td.parentNode.dataset.i)]);
		});
		this.table.addEventListener("focusin", (e) => {
			const td = e.target.closest("td[data-col]");
			if (td && !this.refusing) this.goTo(this.view[Number(td.parentNode.dataset.i)]);
		});
		this.table.addEventListener("dblclick", (e) => {
			const td = e.target.closest("td[data-col]");
			if (td) this.edit(td);
		});
		this.table.addEventListener("click", (e) => {
			const td = e.target.closest("td[data-col]");
			if (td && !td.querySelector("input, select")) this.moveTo(Number(td.parentNode.dataset.i), Number(td.dataset.col));
		});
		this.render();
	}

	setRows(rows) {
		this.rows = rows;
		for (const r of [...this.selected]) if (!rows.includes(r)) this.selected.delete(r);
		this.render();
	}

	shown() {
		let list = this.rows;
		if (this.filter) {
			const f = this.filter.toLowerCase();
			list = list.filter((r) => this.columns.some((c) => this.text(c, r).toLowerCase().includes(f)));
		}
		if (this.sort) {
			const c = this.columns.find((x) => x.key === this.sort.key);
			const val = (r) => {
				const v = c.sortValue ? c.sortValue(r) : c.get(r);
				return typeof v === "number" ? v : this.text(c, r).toLowerCase();
			};
			list = [...list].sort((a, b) => {
				const x = val(a), y = val(b);
				return (x < y ? -1 : x > y ? 1 : 0) * this.sort.dir;
			});
		}
		return list;
	}

	// The name of a control of row r, for a screen reader: every row has the same ones
	named(what, r) {
		return `${what}: ${r.name}`;
	}

	// always a string: a column's format may hand back the value itself (a record number), and the filter and sort
	// compare text
	text(c, r) {
		const v = c.get(r);
		if (c.format) return String(c.format(v, r) ?? "");
		if (c.type === "bool") return v ? "✓" : "";
		if (c.type === "select") {
			const o = c.options(r).find(([k]) => k === v);
			return o ? o[1] : String(v ?? "");
		}
		return v == null ? "" : String(v);
	}

	render() {
		this.view = this.shown();
		const at = this.view.indexOf(this.at);
		if (at >= 0) this.focus.row = at;
		if (this.refill()) return;
		const all = h("input", {
			type: "checkbox", "aria-label": this.t("editor.grid.select_all"),
			onchange: (e) => {
				for (const r of this.view) e.target.checked ? this.selected.add(r) : this.selected.delete(r);
				this.render();
				this.onSelect?.(this.selection());
			},
		});
		all.checked = this.view.length > 0 && this.view.every((r) => this.selected.has(r));
		const head = h("tr", {}, h("th", { class: "grid-check" }, all), this.onOpen ? h("th", { class: "grid-open" }) : null, ...this.columns.map((c) => {
			const dir = this.sort?.key === c.key ? (this.sort.dir > 0 ? "ascending" : "descending") : "none";
			return h("th", { scope: "col", "aria-sort": dir, style: c.width ? `width:${c.width}` : null },
				h("button", { type: "button", class: "grid-sort", onclick: () => this.sortBy(c.key) }, c.label));
		}));
		const body = h("tbody"), rows = [];
		this.view.forEach((r, i) => {
			const check = h("input", {
				type: "checkbox", "aria-label": this.named(this.t("editor.grid.select_row"), r),
				onchange: (e) => {
					e.target.checked ? this.selected.add(r) : this.selected.delete(r);
					tr.classList.toggle("selected", e.target.checked);
					this.onSelect?.(this.selection());
				},
			});
			check.checked = this.selected.has(r);
			const tr = h("tr", { "data-i": i, class: this.selected.has(r) ? "selected" : "" }, h("td", { class: "grid-check" }, check));
			const open = this.onOpen ? h("button", { type: "button", class: "btn-quiet", "aria-label": this.named(this.t("editor.grid.open"), r), title: this.t("editor.grid.open"), onclick: () => this.onOpen(r) }, pencil()) : null;
			if (open) tr.append(h("td", { class: "grid-open" }, open));
			this.columns.forEach((c, j) => {
				tr.append(h("td", { "data-col": j, tabindex: -1, class: this.cellClass(c, r), title: c.title ? c.title(r) : null }, this.text(c, r)));
			});
			body.append(tr);
			rows.push({ tr, check, open });
		});
		const cols = this.columns.length + 1 + (this.onOpen ? 1 : 0);
		if (!this.view.length) body.append(h("tr", {}, h("td", { colspan: cols, class: "muted grid-empty" }, this.rows.length ? this.t("editor.grid.no_match") : this.empty)));
		this.table.replaceChildren(h("thead", {}, head), body);
		this.drawn = { view: [...this.view], all, heads: head.querySelectorAll("th[aria-sort]"), rows };
		(this.cell(this.focus.row, this.focus.col) ?? this.cell(0, 0))?.setAttribute("tabindex", "0");
	}

	cellClass(c, r) {
		// locked for this row only (another mode's field, a system's frequencies): grayed as not applying
		const na = typeof c.readOnly === "function" && c.readOnly(r);
		return [c.type === "bool" ? "c-bool" : "", c.type === "number" || c.numeric ? "c-num" : "", this.locked(c, r) ? "c-ro" : "", na ? "c-na" : ""].join(" ").trim();
	}

	// The rows already drawn, still in their order, brought up to date in place; false when rows came, went or moved. An
	// edit is committed as its cell is left: a table drawn anew then would lose the cell or button being gone to
	refill() {
		const d = this.drawn, v = this.view;
		if (!v.length || d?.view.length !== v.length || !v.every((r, i) => r === d.view[i])) return false;
		d.all.checked = v.every((r) => this.selected.has(r));
		this.columns.forEach((c, j) => d.heads[j].setAttribute("aria-sort", this.sort?.key !== c.key ? "none" : this.sort.dir > 0 ? "ascending" : "descending"));
		v.forEach((r, i) => {
			const { tr, check, open } = d.rows[i];
			check.setAttribute("aria-label", this.named(this.t("editor.grid.select_row"), r));
			open?.setAttribute("aria-label", this.named(this.t("editor.grid.open"), r));
			check.checked = this.selected.has(r);
			tr.classList.toggle("selected", check.checked);
			for (const td of tr.querySelectorAll("td[data-col]")) {
				const c = this.columns[Number(td.dataset.col)], cls = this.cellClass(c, r), text = this.text(c, r);
				// (a cell being edited has a class more)
				if (td.className === cls && td.textContent === text) continue;
				td.className = cls;
				td.replaceChildren(text);
				if (c.title) td.setAttribute("title", c.title(r));
			}
		});
		return true;
	}

	sortBy(key) {
		this.sort = this.sort?.key === key ? (this.sort.dir > 0 ? { key, dir: -1 } : null) : { key, dir: 1 };
		this.render();
	}

	setFilter(text) {
		this.filter = text;
		this.render();
	}

	// The checked rows that show: one the filter hides stays checked, and no action applies to it
	selection() {
		const shown = new Set(this.view);
		return this.rows.filter((r) => this.selected.has(r) && shown.has(r));
	}

	// The rows an action applies to: the selection, or the row last gone to while it shows
	targets() {
		const s = this.selection();
		if (s.length) return s;
		return this.view.includes(this.at) ? [this.at] : [];
	}

	// Tab goes to that row too, or the way back to the buttons would lead through another one
	goTo(r) {
		const none = !this.targets().length, i = this.view.indexOf(r);
		this.at = r ?? null;
		if (i >= 0) {
			this.focus.row = i;
			this.table.querySelector('td[tabindex="0"]')?.setAttribute("tabindex", "-1");
			this.cell(i, this.focus.col)?.setAttribute("tabindex", "0");
		}
		if (none && r) this.onSelect?.(this.selection());
	}

	// readOnly: a column's, or per row (a function)
	locked(c, r) {
		return typeof c.readOnly === "function" ? c.readOnly(r) : !!c.readOnly;
	}

	cell(i, j) {
		return this.table.querySelector(`tr[data-i="${i}"] td[data-col="${j}"]`);
	}

	moveTo(i, j) {
		i = Math.max(0, Math.min(this.view.length - 1, i));
		j = Math.max(0, Math.min(this.columns.length - 1, j));
		this.focus = { row: i, col: j };
		this.goTo(this.view[i]);
		this.cell(i, j)?.focus();
	}

	focusRow(row) {
		const i = this.view.indexOf(row);
		if (i >= 0) this.moveTo(i, 0);
	}

	// After an edit of row r, until then the i-th: move cells on from it, wherever the edit put it. When the filter hides
	// it now, that is from its old place, or nowhere without a move: no other row was gone to
	moveFrom(r, i, j, move) {
		const now = this.view?.indexOf(r) ?? -1;
		if (now >= 0 || move) this.moveTo((now < 0 ? i : now) + (move?.[0] ?? 0), j + (move?.[1] ?? 0));
	}

	// After an edit whose cell was left for something else, with drawn the rows before it. Drawn anew, the row being
	// clicked is gone and the click with it: no row is the one gone to, least of all the edited one
	leftFor(drawn) {
		if (this.drawn === drawn) return;
		this.at = null;
		this.onSelect?.(this.selection());
	}

	key(e) {
		if (e.target.closest("input, select")) return;
		const td = e.target.closest("td[data-col]");
		if (!td) return;
		const i = Number(td.parentNode.dataset.i), j = Number(td.dataset.col);
		const moves = { ArrowUp: [-1, 0], ArrowDown: [1, 0], ArrowLeft: [0, -1], ArrowRight: [0, 1], PageUp: [-15, 0], PageDown: [15, 0] };
		if (moves[e.key]) {
			e.preventDefault();
			this.moveTo(i + moves[e.key][0], j + moves[e.key][1]);
		} else if (e.key === "Enter" || e.key === "F2") {
			e.preventDefault();
			this.edit(td);
		} else if (e.key === " " && this.columns[j].type === "bool" && !this.locked(this.columns[j], this.view[i])) {
			e.preventDefault();
			const r = this.view[i];
			this.commit(r, this.columns[j], !this.columns[j].get(r));
			this.moveFrom(r, i, j);
		} else if (e.key.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey && this.columns[j].type !== "bool") {
			this.edit(td, e.key);
			// a list opened has the focus now, and looks the letter up itself
			if (this.columns[j].type !== "select" || !td.classList.contains("editing")) e.preventDefault();
		}
	}

	// Whether the cell being edited has the focus: not once the user is on the way to something else, which keeps it
	editing() {
		return !!globalThis.document?.activeElement?.closest("td.editing");
	}

	edit(td, typed = null) {
		const j = Number(td.dataset.col), i = Number(td.parentNode.dataset.i);
		const c = this.columns[j], r = this.view[i];
		if (!c || !r || this.locked(c, r)) return;
		this.goTo(r);
		if (c.type === "bool") {
			this.commit(r, c, !c.get(r));
			this.moveFrom(r, i, j);
			return;
		}
		let input;
		if (c.type === "select") {
			// options by position: a value can be a record, which has no text form
			const opts = c.options(r);
			input = h("select", {}, ...opts.map(([, label], k) => h("option", { value: String(k) }, label)));
			input.selectedIndex = Math.max(0, opts.findIndex(([v]) => v === c.get(r)));
			input._opts = opts;
		} else {
			input = h("input", { type: "text", value: typed ?? (c.editValue ? c.editValue(c.get(r), r) : this.text(c, r)), spellcheck: "false" });
		}
		input.setAttribute("aria-label", this.named(c.label, r));
		td.replaceChildren(input);
		td.classList.add("editing");
		// a long list of usual values (the tones): a searchable list, any other valid value still taken
		const spec = c.combo?.(r);
		if (spec) {
			input.value = c.editValue ? c.editValue(c.get(r), r) : this.text(c, r);
			const { ts } = combo(input, spec, { floating: true, typed });
			if (ts) return this.editCombo(td, i, j, r, c, ts, spec);
			if (typed !== null) input.value = typed;
		}
		input.focus();
		// a value from the attribute leaves the caret at 0 (Chromium), before the key that started the edit: the next
		// key would land ahead of it ("461" became "614")
		// (a select has neither)
		if (typed === null) input.select?.();
		else input.setSelectionRange?.(typed.length, typed.length);
		let done = false;
		const finish = (save, move = null) => {
			if (done) return;
			done = true;
			const left = !move && !this.editing(), drawn = this.drawn;
			if (save) {
				let v = input.value;
				if (c.type === "select") v = input._opts[input.selectedIndex]?.[0];
				const err = this.commit(r, c, v);
				if (err) {
					done = false;
					input.setAttribute("aria-invalid", "true");
					input.setCustomValidity?.(err);
					// takes the focus back to this cell (Chromium), not the user to this row
					this.refusing = true;
					input.reportValidity?.();
					this.refusing = false;
					input.title = err;
					return;
				}
			}
			this.render();
			left ? this.leftFor(drawn) : this.moveFrom(r, i, j, move);
		};
		let keyed = typed !== null;	// the list's choice was last moved by a key
		input.addEventListener("keydown", (e) => {
			keyed = true;
			if (e.key === "Enter") {
				e.preventDefault();
				finish(true, [e.shiftKey ? -1 : 1, 0]);
			} else if (e.key === "Escape") {
				e.preventDefault();
				finish(false);
			} else if (e.key === "Tab") {
				e.preventDefault();
				finish(true, [0, e.shiftKey ? -1 : 1]);
			}
		});
		for (const used of ["mousedown", "keydown", "input"]) input.addEventListener(used, () => done || this.goTo(r));
		input.addEventListener("input", () => {
			input.setAttribute("aria-invalid", "false");
			input.setCustomValidity?.("");
		});
		input.addEventListener("blur", () => finish(true));
		// a closed list gives a change for every arrow key and letter: those wait for Enter, Tab or leaving the cell
		if (c.type === "select") {
			input.addEventListener("mousedown", () => { keyed = false; });
			input.addEventListener("change", () => { if (!keyed) finish(true); });
		}
	}

	// A cell edited through a searchable list (combo.js): Enter and Tab take the highlighted row (or the valid text typed)
	// and move on as in a plain cell, Escape leaves the cell as it was, a click on a row takes it, and leaving the cell
	// takes what is typed or selected. The list lives in <body>, so it follows the table when the table scrolls.
	editCombo(td, i, j, r, c, ts, spec) {
		const wrap = td.closest(".grid-wrap");
		const follow = () => ts.positionDropdown();
		wrap?.addEventListener("scroll", follow);
		let done = false;
		const finish = (save, move, v) => {
			if (done) return;
			if (save && v == null) return;	// typed text that isn't a valid value: keep editing (the list says so)
			const left = !move && !this.editing(), drawn = this.drawn;
			// done before the commit: it redraws the table, which takes the list's input away, and that blur comes back
			// here at once with the old value
			done = true;
			if (save) {
				const err = this.commit(r, c, v);
				if (err) {
					done = false;
					ts.control_input.title = err;
					return;
				}
			}
			wrap?.removeEventListener("scroll", follow);
			ts.close();
			// destroyed after its own handlers return: they still use it
			setTimeout(() => ts.destroy());
			this.render();
			left ? this.leftFor(drawn) : this.moveFrom(r, i, j, move);
		};
		ts.wrapper.addEventListener("keydown", (e) => {
			if (e.key === "Escape") {
				e.preventDefault();
				e.stopPropagation();
				finish(false);
			} else if (e.key === "Enter" || e.key === "Tab") {
				e.preventDefault();
				e.stopPropagation();
				const move = e.key === "Enter" ? [e.shiftKey ? -1 : 1, 0] : [0, e.shiftKey ? -1 : 1];
				finish(true, move, comboValue(ts, spec));
			}
		}, true);
		ts.on("item_add", () => finish(true, null, ts.getValue()));
		// leaving the cell: combo() has already taken a valid typed value as the item (that finished the edit). Text
		// that isn't a valid value leaves the cell as it was: an edit started by typing has no item, so getValue()
		// would be the empty value and clear the cell. A valid value not yet taken (the window lost focus) is saved
		ts.on("blur", () => {
			const text = ts.textOnBlur;
			const v = text ? spec.accept(text) : ts.getValue();
			if (v == null) finish(false);
			else finish(true, null, v);
		});
		ts.focus();
		ts.open();
	}

	commit(row, c, value) {
		const err = this.onChange(row, c, value);
		return err || null;
	}
}
