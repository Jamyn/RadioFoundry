#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# box.sh <open bundle> <session folder> <command...>: runs a command in the container of PLAN.md section 3.
# In it: the system's programs, Claude Code, the open bundle (read only) as /bundle, and an empty /work. No network; port 8080 leads to gateway.py.
# The session folder keeps /work, the transcript and every model call. The model token comes from the file in $TOKEN_FILE.
set -euo pipefail; export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd); bundle=$(realpath "$1"); mkdir -p "$2"; s=$(realpath "$2"); shift 2
[ -f "$bundle/SHA256SUMS" ] && [ "$(basename "$bundle")" = open ] || { echo "not the open bundle: $bundle"; exit 1; }
(cd "$bundle" && sha256sum -c --quiet SHA256SUMS)
[ -z "$(cd "$bundle" && find . -type f ! -name SHA256SUMS | sed 's/^..//' | sort | comm -3 - <(cut -c67- SHA256SUMS | sort))" ] || { echo "files that aren't in SHA256SUMS"; exit 1; }
claude=$(realpath "${CLAUDE_BIN:-$(command -v claude)}"); umask 077; mkdir -p "$s"/{work,config,calls}; run=$(mktemp -d)
printf 'derive:x:%s:%s::/config:/bin/bash\n' "$(id -u)" "$(id -g)" > "$run/passwd"; printf 'derive:x:%s:\n' "$(id -g)" > "$run/group"; echo '127.0.0.1 localhost' > "$run/hosts"
python3 -I "$here/gateway.py" "$run/gw.sock" "$s/calls" & gw=$!; trap 'kill $gw 2>/dev/null; rm -rf "$run"' EXIT
for _ in $(seq 50); do [ -S "$run/gw.sock" ] && break; sleep 0.1; done
{ date -u; "$claude" --version; sha256sum "$claude" "$bundle/SHA256SUMS" "$here"/*.*; } >> "$s/setup.txt"
hide=(); for d in /usr/local /usr/src /usr/share/doc /usr/share/gnuradio /usr/games; do [ -d $d ] && hide+=(--tmpfs $d); done
token=(); [ -z "${TOKEN_FILE:-}" ] || token=(--setenv CLAUDE_CODE_OAUTH_TOKEN "$(cat "$TOKEN_FILE")")
exec 9< <(printf '%s\0' --clearenv --setenv PATH /usr/bin --setenv HOME /config --setenv CLAUDE_CONFIG_DIR /config --setenv LANG C.UTF-8 --setenv TERM "${TERM:-dumb}" \
  --setenv ANTHROPIC_BASE_URL http://127.0.0.1:8080 --setenv CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC 1 --setenv CLAUDE_CODE_DISABLE_AUTO_MEMORY 1 --setenv ENABLE_CLAUDEAI_MCP_SERVERS false \
  --setenv ENABLE_TOOL_SEARCH false --setenv DISABLE_AUTOUPDATER 1 --setenv CLAUDE_CODE_SUBPROCESS_ENV_SCRUB "${SCRUB:-1}" "${token[@]}")   # not on the command line, where other programs could read the token
bwrap --args 9 --unshare-all --die-with-parent --new-session --hostname derive \
  --ro-bind /usr /usr "${hide[@]}" --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp \
  --ro-bind "$run/passwd" /etc/passwd --ro-bind "$run/group" /etc/group --ro-bind "$run/hosts" /etc/hosts --ro-bind /etc/ld.so.cache /etc/ld.so.cache --ro-bind-try /etc/alternatives /etc/alternatives \
  --ro-bind "$claude" /app/claude --ro-bind "$run/gw.sock" /run/gw.sock --ro-bind "$bundle" /bundle --bind "$s/work" /work --bind "$s/config" /config --chdir /work \
  /bin/bash -c 'socat TCP-LISTEN:8080,bind=127.0.0.1,fork,reuseaddr UNIX-CONNECT:/run/gw.sock & for i in $(seq 50); do (exec 3<>/dev/tcp/127.0.0.1/8080) 2>/dev/null && break; sleep 0.1; done; "$@"' box "$@"
