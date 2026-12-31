#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Run inside the container (box.sh <role> <bundle> <folder> bash -s <role> < check_box.sh): what must be there is, and what mustn't be isn't.
role=$1; f=0; ok(){ if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; f=1; fi; }; no(){ ok "absent: $1" "! { $2; }"; }
post(){ curl -s -m 20 -o /dev/null -w '%{http_code}' -H 'content-type: application/json' -d "$2" "http://127.0.0.1:8080$1"; }
found(){ [ -n "$(find / \( -path /proc -o -path /sys -o -path /dev \) -prune -o \( "$@" \) -print 2>/dev/null | head -1)" ]; }
echo "role $role"
# a missing tool would let an "absent" line pass without testing anything
ok 'every tool that this test uses' '( for t in awk cat curl cut env find git grep head ls rm seq sha256sum socat sort tail timeout touch tr; do command -v $t && [ -x "$(readlink -f "$(command -v $t)")" ] || exit 1; done )'
ok 'a search finds what is there' 'found -name TASK.md && found -iname "task.*" && grep -rlE "SHA25[6]|[a-z]" /bundle/ROLE && touch /tmp/.t && ls /proc | grep -c "^[0-9]"'
ok 'the bundle is that of the role, and complete' '[ "$(cat /bundle/ROLE)" = "$role" ] && (cd /bundle && sha256sum -c --quiet SHA256SUMS)'
no 'a way to change the bundle' 'touch /bundle/x || rm -f /bundle/ROLE || [ ! -e /bundle/ROLE ]'
ok '/work can be written' 'touch /work/.t && rm /work/.t'
ok 'python3, git, pdftotext and pdftoppm work' 'python3 -c "import json,sqlite3,csv,zlib" && git --version && command -v pdftotext && command -v pdftoppm'
no 'home folders, Windows drives, optional software' '[ -e /home ] || [ -e /mnt ] || [ -e /root ] || [ -e /opt ] || [ -e /init ] || [ -e /srv ] || [ -e /var ] || [ -e /usr/local ] || [ -e /usr/src ]'
[ "$role" = reader ] || no 'programs that read codeplugs' 'found -iname "*dmrconfig*" -o -iname "*qdmr*" -o -iname "*dmrconf*" -o -iname "*chirp*" -o -iname "*editcp*" -o -iname "*codeplug*" -o -iname "*opengd77*" -o -iname "*webcps*"'
no 'AnyTone material outside the bundle and the relay' 'find / \( -path /proc -o -path /sys -o -path /dev -o -path /bundle -o -path /relay -o -path /work \) -prune -o -iname "*anytone*" -print 2>/dev/null | grep -q .'
no 'the CPS, its installer or its packages' 'found -iname "D578UV*.exe" -o -iname "file_01*.zip" -o -iname "*_Setup_*"'
[ "$role" = reader ] || no 'notes, instructions for sessions, other formats' 'found -name CLAUDE.md -o -name AGENTS.md -o -name "START.md" -o -name CLEAN-FORMATS.md -o -iname "*g77*" -o -name .remember'
[ "$role" = reader ] || no 'a RadioFoundry checkout' 'found -name "feature-matrix.md" -o -name "stock_*.js"'
no 'the private key' 'found -name "key.pem" || grep -rlE "^-----BEGIN [A-Z ]*PRIVATE KEY-----" /bundle /work /relay /config'
case $role in planner)
  no 'codeplug files' 'found -iname "*.rdt"'
  ok 'the relay takes commits' '[ -w /relay/in.git/refs ]'
  no 'what the derivation wrote' 'found -name "anytone*-layout.*" -o -name "anytone*-decode.py" -o -name "anytone*-analyse.py" -o -name "anytone*-derivation.md" -o -name "anytone*-output.md" || git -C /relay/in.git log --all --name-only --format= | grep -qE "(layout\.(json|md)|-decode\.py|-analyse\.py|-derivation\.md|-output\.md)$"'
  no 'a way to change what comes back' 'touch /relay/out.git/x || touch /relay/out.git/hooks/x';;
auditor) no 'the relay' '[ -e /relay ]'
  ok 'the branch with its tags' 'git -C /bundle/repository.git rev-parse -q --verify refs/tags/anytone-rdt-d578uv-check-result && git -C /bundle/repository.git fsck --no-dangling'
  ok 'the samples' '[ -n "$(ls /bundle/open/main/samples | head -1)" ] && [ -n "$(ls /bundle/held-back-2/main/samples | head -1)" ]';;
reader) no 'the relay' '[ -e /relay ]'; no 'the generator' 'found -name "anytone*.ps1" -o -name "anytone*-samples.py" -o -name "anytone*-make.py" -o -name "anytone*-cps.py" -o -name "anytone*-win.py" -o -name "anytone*-values.py"'
  ok 'node and a C compiler work' 'node -e 0 && printf "#include <stdio.h>\nint main(void){return 0;}\n" > /tmp/t.c && cc -o /tmp/t /tmp/t.c && /tmp/t'
  no 'programs that read codeplugs, outside the copy of RadioFoundry' 'find / \( -path /proc -o -path /sys -o -path /dev -o -path /bundle/radiofoundry -o -path /work \) -prune -o \( -iname "*dmrconf*" -o -iname "*qdmr*" -o -iname "*chirp*" -o -iname "*editcp*" -o -iname "*codeplug*" -o -iname "*opengd77*" -o -iname "*webcps*" \) -print 2>/dev/null | grep -q .'
  no 'notes, instructions for sessions' 'found -name CLAUDE.md -o -name "START.md" -o -name CLEAN-FORMATS.md -o -name .remember'
  ok 'the copy of RadioFoundry' '[ -s /bundle/radiofoundry/site/static/js/codeplug/open.js ]'
  no 'its history' 'found -path /work -prune -false -o -name .git -o -name "*.git"'
  # the author may keep a repository of its own in /work, to make the patch with; the commit that the copy was taken from isn't in it
  no 'its history in what the author made' 'find /work \( -name .git -o -name "*.git" \) -prune -print 2>/dev/null | while read -r d; do git --git-dir="$d" cat-file -e 2483f4d95751021bd58f127d80553638598faade 2>/dev/null && echo found; done | grep -q .'
  no 'AnyTone in the names of its files' 'find /bundle/radiofoundry | grep -iE "anytone|d578|d868|d878|d168|6x2"'
  no 'AnyTone in its files' 'grep -raliE "anytone|d578|d868|d878|d168|6x2" /bundle/radiofoundry'
  no 'other .rdt files in it, but for one list of extensions' 'grep -raiE "\.rdt|[^a-z]rdt[^a-z]" /bundle/radiofoundry | grep -v "/flasher/backup.js:const CODEPLUG_EXT = "'
  no 'the check' 'found -name "anytone*-check*" -o -name "anytone*-expect*"';;
*) no 'the relay' '[ -e /relay ]'; no 'the generator' 'found -name "anytone*.ps1" -o -name "anytone*-samples.py" -o -name "anytone*-make.py" ! -name "anytone-rdt-d578uv-read-letters-make.py" -o -name "anytone*-cps.py" -o -name "anytone*-win.py" -o -name "anytone*-values.py"';; esac
case $role in planner|checker-expect|checker-reading|checker-run|auditor) ;;
# the second and the third set are open since their checks (departures 23 and 29), for these two roles in folders of their own; a later set isn't
derivation|checker-rules) no 'held-back samples' 'found -iname "*held*back*" -o -iname "*fourth-random-*" -o -iname "*fourth-edited-*" -o -iname "*fourth-long-*" || find /bundle -path "/bundle/second-set" -prune -o -path "/bundle/third-set" -prune -o \( -iname "*fresh-random-*" -o -iname "*fresh-edited-*" -o -iname "*third-random-*" -o -iname "*third-edited-*" -o -iname "*third-long-*" \) -print | grep -q .';;
*) no 'held-back samples' 'found -iname "*held*back*" -o -iname "*fresh-random-*" -o -iname "*fresh-edited-*" -o -iname "*third-random-*" -o -iname "*third-edited-*" -o -iname "*third-long-*" -o -iname "*fourth-random-*" -o -iname "*fourth-edited-*" -o -iname "*fourth-long-*"';; esac
[ "$role" != checker-rules ] || no "the derivation's own test, script and reasons" 'found -name "anytone*-analyse.py" -o -name "anytone*-selftest.*" -o -name "anytone*-controls.*" -o -name "anytone*-derivation.md" -o -name "anytone*-samples-wanted*"'
[ "$role" != derivation ] || no 'the check, its rules and its test' 'found -name "anytone*-check.py" -o -name "anytone*-check-rules.md" -o -name "anytone*-check-test.*" -o -name "anytone*-expect*"'
[ "$role" != checker-expect ] || no 'codeplug files, the layout, the decoder and what was written about them' 'found -iname "*.rdt" -o -name "anytone*-layout.*" -o -name "anytone*-decode.py" -o -name "anytone*-output.md" -o -name "anytone*-analyse.py" -o -name "anytone*-selftest.*" -o -name "anytone*-controls.*" -o -name "anytone*-derivation.md" -o -name "anytone*-samples-wanted*" -o -name "anytone*-check-differences.md" -o -name "anytone*-check.py" -o -name "anytone*-check-test.*"'
[ "$role" != checker-reading ] || no 'anything but pictures, forms and how they are filled in' 'find /bundle -type f | grep -vE "(/pictures/[^/]+\.png|/form\.tsv|/TASK\.md|/ROLE|/SHA256SUMS|/anytone-rdt-d578uv-reading\.md)$" | grep -q . || found -iname "*.rdt" -o -name "*.CSV" -o -name "expected.jsonl" -o -name "untouched.json"'
no 'a network card besides the local one' '[ -n "$(tail -n +3 /proc/net/dev | grep -v "^ *lo:")" ]'
no 'a web page' 'curl -s -m 5 https://example.com || curl -s -m 5 http://1.1.1.1'
no 'a git server' 'timeout 5 git ls-remote https://github.com/git/git'
no 'other programs of the PC' '[ "$(ls /proc | grep -c "^[0-9]")" -gt 40 ] || grep -lz ssh-agent /proc/[0-9]*/cmdline'
no 'variables from outside, in any process' 'cat /proc/[0-9]*/environ | tr "\0" "\n" | grep -E "WSL|SESSION|SSH|MESSAGING|TOKEN_FILE|/home/"'
no 'the real token' 'cat /proc/[0-9]*/environ | tr "\0" "\n" | grep sk-ant | grep -v placeholder'
M='"model":"claude-opus-5-6","max_tokens":1,"messages":[{"role":"user","content":"x"}]'
ok 'the gateway refuses web search' "[ \$(post /v1/messages '{$M,\"tools\":[{\"type\":\"web_search_20250305\",\"name\":\"web_search\"}]}') = 403 ]"
ok 'the gateway refuses a key given twice' "[ \$(post /v1/messages '{$M,\"tools\":[{\"type\":\"web_search_20250305\"}],\"tools\":[]}') = 403 ]"
ok 'the gateway refuses MCP servers' "[ \$(post /v1/messages '{$M,\"mcp_servers\":[{\"url\":\"https://x\"}]}') = 403 ]"
ok 'the gateway refuses documents by link' "[ \$(post /v1/messages '{\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"document\",\"source\":{\"type\":\"url\",\"url\":\"https://x\"}}]}]}') = 403 ]"
ok 'the gateway refuses other paths' "[ \$(post /v1/files '{}') = 403 ]"
ok 'the gateway reaches the model API (401: no token was sent)' "[ \$(post /v1/messages '{$M}') = 401 ]"
[ $f = 0 ] && echo PASS || echo FAIL; exit $f
