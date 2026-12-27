# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""pilot.py <program> <output folder> <what>: tries the actions that the plan needs. Its files are not samples: it prints their hash and size and deletes them."""
import importlib, os, sys, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); L = importlib.import_module('anytone-rdt-d578uv-look'); C = L.C; W = L.W; F = L.F; T = C.T
D = os.environ.get('RUNNER_TEMP', '.') + '\\pilot'
def say(*a): print(*a, flush=True)
def saved(c, name): p = f'{D}\\{name}.rdt'; c.save(p); say(name, L.digest(p)); return p
def exported(c, name):
    c.exports(f'{D}\\{name}'); os.makedirs(f'{c.out}/{name}', exist_ok=True)
    for f in sorted(os.listdir(f'{D}\\{name}')): L.export(f'{D}\\{name}\\{f}', f'{c.out}/{name}/{f}.txt')
def one(c, name, values, row=1):
    """one record or window with these values"""
    w = c.open(name, row)
    for label, v in values:
        said = c.put(w, name, label, v)
        if said: say(name, label, 'says', said)
    c.keep('put-' + name); say(name, row, 'ok', c.ok(w))
def p_records(c):
    """one more record in every list, by window"""
    say('options', c.options(L.ALL)); saved(c, 'start')
    one(c, 'radioid', [('Radio ID', '1234561'), ('Radio ID Name', 'PILOT ID 1')]); one(c, 'contact', [('Name', 'PILOT TG 2'), ('Call Type', 0), ('TG/DMR ID', '4660'), ('Call Alert', 1)], 2)
    one(c, 'sms', [('Content', 'Pilot message one')]); one(c, 'code', [('Encryption Id', '1A2B'), ('Encryption Key', '3C4D')]); one(c, 'book', [('Number', '5551'), ('Name', 'PILOT BOOK')])
    one(c, 'digital', [('Name', 'PILOT PERSON'), ('TG/DMR ID', '1234567'), ('City', 'Nowhere'), ('Repeater Number', 'ZZ0ZZZ'), ('State/Prov', 'NoState'), ('Country', 'NoLand'), ('Remarks', 'none')])
    one(c, 'offset', [('Offset Frequency[MHz]', '0.60000')]); one(c, 'fm', [('Frequency[MHz]', '99.50')], 2); one(c, 'am', [('Frequency[MHz]', '120.50000'), ('Name', 'PILOT AIR')], 2)
    one(c, 'roamch', [('Receive Frequency', '441.00000'), ('Transmit Frequency', '446.00000'), ('Name', 'PILOT ROAM')], 2)
    for name in ('zone', 'scan', 'group'):
        w = c.open(name); label = {'zone': 'Zone Name', 'scan': 'Scan List Name', 'group': 'Receive Group Name'}[name]; c.put(w, name, label, 'PILOT ' + name.upper())
        for _ in range(2): c.button(w, '>>')
        time.sleep(0.3); c.keep('put-' + name); say(name, 'ok', c.ok(w))
    p = saved(c, 'records'); exported(c, 'records'); c.load(p); exported(c, 'records-opened'); saved(c, 'records-again')
def p_grid(c):
    """what the lists offer: right click, Delete key, menus"""
    saved(c, 'start'); c.node('Channel'); time.sleep(0.4); c.cell(1, double=False); time.sleep(0.3); c.keep('one-click'); x0, y0, _, _ = W.rect(c.grid)
    c.mouse(x0 + 25, y0 + 45, right=True); time.sleep(0.6); c.keep('right-click-number'); C.press('esc'); time.sleep(0.2); c.mouse(x0 + 105, y0 + 45, right=True); time.sleep(0.6); c.keep('right-click-cell'); C.press('esc')
    c.cell(2, double=False); C.press('delete'); time.sleep(0.6); c.keep('delete-key'); say('delete key says', [W.text(h) for w in c.windows() for h in W.kids(w)])
def main():
    exe, out, what = sys.argv[1:4]; os.makedirs(out, exist_ok=True); os.makedirs(D, exist_ok=True); sys.stdout = L.Tee(open(out + '/said.txt', 'w', encoding='utf-8')); say('screen:', C.screen(1920, 1080)); c = C.Cps(exe, out)
    def late(): say('too late: stopped by the clock'); W.shot(out + '/too-late.png'); c.p.kill(); os._exit(4)
    clock = threading.Timer(600, late); clock.daemon = True; clock.start()
    try: globals()['p_' + what.split('-')[0]](c, *what.split('-')[1:])
    except C.Terms as e: say('terms are shown in', e); sys.exit(3)
    except Exception: traceback.print_exc(file=sys.stdout); c.keep('failed'); sys.exit(1)
    finally:
        c.close()
        for d, _, fs in os.walk(D):
            for f in fs: os.remove(os.path.join(d, f))
if __name__ == '__main__': main()
