#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# box.sh <role> <bundle> <session folder> <command...>: runs a command in the container of one clean role.
# In it: the commands of the packages in tools.txt (for the reader's author also Node and a C compiler), libraries, Claude Code, the role's bundle (read only) as /bundle, an empty /work and, for the planner,
# /relay. Claude Code's own sandbox is off: this container does its work, and that one makes /relay read only. No network: port 8080 leads to gateway.py, which adds the model token from the file in $TOKEN_FILE. The container only has a placeholder.
set -euo pipefail; export LC_ALL=C
here=$(cd "$(dirname "$0")" && pwd); role=$1; bundle=$(realpath "$2"); mkdir -p "$3"; s=$(realpath "$3"); shift 3
[ "$(cat "$bundle/ROLE")" = "$role" ] || { echo "not the bundle of $role: $bundle"; exit 1; }
(cd "$bundle" && sha256sum -c --quiet SHA256SUMS)
[ -z "$(cd "$bundle" && find . ! -type d ! -name SHA256SUMS | sed 's/^..//' | sort | comm -3 - <(cut -c67- SHA256SUMS | sort))" ] || { echo "files that aren't in SHA256SUMS"; exit 1; }
claude=$(realpath "${CLAUDE_BIN:-$(command -v claude)}"); umask 077; mkdir -p "$s"/{work,config,calls}; run=$(mktemp -d)
printf 'box:x:%s:%s::/config:/bin/bash\n' "$(id -u)" "$(id -g)" > "$run/passwd"; printf 'box:x:%s:\n' "$(id -g)" > "$run/group"; echo '127.0.0.1 localhost' > "$run/hosts"
mkdir "$run/bin"; for p in $(cat "$here/tools.txt"); do dpkg -L "$p" 2>/dev/null || true; done | grep -E '^(/usr)?/bin/[^/]+$' | sed 's|^/bin|/usr/bin|' | sort -u | while read -r f; do [ ! -e "$f" ] || cp -P "$f" "$run/bin/"; done
ln -sf bash "$run/bin/sh"; [ -e "$run/bin/awk" ] || ln -s gawk "$run/bin/awk"
if [ "$role" = reader ]; then   # the site's tests need Node and a C compiler
  cp "$(realpath "$(command -v node)")" "$run/bin/node"; for p in gcc gcc-x86-64-linux-gnu $(dpkg-query -W -f '${Package}\n' 'gcc-[0-9]*' 'cpp-[0-9]*' 2>/dev/null | grep -v base) binutils binutils-x86-64-linux-gnu; do dpkg -L "$p" 2>/dev/null || true; done | grep -E '^(/usr)?/bin/[^/]+$' | sort -u | while read -r f; do [ ! -e "$f" ] || cp -P "$f" "$run/bin/"; done; ln -sf gcc "$run/bin/cc"
fi
python3 -I "$here/gateway.py" "$run/gw.sock" "$s/calls" & gw=$!; trap 'kill $gw 2>/dev/null; rm -rf "$run"' EXIT
for _ in $(seq 50); do [ -S "$run/gw.sock" ] && break; sleep 0.1; done
{ date -u; echo "role $role"; "$claude" --version; (cd "$here" && find . -maxdepth 1 -type f | sort | xargs sha256sum); sha256sum "$bundle/SHA256SUMS" | cut -c1-64; } >> "$s/setup.txt"
relay=(); [ "$role" != planner ] || relay=(--bind "$s/in.git" /relay/in.git --ro-bind "$s/out.git" /relay/out.git)
vars=(--clearenv --setenv PATH /usr/bin --setenv HOME /config --setenv CLAUDE_CONFIG_DIR /config --setenv LANG C.UTF-8 --setenv TERM "${TERM:-dumb}" \
  --setenv ANTHROPIC_BASE_URL http://127.0.0.1:8080 --setenv CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC 1 --setenv CLAUDE_CODE_DISABLE_AUTO_MEMORY 1 --setenv ENABLE_CLAUDEAI_MCP_SERVERS false \
  --setenv ENABLE_TOOL_SEARCH false --setenv DISABLE_AUTOUPDATER 1 --setenv CLAUDE_CODE_SUBPROCESS_ENV_SCRUB 0 --setenv CLAUDE_CODE_OAUTH_TOKEN sk-ant-oat01-placeholder \
  --setenv BASH_DEFAULT_TIMEOUT_MS 600000 --setenv BASH_MAX_TIMEOUT_MS 10800000)
lib=(); cc=(); [ "$role" != reader ] || cc=(/usr/include /usr/lib/gcc /usr/libexec/gcc); for d in "${cc[@]}" /usr/lib/cargo/bin/coreutils /usr/lib/x86_64-linux-gnu /usr/lib/python3.14 /usr/lib/git-core /usr/lib/locale /usr/lib/file /usr/share/git-core /usr/share/misc /usr/share/file /usr/share/poppler /usr/share/zoneinfo /usr/share/terminfo; do [ ! -e $d ] || lib+=(--ro-bind $d $d); done
env -i /usr/bin/bwrap "${vars[@]}" --unshare-all --die-with-parent --new-session --hostname box \
  --ro-bind "$run/bin" /usr/bin "${lib[@]}" --ro-bind /usr/lib64 /usr/lib64 --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp \
  --ro-bind "$run/passwd" /etc/passwd --ro-bind "$run/group" /etc/group --ro-bind "$run/hosts" /etc/hosts --ro-bind /etc/ld.so.cache /etc/ld.so.cache --ro-bind-try /etc/alternatives /etc/alternatives \
  --ro-bind "$claude" /app/claude --ro-bind "$run/gw.sock" /run/gw.sock --ro-bind "$bundle" /bundle "${relay[@]}" --bind "$s/work" /work --bind "$s/config" /config --chdir /work \
  /bin/bash -c 'socat TCP-LISTEN:8080,bind=127.0.0.1,fork,reuseaddr UNIX-CONNECT:/run/gw.sock & for i in $(seq 50); do (exec 3<>/dev/tcp/127.0.0.1/8080) 2>/dev/null && break; sleep 0.1; done; "$@"' box "$@"
