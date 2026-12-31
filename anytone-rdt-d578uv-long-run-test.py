#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests the place where the long runs are made: anytone-rdt-d578uv-long-run-test.py BUNDLE

Looks whether there is a network, whether BUNDLE and the scripts can't be written to, and whether anything of the machine's environment is seen. Exit code 0 if all is as it should be.
"""
import os, socket, sys

bad = 0
def say(what, good):
    global bad
    bad += not good
    print(('ok    ' if good else 'WRONG ') + what)

say('Python ' + sys.version.split()[0], sys.version.startswith('3.14.4 '))
say('no network interface but lo', [n for _, n in socket.if_nameindex()] == ['lo'])
for where in (sys.argv[1], os.path.dirname(os.path.abspath(__file__))):
    try:
        open(os.path.join(where, 'written'), 'w').close()
        say(where + ' is read-only', False)
    except OSError:
        say(where + ' is read-only', True)
say('no key and no token in the environment', not [k for k in os.environ if 'KEY' in k or 'TOKEN' in k or k.startswith('GITHUB')])
files = sum(len(f) for _, _, f in os.walk(sys.argv[1]))
print(files, 'files in the bundle;', os.cpu_count(), 'cores')
print('this line has to be in the encrypted file and not in the log', file=sys.stderr)
sys.exit(bool(bad))
