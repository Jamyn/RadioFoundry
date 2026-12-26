#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# start.sh <open bundle> <session folder> [--continue]: the derivation session. MODEL and EFFORT can be set; TOKEN_FILE is needed.
# start.sh <open bundle> <session folder> --try: a few harmless commands, to see that the token and the tools work. It isn't shown the task.
set -euo pipefail; umask 077; here=$(cd "$(dirname "$0")" && pwd); bundle=$1; s=$2; how=${3:-new}
[ -s "${TOKEN_FILE:?set TOKEN_FILE to the file with the token of claude setup-token}" ] || { echo 'the token file is empty'; exit 1; }
[ "$how" = --continue ] || [ ! -e "$s" ] || { echo "exists already: $s"; exit 1; }
more=(); case $how in new) prompt=$(cat "$here/PROMPT.md");; --continue) prompt='The session was cut off. Go on from where you were; LOG.md has what you did.'; more=(--continue);;
  --try) prompt='Run these three commands and show their output, then stop: python3 --version; ls /bundle | wc -l; touch /work/try && ls -l /work/try';; *) echo "unknown: $how"; exit 1;; esac
env -u TOKEN_FILE "$here/box.sh" "$bundle" "$s" bash -s < "$here/check_box.sh" | tee -a "$s.check.txt"; mv "$s.check.txt" "$s/check-$(date -u +%Y%m%dT%H%M%SZ).txt"
"$here/box.sh" "$bundle" "$s" /app/claude -p "$prompt" "${more[@]}" --model "${MODEL:-claude-opus-5-6}" --effort "${EFFORT:-high}" --safe-mode --setting-sources '' --strict-mcp-config --disable-slash-commands \
  --tools 'Bash,Read,Write,Edit,Glob,Grep' --allowedTools 'Bash,Read,Write,Edit,Glob,Grep' --permission-mode dontAsk --output-format stream-json --verbose < /dev/null >> "$s/transcript.jsonl" 2>> "$s/stderr.txt"
