#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# wait.sh [commit]: waits until the relay has brought back what the commit's runs made, and puts it in /work/output/<commit>. Default: the last commit of /work/repo.
set -euo pipefail; c=$(git -C /work/repo rev-parse --short=12 "${1:-HEAD}")
[ -d /work/output/.git ] || git clone -q -b output /relay/out.git /work/output 2>/dev/null || true
until git -C /work/output pull -q --ff-only 2>/dev/null && [ -f "/work/output/$c/state.txt" ]; do sleep 10; [ -d /work/output/.git ] || git clone -q -b output /relay/out.git /work/output 2>/dev/null || true; done
cat "/work/output/$c/state.txt"; find "/work/output/$c" -type f | sort
