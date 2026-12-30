#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""A copy of the Codeplug Editor's part of RadioFoundry with nothing in it about AnyTone radios or another maker's .rdt
files, for a clean-room author who writes a new file reader.

  anytone-rdt-d578uv-reader-export.py REPOSITORY OUT      writes OUT/tree/ and OUT/removed.md from the commit below; OUT/tree must not exist
  anytone-rdt-d578uv-reader-export.py --check OUT         checks OUT/tree/ again for the words

Only the files in FILES are taken. A cut line becomes an empty line or a replacement, so every line keeps its number and a
patch made on the tree applies to the repository. Make it with `git diff -U1`: next to a cut line, more context wouldn't
match. This script and removed.md give line numbers only, never what was there.
Python standard library and git.
"""

import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile

COMMIT = "2483f4d95751021bd58f127d80553638598faade"


def names(folder, text):
	return [folder + n for n in text.split()]


# ---- The allow-list

FILES = [
	*names("", "AGENTS.md LICENSE LICENSES/MIT.txt LICENSES/Apache-2.0.txt"),
	*names("docs/", "CLEANROOM.md dev/doc-style.md dev/codeplug-editor.md user/04-programming.md examples/ham-p25-trunked.yaml "
		"examples/ham-tier3.yaml"),
	*names("docs/spec/", "open-firmware-cps.md codeplug-native.md codeplug-settings.md channel-modes.md codeplug-g77.md"),
	*names("site/", "package.json i18n/en.json i18n/es.json i18n/it.json i18n/zh.json static/css/site.css static/css/tokens.css "
		"templates/base.html templates/codeplug.html templates/partials/load_state.html"),
	*names("site/static/vendor/tom-select/", "README.md tom-select.complete.min.js tom-select.default.css"),
	*names("site/static/js/", "diag.js i18n.js problemreport.js report.js"),
	*names("site/static/js/codeplug/", "channelmodes.js chirp.js chirp_img.js csv.js detect.js fakecps.js fastlink.js fields.js "
		"g77.js iddb.js image.js kv.js mode_aes.js mode_nxdn.js mode_p25.js mode_t3.js mode_ysf.js modebytes.js model.js modes.js "
		"open.js qdmr.js qdmrmodes.js records.js registry.js stock_baofeng.js transport.js unused.js yaml.js sources/index.js "
		"sources/output.js sources/radioid.js sources/regions.js"),
	*names("site/static/js/editor/", "app.js chirppart.js combo.js contactspart.js csvpart.js extensions.js files.js grid.js "
		"modefields.js modesview.js parts.js qdmrpart.js undo.js views.js"),
	*names("site/static/js/flasher/", "adapter.js backup.js bytes.js crash.js dom.js link.js lz4.js netmode.js readers.js "
		"usbserial.js version.js zip.js"),
	*names("site/tests/", "chirp.test.mjs codeplug-detect.test.mjs codeplug.test.mjs codeplugfiles.test.mjs csv.test.mjs "
		"editor-aprs.test.mjs editor-area.test.mjs editor-form.test.mjs editor-grid.test.mjs editor-state-keys.test.mjs "
		"editor-state-open.test.mjs editor.test.mjs editorpage.mjs g77.test.mjs kv.test.mjs modes.test.mjs qdmr.test.mjs "
		"sources.test.mjs stock_baofeng.test.mjs"),
	# the simulated radio of the tests (cpsSim): the firmware's own codeplug code, built for the PC
	*names("core/", "app/task_stack.h config.h p25/p25.h"),
	*names("core/codeplug/", "codeplug.c codeplug.h codeplug_kv.c codeplug_kv.h codeplug_modes.h codeplug_tag.c codeplug_tag.h "
		"dmr_iddb.c dmr_iddb.h"),
	*names("core/cps/", "cps_fast.c cps_fast.h cps_lz4.c cps_lz4.h cps_openfw.c cps_openfw.h"),
	*names("core/debuglink/", "debuglink.h debuglink_iddb.c debuglink_proto.h dl_fmt.h dl_frame.c dl_frame.h"),
	*names("core/radio/", "radio.h radio_air.h radio_nxdn.h radio_p25.h radio_ysf.h"),
	*names("core/", "settings/settings.c settings/settings.h storage/storage.c storage/storage.h"),
	*names("hal/", "board.h hal_afsk.h hal_air.h hal_audio.h hal_audio_tap.h hal_baseband.h hal_bcast.h hal_bt.h hal_cps.h "
		"hal_display.h hal_dmr_modem.h hal_flash.h hal_fota.h hal_gps.h hal_hwopt.h hal_input.h hal_netif.h hal_nxdn_modem.h "
		"hal_power.h hal_radio.h hal_rx2.h hal_stream.h hal_system.h hal_temp.h hal_traits.h hal_vocoder.h"),
	*names("tests/", "host/cpsSim.c host/sim/sim_flash.c host/sim/sim_flash.h vectors/channel-modes.txt"),
]

# ---- The cuts: path -> (the file's SHA-256 in the repository, [(first line, last line, reason, replacement)])

TOOLS = "imports the Tools page's converters, which are left out"
TOOLS_USE = "uses the Tools page's converters"
INSTALL = "imports the installer's codeplug step, which is left out"
INSTALL_USE = "test of the installer's codeplug step"
TYT = "imports the TYT layout, or its test fixture"
TYT_USE = "uses the TYT layout"
RESTORE = "imports the installer's restore, which is left out"
RESTORE_USE = "uses the installer's restore"
RDT = "about another maker's .rdt file"

CUTS = {
	"docs/user/04-programming.md": ("ab54ac5a6d210f12bd09e992e9e71ec37d2334d13dda2ce2d6e1f28579cbd8ee", [
		(290, 290, "a detail of another maker's codeplug", "scan lists and names that were shortened."),
	]),
	"hal/board.h": ("d16aa2bd06b82a3c267174616e2de97495ade467cd5c4b758c100418dcf90c3f", [
		(157, 157, "names a radio", "\t// In text entry * types a space and 0 starts at +, held * deletes; false:"),
	]),
	"site/static/js/codeplug/detect.js": ("a783e60ecd513828041cf5ccd2fc2378841c1350d42989d18afbedc9e838c28c", [
		(15, 15, RDT, 'import { STOCK, stockBytes, stockEvidence, stockDmrId } from "./stock_tyt.js";'),
		(88, 88, RDT, ""),
		(94, 94, RDT, '// {layout: "openfw" | "blank" | "tyt-uv380" | "tyt-md380" | DM32_STOCK | "unknown", good, bad}'),
		(96, 96, RDT, ""),
		(97, 97, RDT, "\tconst ev = openfwEvidence(bytes);"),
		(108, 110, "a comment about the TYT layout", ""),
		(150, 150, RDT, 'const settled = (layout) => layout === "openfw" || !!STOCK[layout];'),
		(166, 166, "a comment about the TYT layout", ""),
	]),
	"site/static/js/codeplug/open.js": ("ac87789e3d9c3bd4a63e16059ef689c762b8f4cdfd81edb1bb302d0facb269c0", [
		(61, 61, RDT, '//   {kind: "foreign", format, board}: a layout the editor can\'t read ("unknown")'),
		(132, 132, "a comment about the TYT layout", ""),
		(133, 133, "a size of the TYT layout; the replacement never holds in this tree", "\tif (Object.keys(STOCK).length) {"),
	]),
	"site/static/js/editor/app.js": ("9330eab8e0e6674d32b0eee54136d9b3363b8eb71f073fe493f31d7d24955753", [
		(653, 653, RDT, '\t\t\tsay(t("editor.err.foreign", { format: t(`editor.format.${f.format}`) }), "bad");'),
	]),
	"site/static/js/flasher/link.js": ("42303be7bb4fab1eb2342433836db94b7e2056a06b4f5975243a754538c79acd", [
		(315, 315, "about an AnyTone module", "\t// Resolves when bytes arrive or after ms, whichever is first"),
		(316, 316, "about an AnyTone module", ""),
	]),
	"site/static/js/flasher/readers.js": ("ba89340328fa050765210d26dd94e74f5a4960e9cf6e5474d5b01ed3588f57ef", [
		(18, 18, "imports a firmware loader, which is left out", ""),
		(37, 89, "the reader that uses the firmware loader; the editor doesn't use it", ""),
	]),
	"site/tests/codeplug-detect.test.mjs": ("fe325f042f343ae78c30ce64a8bc6903c34d702afb457d6e44e1a6764aa8fbd2", [
		(17, 17, TYT, ""),
		(22, 22, RESTORE, ""),
		(23, 23, TOOLS, ""),
		(24, 24, INSTALL, ""),
		(25, 25, TYT, ""),
		(146, 146, RESTORE_USE, ""),
		(147, 148, TOOLS_USE, ""),
		(169, 183, INSTALL_USE, ""),
		(185, 193, TYT_USE, ""),
		(197, 238, TYT_USE, ""),
	]),
	"site/tests/codeplug.test.mjs": ("9d53d0a404ff3522e2e501f193bd81d5bf64dcb05611ed0301e0fab80f57fa1f", [
		(19, 19, RESTORE, ""),
		(487, 487, TOOLS, ""),
		(1160, 1173, RESTORE_USE, ""),
		(1196, 1203, TOOLS_USE, ""),
	]),
	"site/tests/codeplugfiles.test.mjs": ("30d4ed0f3b8ed2fff1b8ffd439c818936584d97383acd01501805ab4aa0330f2", [
		(19, 19, TOOLS, ""),
		(21, 22, TYT, ""),
		(58, 62, TOOLS_USE, ""),
		(68, 69, TOOLS_USE, ""),
		(101, 101, TOOLS_USE, ""),
		(122, 203, TOOLS_USE, ""),
		(205, 212, TYT_USE, ""),
		(235, 247, TYT_USE, ""),
		(249, 281, TOOLS_USE, ""),
		(283, 311, TYT_USE, ""),
		(313, 347, TOOLS_USE, ""),
		(362, 371, TYT_USE, ""),
		(373, 393, TOOLS_USE, ""),
	]),
	"site/tests/editor-state-keys.test.mjs": ("95767ef243e3c861f1153f947a7e560d806c6b6f7f8e1231f0e1b834e4e0cc5a", [
		(41, 60, "runs tools/cps_fast.py, whose imports are left out", ""),
		(97, 112, "uses the fixture of lines 41-60", ""),
		(213, 259, TOOLS_USE, ""),
		(261, 279, "uses the fixture of lines 41-60", ""),
		(289, 296, "uses the fixture of lines 41-60", ""),
	]),
	"site/tests/editor-state-open.test.mjs": ("35accc899c753c7cd683413981ed4c1caeb9bb07313ad6836a40110d438e48e1", [
		(9, 10, TYT, ""),
		(56, 66, TYT_USE, ""),
	]),
	"site/tests/g77.test.mjs": ("d90ec90bbab2b715ac013e83b19bbce7d4a27bc7ce4473a5d848b0ecf2cce735", [
		(11, 11, TYT, ""),
		(14, 14, TYT, ""),
		(314, 325, TYT_USE, ""),
	]),
	"site/tests/qdmr.test.mjs": ("6761a77339d082e1c5d25a540d9e192ddf6359fbef80d347a3ab7ec3b84cb9b9", [
		(18, 18, TOOLS, ""),
		(519, 536, TOOLS_USE, ""),
	]),
	"site/tests/stock_baofeng.test.mjs": ("b6be8cc667846decd47296cdc084f2e6c2fdeb5b96f34c03ffda205ffad43115", [
		(16, 16, TOOLS, ""),
		(17, 17, INSTALL, ""),
		(211, 211, INSTALL_USE, ""),
		(374, 374, TOOLS_USE, ""),
		(378, 400, TOOLS_USE, ""),
		(402, 449, INSTALL_USE, ""),
	]),
}

# The page's texts: only the keys the files above use. Every other line is emptied (JSON allows it), and so are LINES
I18N_FILES = {
	"site/i18n/en.json": "8c667a4905f8462cbd6b72ca9edd2115e54aac6b06b235744ede08447beef815",
	"site/i18n/es.json": "2bc79dfc17e763c092b4cbbb4c235642514b35458ef8a7893a0e785bc74643a3",
	"site/i18n/it.json": "6b67d4ebb0c0448f45bc375cfe4909eaec0670824a0296f14b4438c34d975d28",
	"site/i18n/zh.json": "220fae159b6aff4c3d3de9fa5ddea92bc4a73aa6d1f796dbb0b2d533db85145a",
}
I18N_PREFIXES = ("editor.", "report.", "footer.", "nav.")
I18N_KEYS = set("""_about site.preview_alt site.reload glossary.more flash.c7.connect.all_ports flash.err.connection_lost
	flash.err.disconnected flash.err.gesture flash.err.no_answer flash.err.no_device flash.err.not_allowed
	flash.err.not_rfoundry flash.err.openfw flash.err.port_busy flash.err.port_open flash.err.rfoundry_nodebug
	flash.err.security flash.err.usb_busy flash.err.usb_chip flash.net.not_secure flash.net.switch flash.net.switch_unseen
	flash.net.switched flash.origbackup.unknown_device flash.part.incomplete flash.progress.waiting flash.stay_on_page
	flash.second.done.lead""".split())  # the last one ends the file: without it the JSON wouldn't parse
I18N_LINES = {
	"site/i18n/en.json": (1805, 1810, 1811, 2480, 2487), "site/i18n/es.json": (1805, 1806, 1811, 2480, 2487),
	"site/i18n/it.json": (1805, 1810, 1811, 2480, 2487), "site/i18n/zh.json": (1805, 1810, 1811, 2480, 2487),
}
# Texts the page uses, kept without one clause
I18N_TEXT = {
	"site/i18n/en.json": {2538: ' "editor.storage.text2": "Preparing erases that area (40 KB of the memory chip). The backup taken when RadioFoundry was installed holds a complete copy: to keep the original channels, open that backup in the Codeplug Editor, which converts them. The calibration is not changed. Preparing takes a few seconds.",'},
	"site/i18n/es.json": {2538: ' "editor.storage.text2": "La preparación borra esa área (40 KB del chip de memoria). La copia de seguridad hecha al instalar RadioFoundry contiene una copia completa: para conservar los canales originales, abre esa copia en el Editor de codeplug, que los convierte. La calibración no se modifica. La preparación tarda unos segundos.",'},
	"site/i18n/it.json": {2538: ' "editor.storage.text2": "La preparazione cancella quell\'area (40 KB del chip di memoria). Il backup fatto all\'installazione di RadioFoundry ne contiene una copia completa: per conservare i canali originali, apri quel backup nell\'Editor codeplug, che li converte. La calibrazione non viene modificata. La preparazione richiede pochi secondi.",'},
	"site/i18n/zh.json": {2538: ' "editor.storage.text2": "准备过程会擦除该区域（存储芯片的 40 KB）。安装 RadioFoundry 时所做的备份含有完整副本：要保留原始信道，请在电台频率编辑器中打开该备份，它会进行转换。校准不会被更改。准备需要几秒钟。",'},
}

# ---- Files with other content than the repository's

STUBS = {
	"site/static/js/codeplug/stock_tyt.js": ("a stub: the TYT layout is left out", """\
// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// A stand-in, not the repository's file: that one converts a TYT codeplug and is not part of this copy. It has no layout,
// so no file is ever taken for one. Don't change it: a patch to it doesn't apply to the repository.

export const STOCK = {};
export const stockBytes = (bytes) => bytes;
export const stockEvidence = () => ({ good: 0, bad: 0 });
export const stockDmrId = () => 0;
export function importStock() {
	throw new Error("not in this copy");
}
"""),
	"site/tests/fixtures.py": ("a shorter version: only the codeplug editor's fixtures, without the AnyTone radio in its list of radios", '''\
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""A stand-in, not the repository's file: writes only what the Codeplug Editor's tests read. radios.json (the radios'
codeplug places) and, from tests/host/cpsSim built with the C compiler (CC, default cc), codeplug.json and codeplug_sim.bin.

  python3 site/tests/fixtures.py build/site-tests
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOST = os.path.join(ROOT, "tests", "host")
C_FILES = """cpsSim.c ../../core/cps/cps_openfw.c ../../core/codeplug/codeplug.c ../../core/codeplug/codeplug_kv.c
	../../core/codeplug/codeplug_tag.c ../../core/settings/settings.c ../../core/storage/storage.c sim/sim_flash.c
	../../core/cps/cps_fast.c ../../core/cps/cps_lz4.c ../../core/debuglink/dl_frame.c ../../core/debuglink/debuglink_iddb.c
	../../core/codeplug/dmr_iddb.c""".split()
FLAGS = ["-std=gnu99", "-Wall", "-Wextra", "-Wno-unused-parameter", "-g", "-I../../core", "-D__attribute__(x)=",
	"-I../../hal", "-I.", "-Wshadow", "-DCONFIG_TFTP=0"]

# id, name, the flasher's way in, the memory chip's size (0: a NAND), the codeplug's base and end, TFTP, the names it reports
RADIOS = [
	("dm32", "Baofeng DM-32UV", "c7000-stub", 0x1000000, 0x700000, 0xF00000, False, ["DM-32", "DM-32UV", "dm32"]),
	("dm1701", "Baofeng DM-1701", "anyroad-dfu", 0x1000000, 0, 0xE00000, True, ["DM-1701", "dm1701"]),
	("dm1801pro", "Baofeng DM-1801 Pro", "c7000-stub", 0x1000000, 0x700000, 0xF00000, False, ["DM-1801 Pro", "DM-1801Pro", "dm1801pro"]),
	("db25d", "Radioddity DB25-D PRO", "c7000-stub", 0, 0, 0x1120000, True, ["DB25-D", "DB25-D PRO", "db25d"]),
	("md380", "TYT MD-380", "anyroad-dfu", 0x1000000, 0, 0xE00000, True, ["MD-380", "MD-380 VHF", "md380"]),
	("mduv380", "TYT MD-UV380", "anyroad-dfu", 0x1000000, 0, 0xE00000, True, ["MD-UV380", "MD-UV380 10W", "mduv380"]),
	("md9600", "TYT MD-9600", "anyroad-dfu", 0x1000000, 0, 0xE00000, True, ["MD-9600", "MD9600", "RT90", "md9600"]),
	("gd88", "Radioddity GD-88", "c7000-stub", 0, 0, 0x2120000, True, ["GD-88", "gd88"]),
	("rt10", "Retevis RT10", "c7000-stub", 0x200000, 0x110000, 0x1C0000, False, ["RT10", "rt10"]),
	("dm36", "Baofeng DM-36", "c7000-stub", 0x1000000, 0x700000, 0xE00000, False, ["Baofeng DM-36", "dm36"]),
]


def main(out):
	os.makedirs(out, exist_ok=True)
	out = os.path.abspath(out)
	radios = [{"id": i, "name": n, "flash": {"backend": f}, "backup": {"spi_size": size},
		"codeplug": {"base": base, "end": end, "tftp": tftp, "names": said}} for i, n, f, size, base, end, tftp, said in RADIOS]
	with open(os.path.join(out, "radios.json"), "w") as f:
		json.dump({"radios": radios}, f)
	sim, image = os.path.join(out, "cpsSim"), os.path.join(out, "codeplug_sim.bin")
	subprocess.run([os.environ.get("CC", "cc"), *FLAGS, "-o", sim, *C_FILES], cwd=HOST, check=True)
	subprocess.run([sim, "--populate", "--dump", image], stdin=subprocess.DEVNULL, check=True)
	detail = subprocess.run([sim, "--image", image, "--detail"], capture_output=True, text=True, check=True).stdout
	with open(os.path.join(out, "codeplug.json"), "w") as f:
		json.dump({"cpssim": sim, "detail": detail}, f, indent=1)


if __name__ == "__main__":
	main(sys.argv[1])
'''),
}

# ---- The check: no line of the tree holds one of these words, except the accepted ones

WORDS = re.compile(rb"anytone|d578|d868|d878|d168|6x2|rdt(?!ext)|tyt", re.I)
FILE_NAME = "names a file that is left out"
PRODUCT = "names a radio"
CHOICE = "says that a TYT codeplug and RadioFoundry's are told apart, not how the TYT one is laid out"
ACCEPTED = {  # path -> {line: reason}
	"core/codeplug/codeplug.c": {115: FILE_NAME, 493: FILE_NAME},
	"core/codeplug/codeplug.h": {90: FILE_NAME},
	"docs/dev/codeplug-editor.md": {26: FILE_NAME, 75: CHOICE, 76: FILE_NAME},
	"docs/spec/codeplug-native.md": {41: FILE_NAME, 65: FILE_NAME},
	"site/i18n/en.json": {2474: PRODUCT, 2485: PRODUCT, 2486: PRODUCT},
	"site/i18n/es.json": {2474: PRODUCT, 2485: PRODUCT, 2486: PRODUCT},
	"site/i18n/it.json": {2474: PRODUCT, 2485: PRODUCT, 2486: PRODUCT},
	"site/i18n/zh.json": {2474: PRODUCT, 2485: PRODUCT, 2486: PRODUCT},
	"site/static/js/codeplug/detect.js": {3: FILE_NAME, 4: PRODUCT, 15: FILE_NAME, 86: PRODUCT, 87: PRODUCT, 94: PRODUCT, 158: CHOICE},
	"site/static/js/codeplug/open.js": {12: FILE_NAME},
	"site/static/js/codeplug/stock_baofeng.js": {5: FILE_NAME, 115: FILE_NAME, 221: FILE_NAME},
	"site/static/js/codeplug/stock_tyt.js": {3: "the stub says what it stands in for"},
	"site/static/js/flasher/backup.js": {192: "the file extension alone, in a list of codeplug files' extensions"},
	"site/tests/codeplug-detect.test.mjs": {3: FILE_NAME},
	"site/tests/fixtures.py": {29: PRODUCT, 30: PRODUCT, 31: PRODUCT},
}

# ---- What was left out: every other file with one of these words

SUBJECT = re.compile(rb"anytone|(?<![0-9a-z])(at-?)?d(578|868|878|168)(?![0-9])|(?<![0-9a-z])6x2(?![0-9])|\.rdt|\brdt\b|rdt_|_rdt|"
	rb"stock_tyt|stock-tyt|stockfix", re.I)
ANY = re.compile(rb"anytone|d578|d868|d878|d168|6x2|\.rdt|\brdt\b", re.I)


def git(repo, *args):
	return subprocess.run(["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE).stdout


def commit_files(repo):
	"""{path: bytes} of every regular file in the commit"""
	out = {}
	with tarfile.open(fileobj=io.BytesIO(git(repo, "archive", "--format=tar", COMMIT))) as tar:
		for m in tar:
			if m.isfile():
				out[m.name] = tar.extractfile(m).read()
	return out


def checked(path, data, sha):
	if hashlib.sha256(data).hexdigest() != sha:
		sys.exit(f"{path}: not the file the cuts were made for ({hashlib.sha256(data).hexdigest()})")
	return data.decode("utf-8").split("\n")


def cut(path, data):
	"""The file with its cuts, and [(first, last, reason, replaced)]"""
	if path in I18N_FILES:
		lines, gone = checked(path, data, I18N_FILES[path]), []
		for i, line in enumerate(lines):
			m = re.match(r'\s*"([^"]+)": ', line)
			if m and (i + 1 in I18N_LINES[path] or not (m.group(1).startswith(I18N_PREFIXES) or m.group(1) in I18N_KEYS)):
				lines[i] = ""
				gone.append(i + 1)
		for n, new in I18N_TEXT[path].items():
			lines[n - 1] = new
		text = "\n".join(lines)
		json.loads(text)
		ranges = []
		for n in gone:
			if ranges and ranges[-1][1] == n - 1 and (n in I18N_LINES[path]) == (ranges[-1][1] in I18N_LINES[path]):
				ranges[-1][1] = n
			else:
				ranges.append([n, n])
		why = lambda n: "says something about a file or codeplug that is left out" if n in I18N_LINES[path] else "a text the editor page doesn't use"
		return text.encode("utf-8"), [(a, b, why(a), False) for a, b in ranges] + [
			(n, n, "replaced: a detail of another maker's codeplug", True) for n in I18N_TEXT[path]]
	if path not in CUTS:
		return data, []
	sha, cuts = CUTS[path]
	lines, done = checked(path, data, sha), []
	for first, last, reason, new in cuts:
		if not 0 < first <= last < len(lines):
			sys.exit(f"{path}: no lines {first}-{last}")
		lines[first - 1:last] = [new] + [""] * (last - first)
		done.append((first, last, reason, bool(new)))
	return "\n".join(lines).encode("utf-8"), done


def check(tree):
	"""Problems with the words in tree: a line that isn't accepted, or an accepted one that is no longer there"""
	found, bad = {}, []
	for folder, dirs, files in os.walk(tree):
		dirs[:] = [d for d in dirs if d != "build"]
		for name in files:
			full = os.path.join(folder, name)
			path = os.path.relpath(full, tree).replace(os.sep, "/")
			if WORDS.search(path.encode()) and path != "site/static/js/codeplug/stock_tyt.js":
				bad.append(f"{path}: the file's name")
			with open(full, "rb") as f:
				for n, line in enumerate(f.read().split(b"\n"), 1):
					if WORDS.search(line):
						found.setdefault(path, set()).add(n)
	for path in sorted(set(found) | set(ACCEPTED)):
		have, want = found.get(path, set()), set(ACCEPTED.get(path, {}))
		bad += [f"{path}:{n}: a word that isn't accepted" for n in sorted(have - want)]
		bad += [f"{path}:{n}: accepted, but no word there" for n in sorted(want - have)]
	return bad


def span(a, b):
	return str(a) if a == b else f"{a}-{b}"


def by_folder(paths):
	out = {}
	for p in sorted(paths):
		folder, _, name = p.rpartition("/")
		out.setdefault(folder or ".", []).append(name)
	return out


def report(tree_files, cuts, repo_files):
	left = {p: d for p, d in repo_files.items() if p not in FILES}
	subject = {p for p, d in left.items() if (b"\0" not in d and SUBJECT.search(d)) or SUBJECT.search(p.encode())}
	chance = {p for p, d in left.items() if ANY.search(d)} - subject
	out = ["<!-- SPDX-License-Identifier: MIT -->", "<!-- Copyright (c) 2026 The RadioFoundry Authors -->", "",
		"# What the copy holds and what was removed", "",
		f"`anytone-rdt-d578uv-reader-export.py` makes `tree/` from RadioFoundry commit `{COMMIT}`. It takes only the files on its list. A cut line is",
		"empty or has a neutral replacement, so all line numbers are the repository's. Make a patch for the repository with",
		"`git diff -U1`: next to a cut line, more context doesn't match.", "",
		"## What the tree holds", "", "| Folder | Files |", "|---|---|"]
	out += [f"| `{f}` | {len(n)} |" for f, n in by_folder(tree_files).items()]
	out += ["", f"{len(tree_files)} files in all. `core/`, `hal/` and `tests/` are what the tests' simulated radio (`cpsSim`) is built from,",
		"and two files the tests read.", "", "## Files that are not the repository's", "", "| File | What it is |", "|---|---|"]
	out += [f"| `{p}` | {why} |" for p, (why, _) in STUBS.items()]
	out += ["", "## Cuts", "", "Lines are those of the original file.", "", "| File | Lines | Now | Reason |", "|---|---|---|---|"]
	for p in sorted(cuts):
		if p in I18N_FILES:
			continue
		out += [f"| `{p}` | {span(a, b)} | {'replaced' if new else 'empty'} | {why} |" for a, b, why, new in cuts[p]]
	out += ["", "The texts of the page keep only the keys its code uses. The lines below are empty, except one that is replaced:", "", "| File | Lines | Reason |", "|---|---|---|"]
	for p in sorted(I18N_FILES):
		for why in dict.fromkeys(c[2] for c in cuts[p]):
			out.append(f"| `{p}` | {', '.join(span(a, b) for a, b, w, _ in cuts[p] if w == why)} | {why} |")
	out += ["", "## Accepted words", "", "Lines of the tree that still name AnyTone, TYT or `.rdt`:", "", "| File | Lines | Why |", "|---|---|---|"]
	for p, lines in sorted(ACCEPTED.items()):
		for why in dict.fromkeys(lines.values()):
			out.append(f"| `{p}` | {', '.join(str(n) for n, w in sorted(lines.items()) if w == why)} | {why} |")
	out += ["", "## Left out", "",
		f"{len(subject)} files that are not in the tree name an AnyTone radio, an `.rdt` file or the TYT codeplug layout. Many only",
		"mention one. They were found by searching every file of the commit.", ""]
	out += [f"- `{f}/`: " + (f"{len(n)} test result{'s' * (len(n) > 1)}" if f.startswith("docs/testing/results/") else ", ".join(f"`{x}`" for x in n))
		for f, n in by_folder(subject).items()]
	out += ["", f"{len(chance)} more match a search word only as part of a hash, a size or another word:", ""]
	out += [f"- `{f}/`: " + (f"{len(n)} test result{'s' * (len(n) > 1)}" if f.startswith("docs/testing/results/") else ", ".join(f"`{x}`" for x in n))
		for f, n in by_folder(chance).items()]
	out += ["", "Left out as well, although no search word is in them: the rest of the flasher, the firmware loaders, the Tools page and",
		"the site's build, which the editor doesn't import.", ""]
	return "\n".join(out)


def main(repo, out):
	tree = os.path.join(out, "tree")
	if os.path.exists(tree):
		sys.exit(f"{tree} exists: remove it first")
	if len(set(FILES)) != len(FILES) or set(FILES) & set(STUBS):
		sys.exit("a file is on the list twice")
	repo_files = commit_files(repo)
	files, cuts = {}, {}
	for path in FILES:
		files[path], done = cut(path, repo_files[path])
		if done:
			cuts[path] = done
		if files[path].count(b"\n") != repo_files[path].count(b"\n"):
			sys.exit(f"{path}: the number of lines changed")
	for path, (_, text) in STUBS.items():
		files[path] = text.encode("utf-8")
	for path, data in files.items():
		full = os.path.join(tree, *path.split("/"))
		os.makedirs(os.path.dirname(full), exist_ok=True)
		with open(full, "wb") as f:
			f.write(data)
	bad = check(tree)
	with open(os.path.join(out, "removed.md"), "w", encoding="utf-8", newline="\n") as f:
		f.write(report(files, cuts, repo_files))
	print(f"{len(files)} files, {len(cuts)} of them cut, {len(STUBS)} replaced")
	return bad


if __name__ == "__main__":
	if len(sys.argv) != 3:
		sys.exit(__doc__)
	problems = check(os.path.join(sys.argv[2], "tree")) if sys.argv[1] == "--check" else main(sys.argv[1], sys.argv[2])
	for p in problems:
		print(p, file=sys.stderr)
	sys.exit(1 if problems else 0)
