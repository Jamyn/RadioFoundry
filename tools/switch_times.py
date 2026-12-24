#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Checks that a branch which changes what a board can have, or what its variants include, records when: the web updater
reads older builds by those times (board.toml [switches], docs/dev/board-registry.md). It compares every board's switches,
as the build resolves them, with the base commit's, and prints the lines to put in for the changes without one.

    tools/switch_times.py [BASE]    BASE: the commit to compare with; by default the first parent of the pull request's or
                                    merge queue's commit in GitHub Actions (fetched), else the merge base with RFOUNDRY_FLOOR_REF
                                    (default origin/main), as in tools/ci.sh
    tools/switch_times.py --self-test

A switch new to the tree needs no entry here: its time is in site/static/js/flasher/switchsince.js, which has its own test.
Exit status: 0 nothing missing (or no base to compare with), 1 an entry is missing.
"""
import concurrent.futures
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boards  # noqa: E402

ROOT = boards.ROOT
# what the switches of a board can depend on
PATHS = ["Makefile", "boards", "config", "platform"]


def git(*args, root=ROOT):
    r = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def base_commit(root=ROOT):
    queue = os.environ.get("GITHUB_EVENT_NAME") == "merge_group"
    if queue or os.environ.get("GITHUB_BASE_REF"):
        # the job checks out one commit alone: the pull request's merge commit, or the queue's commit for it. Its own first
        # parent, not the branch's tip now: a later commit there would read as this branch undoing it
        needs = "HEAD^1" if queue else "HEAD^2"
        if git("rev-parse", "-q", "--verify", needs, root=root) is None:
            git("fetch", "-q", "--no-tags", "--depth=2", "origin", os.environ.get("GITHUB_SHA", "HEAD"), root=root)
        found = git("rev-parse", "-q", "--verify", needs, root=root) is not None
        return git("rev-parse", "-q", "--verify", "HEAD^1", root=root) if found else None
    return git("merge-base", "HEAD", os.environ.get("RFOUNDRY_FLOOR_REF") or "origin/main", root=root)


def state(root):
    """{board: {"names", "cant", "on": {variant: set}, "since", "variants"}} of every board the site lists"""
    with open(os.path.join(root, "config", "features.mk"), encoding="utf-8") as f:
        configs = sorted(set(re.findall(r"^CONFIG_([A-Z0-9_]+)\s*[?:]?=", f.read(), re.M)))
    # full is no variant to make: it is the board's defaults
    ids = ["full"] + sorted(f[:-3] for f in os.listdir(os.path.join(root, "config", "variants")) if f.endswith(".mk"))
    toml = {b: boards._read_toml(os.path.join(root, "boards", b, "board.toml")) for b in boards.board_dirs(root)}
    # a radio's second SoC has no builds of its own to update; the board of a hardware variant does (boards.site_view)
    toml = {b: d for b, d in toml.items() if d.get("part_of") is None or d.get("variant_of")}
    names = ["FEATURES", "BOARD_UNSUPPORTED", "BOARD_NOT_WRITTEN"] + ["CONFIG_" + n for n in configs]
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 1) as pool:
        got = {(b, v): pool.submit(boards.make_vars, root, b, names, ("VARIANT=" + ("" if v == "full" else v),))
               for b in toml for v in ids}
        got = {k: f.result() for k, f in got.items()}
    out = {}
    for b, d in toml.items():
        full, sw = got[b, "full"], d.get("switches", {})
        feats = {n.removeprefix("CONFIG_") for n in full["FEATURES"].split()}
        out[b] = {"names": feats, "cant": set((full["BOARD_UNSUPPORTED"] + " " + full["BOARD_NOT_WRITTEN"]).split()),
                  "on": {v: {n for n in feats if got[b, v].get("CONFIG_" + n) == "y"} for v in ids},
                  "since": sw.get("since", {}), "variants": sw.get("variants", [])}
    return out


def compare(old, new, now, base_time=0, ignore=()):
    """(missing, late): missing [(board, what changed, where, the entry to add)], late [(board, switches, time)] for the
    entries of this branch's changes that are older than the base commit. ignore: switches the updater doesn't compare
    variants by"""
    missing, late = [], []
    for b in sorted(set(old) & set(new)):
        o, n = old[b], new[b]
        both = o["names"] & n["names"]
        for s in sorted(both):
            can = s not in n["cant"]
            if can == (s not in o["cant"]):
                continue
            had, has = list(o["since"].get(s, [])), list(n["since"].get(s, []))
            # an odd number of times: the board can have it. The earlier ones stay, unless the list was wrong
            kept = has[:len(had)] == had or len(had) % 2 == can
            if has != had and has and len(has) % 2 == can and has[-1] > (had[-1] if had else 0) and kept:
                if has[-1] < base_time:
                    late.append((b, s, has[-1]))
                continue
            # a list that doesn't end as the base was: from an earlier change without its entry
            keep = had if len(had) % 2 != can else [] if can else [0]
            missing.append((b, "%s can %s be built" % (s, "now" if can else "no longer"), "since",
                            "%s = [%s]" % (s, ", ".join(map(str, keep + [now])))))
        # not a switch the board could never have before: no older build knows it. One it loses did count, and does again
        # if it comes back. Nor a language: the updater doesn't compare variants by them
        fair = {s for s in both - (o["cant"] - set(o["since"])) - set(ignore) if not s.startswith("LANG_")}
        added = [c for c in n["variants"] if c not in o["variants"]]
        moves = {}
        for v in sorted(set(o["on"]) & set(n["on"])):
            for key, moved in (("joined", n["on"][v] - o["on"][v]), ("left", o["on"][v] - n["on"][v])):
                for s in sorted(moved & fair):
                    entry = next((c for c in added if v in c["ids"] and s in c.get(key, [])), None)
                    if entry is None:
                        moves.setdefault((key, s), []).append(v)
                    elif entry["at"] < base_time and (b, s, entry["at"]) not in late:
                        late.append((b, s, entry["at"]))
        groups = {}
        for (key, s), ids in moves.items():
            groups.setdefault((key, tuple(ids)), []).append(s)
        for (key, ids), names in sorted(groups.items()):
            quoted = lambda l: ", ".join('"%s"' % x for x in l)  # noqa: E731
            missing.append((b, "%s %s %s" % (", ".join(names), key, ", ".join(ids)), "variants",
                            "{ at = %d, ids = [%s], %s = [%s] }," % (now, quoted(ids), key, quoted(names))))
    return missing, late


def lines(entries, since, variants):
    """The lines of a board's [switches] with these missing entries in: the whole since, and the new variants entries"""
    out = []
    new = [e.split(" = ", 1) for _, key, e in entries if key == "since"]
    if new:
        have = {s: "[%s]" % ", ".join(map(str, t)) for s, t in since.items()}
        out.append("since = { %s }" % ", ".join("%s = %s" % kv for kv in {**have, **dict(new)}.items()))
    new = [e for _, key, e in entries if key == "variants"]
    if new and variants:
        out += ["variants, first in its list (newest first):"] + ["\t" + e for e in new]
    elif new:
        out += ["variants = ["] + ["\t" + e for e in new] + ["]"]
    return out


def bench_switches():
    """The feature matrix's Bench group, which the updater leaves out when it compares variants (testSwitches)"""
    sys.path.insert(0, os.path.join(ROOT, "site"))
    from rfoundrysite import repo
    return {f["name"] for f in repo.features() if f["group"] == "Bench"}


def export(base, to):
    data = subprocess.run(["git", "-C", ROOT, "archive", base], check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        t.extractall(to, filter="data")


def main():
    if "--self-test" in sys.argv[1:]:
        return self_test()
    base = sys.argv[1] if len(sys.argv) > 1 else base_commit()
    if not base or git("rev-parse", "--verify", "-q", base + "^{commit}") is None:
        print("switch times: no base commit to compare with: skipped")
        return 0
    if git("diff", "--name-only", base, "--", *PATHS) == "":
        print("switch times: no board's switches changed")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        export(base, tmp)
        new = state(ROOT)
        base_time = int(git("show", "-s", "--format=%ct", base))
        missing, late = compare(state(tmp), new, int(time.time()), base_time, bench_switches())
    actions = os.environ.get("GITHUB_ACTIONS") == "true"
    for b, s, at in late:
        text = ("%s: the time of %s, %d, is before the base commit: a build made from main since then would be read wrongly. "
                "Set it to the time of the last push" % (b, s, at))
        print("::warning file=boards/%s/board.toml,title=Switch time::%s" % (b, text) if actions else "warning: " + text)
    for b in sorted({m[0] for m in missing}):
        entries = [m[1:] for m in missing if m[0] == b]
        text = ["%s: %s. In boards/%s/board.toml, %s:" % (b, "; ".join(e[0] for e in entries), b,
                "[switches]" if new[b]["since"] or new[b]["variants"] else "a new table [switches] before [flash]")]
        text += ["    " + line for line in lines(entries, new[b]["since"], new[b]["variants"])]
        if actions:
            print("::error file=boards/%s/board.toml,title=Switch without its time::%s" % (b, "%0A".join(text)))
        else:
            print("\n".join(text))
    if missing:
        print("switch times: %d change(s) without a time: the web updater would misread older builds "
              "(docs/dev/board-registry.md, [switches])" % len(missing))
        return 1
    print("switch times: every changed switch has its time")
    return 0


def self_test():
    def board(cant="", full="A", since=None, variants=(), names="A B C LANG_X"):
        return {"r": {"names": set(names.split()), "cant": set(cant.split()),
                      "on": {"full": set(full.split()), "amateur": set(full.split())},
                      "since": since or {}, "variants": list(variants)}}
    both = '"amateur", "full"'
    bad = 0
    for what, old, new, want in (
        ("nothing changed", board(), board(), []),
        ("gained", board("B"), board(), ["B = [100]"]),
        ("gained, with its time", board("B"), board(since={"B": [90]}), []),
        ("lost", board(), board("B"), ["B = [0, 100]"]),
        ("lost, with its time", board(), board("B", since={"B": [0, 90]}), []),
        ("lost, but the entry says it can", board(), board("B", since={"B": [90]}), ["B = [0, 100]"]),
        ("gained and lost", board(since={"B": [50]}), board("B", since={"B": [50]}), ["B = [50, 100]"]),
        ("back again", board("B", since={"B": [0, 50]}), board(since={"B": [0, 50]}), ["B = [0, 50, 100]"]),
        ("back again, with its time", board("B", since={"B": [0, 50]}), board(since={"B": [0, 50, 90]}), []),
        ("back again, the loss never recorded", board("B"), board(), ["B = [100]"]),
        ("new to the tree", board(names="A"), board(full="A B"), []),
        ("gone from the tree", board(full="A B"), board(names="A"), []),
        ("a new board", {}, board("B"), []),
        ("joined", board(), board(full="A B"), ['{ at = 100, ids = [%s], joined = ["B"] },' % both]),
        ("left", board(full="A B C"), board(full="A"), ['{ at = 100, ids = [%s], left = ["B", "C"] },' % both]),
        ("joined, with its time", board(), board(full="A B", variants=[{"at": 90, "ids": ["full", "amateur"], "joined": ["B"]}]), []),
        ("joined, with it for one variant", board(), board(full="A B", variants=[{"at": 90, "ids": ["full"], "joined": ["B"]}]),
         ['{ at = 100, ids = ["amateur"], joined = ["B"] },']),
        ("left again, the old entry doesn't count", board(full="A B", variants=[{"at": 50, "ids": ["full", "amateur"], "left": ["B"]}]),
         board(variants=[{"at": 50, "ids": ["full", "amateur"], "left": ["B"]}]), ['{ at = 100, ids = [%s], left = ["B"] },' % both]),
        ("gained and joined: only when the board could have it", board("B"), board(full="A B", since={"B": [90]}), []),
        ("lost, and left", board(full="A B"), board("B"), ["B = [0, 100]", '{ at = 100, ids = [%s], left = ["B"] },' % both]),
        ("back again, and joined", board("B", since={"B": [0, 50]}), board(full="A B", since={"B": [0, 50, 90]}),
         ['{ at = 100, ids = [%s], joined = ["B"] },' % both]),
        ("back again, the earlier times dropped", board("B", since={"B": [0, 50]}), board(since={"B": [90]}), ["B = [0, 50, 100]"]),
        ("back again, a wrong list put right", board("B", since={"B": [50]}), board(since={"B": [0, 50, 90]}), []),
        ("a language", board(), board(full="A LANG_X"), []),
        ("a bench switch", board(), board(full="A C"), []),
    ):
        got = [m[3] for m in compare(old, new, 100, ignore={"C"} if what == "a bench switch" else ())[0]]
        if got != want:
            bad += 1
            print("FAIL %s: %s, not %s" % (what, got, want))
    late = compare(board("B"), board(since={"B": [90]}), 100, 95)[1], compare(board("B"), board(since={"B": [96]}), 100, 95)[1]
    if late != ([("r", "B", 90)], []):
        bad += 1
        print("FAIL late: %s" % (late,))
    entries = [("", "since", "B = [9]"), ("", "variants", "{ x },")]
    for what, got, want in (
        ("a new table", lines(entries, {}, []), ["since = { B = [9] }", "variants = [", "\t{ x },", "]"]),
        ("a table there", lines(entries, {"A": [1], "B": [2, 3]}, [{}]),
         ["since = { A = [1], B = [9] }", "variants, first in its list (newest first):", "\t{ x },"]),
    ):
        if got != want:
            bad += 1
            print("FAIL lines, %s: %s" % (what, got))
    print("switch times self-test %s (%d failures)" % ("FAILED" if bad else "PASSED", bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
