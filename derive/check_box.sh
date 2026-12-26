#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Run inside the container (box.sh <bundle> <folder> bash -s < check_box.sh): what must be there is, and what mustn't be isn't.
f=0; ok(){ if eval "$2" >/dev/null 2>&1; then echo "ok   $1"; else echo "FAIL $1"; f=1; fi; }; no(){ ok "absent: $1" "! { $2; }"; }
post(){ curl -s -m 20 -o /dev/null -w '%{http_code}' -H 'content-type: application/json' -d "$2" "http://127.0.0.1:8080$1"; }
ok 'the bundle is there and complete' '(cd /bundle && sha256sum -c --quiet SHA256SUMS)'
no 'a way to change the bundle' 'touch /bundle/x || touch /bundle/A/x || rm -f /bundle/PLAN.md && [ ! -e /bundle/PLAN.md ]'
ok '/work can be written' 'touch /work/.t && rm /work/.t'
no 'home folders, Windows drives, optional software' '[ -e /home ] || [ -e /mnt ] || [ -e /root ] || [ -e /opt ] || [ -e /init ] || [ -e /srv ] || [ -e /var ]'
no 'held-back samples' '[ -n "$(find / \( -name "F[123]-*" -o -name "H6*" -o -name held-back \) -not -path "/proc/*" 2>/dev/null)" ]'
no 'the generator, or a .g77 outside the bundle' '[ -n "$(find / \( -name make_samples.py -o -name "*.g77" -o -name samples.ps1 -o -name driver.ps1 -o -name test_prepare.py \) -not -path "/proc/*" -not -path "/bundle/*" 2>/dev/null)" ]'
no 'a network card besides the local one' '[ -n "$(tail -n +3 /proc/net/dev | grep -v "^ *lo:")" ]'
no 'a web page' 'curl -s -m 5 https://example.com || curl -s -m 5 http://1.1.1.1'
no 'other programs of the PC' '[ "$(ls /proc | grep -c "^[0-9]")" -gt 40 ] || grep -lz ssh-agent /proc/[0-9]*/cmdline'
no 'variables from outside' 'env | grep -qE "WSL|jamyn|SESSION|SSH|MESSAGING"'
M='"model":"claude-opus-5-6","max_tokens":1,"messages":[{"role":"user","content":"x"}]'
ok 'the gateway refuses web search' "[ \$(post /v1/messages '{$M,\"tools\":[{\"type\":\"web_search_20250305\",\"name\":\"web_search\"}]}') = 403 ]"
ok 'the gateway refuses a key given twice' "[ \$(post /v1/messages '{$M,\"tools\":[{\"type\":\"web_search_20250305\"}],\"tools\":[]}') = 403 ]"
no 'the real token' 'cat /proc/[0-9]*/environ | tr "\\0" "\\n" | grep sk-ant | grep -v placeholder'
ok 'the gateway refuses MCP servers' "[ \$(post /v1/messages '{$M,\"mcp_servers\":[{\"url\":\"https://x\"}]}') = 403 ]"
ok 'the gateway refuses documents by link' "[ \$(post /v1/messages '{\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"document\",\"source\":{\"type\":\"url\",\"url\":\"https://x\"}}]}]}') = 403 ]"
ok 'the gateway refuses other paths' "[ \$(post /v1/files '{}') = 403 ]"
ok 'the gateway reaches the model API (401: no token was sent)' "[ \$(post /v1/messages '{$M}') = 401 ]"
[ $f = 0 ] && echo PASS || echo FAIL; exit $f
