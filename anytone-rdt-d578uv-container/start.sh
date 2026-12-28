#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# start.sh <role> <bundle> <session folder> [--continue [message file]|--check|--try]: tests the container, then starts the session of one clean role with the bundle's TASK.md.
# --check only tests. --try runs a few harmless commands and isn't shown the task. MODEL and EFFORT can be set; TOKEN_FILE is needed except for --check.
set -euo pipefail; umask 077; here=$(cd "$(dirname "$0")" && pwd); role=$1; bundle=$2; s=$3; how=${4:-new}; mkdir -p "$s"
out="$s/check-$(date -u +%Y%m%dT%H%M%SZ).txt"
env -u TOKEN_FILE "$here/box.sh" "$role" "$bundle" "$s" bash -s "$role" < "$here/check_box.sh" | tee "$out"
[ "$how" != --check ] || exit 0
[ -s "${TOKEN_FILE:?set TOKEN_FILE, see gateway.py}" ] || { echo 'the token file is empty'; exit 1; }
more=(); log="$s/transcript.jsonl"; case $how in
  new) [ ! -e "$log" ] || { echo "has run already: $s"; exit 1; }; prompt=$(cat "$bundle/TASK.md");;
  --continue) prompt='The session was cut off. Go on from where you were; your log in /work has what you did.'; [ -z "${5:-}" ] || prompt=$(cat "$5"); more=(--continue);;
  --try) prompt='Run these commands and show their output, then stop: python3 --version; ls /bundle | wc -l; touch /work/try && rm /work/try && echo written; [ ! -e /relay ] || { [ -w /relay/in.git/refs ] && echo relay; }'; log="$s/try.jsonl"; more=(--no-session-persistence);;
  *) echo "unknown: $how"; exit 1;; esac
"$here/box.sh" "$role" "$bundle" "$s" /app/claude -p "$prompt" "${more[@]}" --model "${MODEL:-claude-opus-5-6}" --effort "${EFFORT:-high}" --safe-mode --setting-sources '' --strict-mcp-config --disable-slash-commands \
  --tools 'Bash,Read,Write,Edit,Glob,Grep' --allowedTools 'Bash,Read,Write,Edit,Glob,Grep' --permission-mode dontAsk --output-format stream-json --verbose < /dev/null >> "$log" 2>> "$s/stderr.txt"
