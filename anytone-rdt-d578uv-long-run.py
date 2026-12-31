#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The long runs of the self-test, the controls and the tests of the check, on a machine of GitHub.

    anytone-rdt-d578uv-long-run.py list                lists the runs for the workflow
    anytone-rdt-d578uv-long-run.py fetch NAME FOLDER    gets the encrypted packages of a run
    anytone-rdt-d578uv-long-run.py unpack NAME FOLDER BUNDLE    decrypts them (key in PACKAGE_KEY) and compares every file with SHA256SUMS

The runs and packages are in anytone-rdt-d578uv-long-runs.json. The packages are parts of one encrypted tar in a draft release. A run may have several packages: a later one replaces files of an earlier one, and what the last SHA256SUMS doesn't name is taken away.
Nothing of a sample is printed, also not a file name: the log is public.
"""
import hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(open(os.path.join(HERE, 'anytone-rdt-d578uv-long-runs.json')))

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def parts(name):
    run = next(r for r in PLAN['runs'] if r['name'] == name)
    return [(p, PLAN['packages'][p]) for p in run['packages']]

def fetch(name, folder):
    os.makedirs(folder, exist_ok=True)
    repo = os.environ['GITHUB_REPOSITORY']
    said = subprocess.run(['gh', 'api', '--paginate', f'repos/{repo}/releases', '--jq', '.[]|select(.draft)|.assets[]|[.name,.id]|@tsv'], check=True, capture_output=True, text=True).stdout
    ids = dict(line.split('\t') for line in said.splitlines())
    for _, package in parts(name):
        for part, want in package['parts'].items():
            to = os.path.join(folder, part)
            with open(to, 'wb') as f:
                subprocess.run(['gh', 'api', '-H', 'Accept: application/octet-stream', f'repos/{repo}/releases/assets/{ids[part]}'], check=True, stdout=f)
            if sha(to) != want:
                sys.exit(f'{part}: another SHA-256 than in the list')
            print(part, os.path.getsize(to), 'bytes, SHA-256 as in the list')

def unpack(name, folder, bundle):
    os.makedirs(bundle)
    for title, package in parts(name):
        cat = subprocess.Popen(['cat'] + [os.path.join(folder, p) for p in package['parts']], stdout=subprocess.PIPE)
        ssl = subprocess.Popen(['openssl', 'enc', '-d', '-aes-256-cbc', '-pbkdf2', '-iter', '200000', '-pass', 'env:PACKAGE_KEY'], stdin=cat.stdout, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        env = {k: v for k, v in os.environ.items() if k != 'PACKAGE_KEY'}
        tar = subprocess.run(['tar', '-xzf', '-', '-C', bundle], stdin=ssl.stdout, stderr=subprocess.DEVNULL, env=env)
        cat.stdout.close(); ssl.stdout.close()
        if cat.wait() or ssl.wait() or tar.returncode:
            sys.exit(f'{title}: could not be unpacked')
        for p in package['parts']:
            os.remove(os.path.join(folder, p))
    table = os.path.join(bundle, 'SHA256SUMS')
    if sha(table) != package['list']:
        sys.exit('SHA256SUMS is another one than in the list')
    want = {}
    for line in open(table, encoding='utf-8'):
        digest, path = line.rstrip('\n').split(None, 1)
        want[os.path.normpath(path.lstrip('*'))] = digest
    away = wrong = right = 0
    for at, _, files in os.walk(bundle):
        for f in files:
            path = os.path.relpath(os.path.join(at, f), bundle)
            if path == 'SHA256SUMS':
                continue
            if path not in want:
                os.remove(os.path.join(at, f)); away += 1
            elif sha(os.path.join(at, f)) == want.pop(path):
                right += 1
            else:
                wrong += 1
    print(f'{right} files as in SHA256SUMS, {wrong} different, {len(want)} missing, {away} taken away because the list does not name them')
    if wrong or want:
        sys.exit(1)

if __name__ == '__main__':
    if sys.argv[1] == 'list':
        print('matrix=' + json.dumps({'include': [{'name': r['name'], 'command': ' '.join(r['command'])} for r in PLAN['runs']]}))
    else:
        {'fetch': fetch, 'unpack': unpack}[sys.argv[1]](*sys.argv[2:])
