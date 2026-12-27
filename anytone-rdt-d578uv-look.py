# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""look.py <program> <output folder> <what>: opens windows of the CPS one after another and writes them down. It saves nothing. Texts and pictures go to the folder, not to the log."""
import re, importlib, os, sys, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); C = importlib.import_module('anytone-rdt-d578uv-cps'); W = C.W; F = C.F
import hashlib
def digest(path): d = open(path, 'rb').read(); return f'{len(d)} bytes, SHA-256 {hashlib.sha256(d).hexdigest()}'
def files(since):
    out = []
    for root in ('C:\\Anytone', os.environ['USERPROFILE'] + '\\Documents', os.environ['RUNNER_TEMP'] + '\\x'):
        for d, _, fs in os.walk(root): out += [os.path.join(d, f) for f in fs if os.path.getmtime(os.path.join(d, f)) > since]
    return out
def export(path, to):
    """a CSV export for the view: text only. Bytes that aren't text become '?', and their number is told"""
    d = open(path, 'rb').read(); clean = bytes(b if b in (9, 10, 12, 13) or b > 31 and b != 127 else 63 for b in d); n = sum(a != b for a, b in zip(d, clean)); open(to, 'wb').write(clean)
    if n: print('not text in', os.path.basename(path) + ':', n, 'bytes')
def folder(): d = os.environ['RUNNER_TEMP'] + '\\x'; os.makedirs(d, exist_ok=True); return d
def channel(c, row=1): c.node('Channel'); c.line(row); return c.popup()
def x_text(c):
    """typing into a text box, copying it back, saving, opening and reading again"""
    d = folder(); c.save(d + '\\a.rdt'); print('a:', digest(d + '\\a.rdt')); c.save(d + '\\a2.rdt'); print('a2:', digest(d + '\\a2.rdt'))
    w = channel(c); c.at(w, 260, 45); C.press('ctrl', 'a'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.2); print('copied: ctrl+a', C.clipboard() == 'Channel 1')
    C.type_text('PILOT NAME 1'); time.sleep(0.2); C.press('ctrl', 'a'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.2); print('copied back:', C.clipboard() == 'PILOT NAME 1'); c.at(w, 326, 81); c.keep('typed')
    c.button(w, 'OK'); time.sleep(0.7); c.keep('after-ok'); print('box:', c.said()); c.save(d + '\\b.rdt'); print('b:', digest(d + '\\b.rdt'))
    c.menu(3); time.sleep(0.7); c.keep('before-open'); c.file(d + '\\a.rdt'); time.sleep(2); c.keep('opened-a'); print('box:', c.said(), 'alive', c.alive()); c.save(d + '\\a3.rdt'); print('a3:', digest(d + '\\a3.rdt'))
    c.menu(3); c.file(d + '\\b.rdt'); time.sleep(2); print('box:', c.said()); w = channel(c); c.keep('opened-b'); c.shut(); c.save(d + '\\b2.rdt'); print('b2:', digest(d + '\\b2.rdt'))
def x_export(c):
    """what the export writes"""
    d = folder(); c.save(d + '\\a.rdt'); c.menu(39); w = c.popup(); c.button(w, 'Export All(Default CSV FileName)'); c.file(d + '\\all.LST'); c.box('Export &All', 'Yes'); time.sleep(5); c.keep('all'); print('box:', c.said()); c.shut()
    for f in sorted(os.listdir(d)): print('new file:', f, os.path.getsize(d + '\\' + f))
    for f in os.listdir(d):
        if f.lower().endswith(('.csv', '.lst')): export(d + '\\' + f, f'{c.out}/export-{f}.txt')
    c.menu(38); c.box('new version CPS', 'OK'); c.popup(); c.keep('import')
TABS = ['Work Mode', 'BT', 'STE', 'AM/FM', 'Power Save', 'Key Function', 'Other', 'Digital Func', 'Power-on', 'Alert Tone', 'Display', 'GPS/Ranging', 'VFO Scan', 'Auto repeater', 'Record', 'Volume/Audio', 'Alert Tone 1']
ALL = ('gps', 'bluetooth', 'record', 'aprs', 'aprsrx', 'am', 'handset')
def sheet(rows, columns_of=40):
    """pictures of equal size below each other, in columns"""
    w, h = rows[0].w, rows[0].h; cols = [rows[i:i + columns_of] for i in range(0, len(rows), columns_of)]; blank = b'\xff\0\xff' * w; lines = []
    for r in range(len(cols[0])):
        for y in range(h): lines.append(b'\xff\0\0'.join(k[r].rgb[y * w * 3:(y + 1) * w * 3] if r < len(k) else blank for k in cols))
    return W.png(len(lines[0]) // 3, len(lines), b''.join(lines))
def copied(): C.press('ctrl', 'a'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.07); return C.clipboard()
SO_FAR = []
def probe(c, w, f):
    """what a text box keeps of long, wrong and foreign input, in the box and after leaving it"""
    out = []; c.focus(w, f); time.sleep(0.1); first = copied(); out.append(('start', first))
    for name, t in (('digits', '1234567890' * 4), ('letters', 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnop'), ('signs', '.,-+*#/@ _;:"\'()<>&%'), ('accents', '\u00e9\u00df\u00d1\u0416\u4e2d\u0395')):
        SO_FAR[:] = [name] + out; c.focus(w, f); C.press('ctrl', 'a'); C.press('delete'); C.type_text(t); time.sleep(0.05); got = copied(); C.press('tab'); time.sleep(0.12); boxes = c.said(); c.focus(w, f); boxes += c.said(); out.append((name, got, 'left', copied(), boxes))
    C.press('ctrl', 'a'); C.press('delete'); C.type_text(first or ''); C.press('tab'); time.sleep(0.1); out.append(('end', c.said())); return out
def survey(c, w, name, title, texts=True, again=None, skip=()):
    """writes down every field of a window. again() starts the CPS anew and gives the window, when some input made the CPS close itself"""
    print('window', name)
    if title not in W.text(w): raise C.Stop(f'another window: {W.text(w)}')
    p = c.picture(w); fs = F.fields(p); open(f'{c.out}/{name}.png', 'wb').write(W.png(p.w, p.h, p.rgb))
    with open(f'{c.out}/{name}.txt', 'w', encoding='utf-8') as o:
        o.write(f'{W.text(w)!r} {W.rect(w)} {len(fs)} fields\n')
        for n, f in sorted(enumerate(fs), key=lambda k: k[1][0] in ('text', 'area')):
            try:
                if f[1:3] in skip: o.write(f'{n} {f} not stepped through\n')
                elif f[0] == 'combo':
                    rows = c.walk(w, f); o.write(f'{n} {f} choices={len(rows)}\n'); open(f'{c.out}/{name}-{n:03}.png', 'wb').write(sheet(rows))
                elif f[0] in ('text', 'area') and texts: SO_FAR.clear(); o.write(f'{n} {f} {probe(c, w, f)}\n')
                else: o.write(f'{n} {f}\n')
                boxes = c.said()
                if boxes: o.write(f'    said: {boxes}\n')
            except C.Stop as e:
                time.sleep(1)
                if c.alive() or not again: raise
                o.write(f'{n} {f} the CPS closed itself; before that: {SO_FAR}\n'); print('the CPS closed itself at field', n, 'exit code', c.p.poll()); w = again()
            o.flush()
    C.press('tab'); time.sleep(0.2); q = c.picture(w); open(f'{c.out}/{name}-end.png', 'wb').write(W.png(q.w, q.h, q.rgb)); print('surveyed', name, len(fs), 'fields')
T = C.T; PLACES = T.PLACES
place = C.Cps.open
LISTS = {'friend', 'scan', 'group', 'zone', 'roamzone', 'hotkey'}       # their text-like fields are lines of a list
def s_windows(c, *names):
    for name in names: survey(c, place(c, name), name, PLACES[name][2], name not in LISTS, lambda: (c.restart(ALL), place(c, name))[1]); c.shut()
def s_tabs(c, a, b):
    w = place(c, 'optional')
    for i in range(int(a), int(b)): c.tab(w, TABS[i]); survey(c, w, f'tab-{i:02}', 'Optional Setting')
def s_inner(c, name, *clicks):
    """a window with tabs of its own: the other tabs, by the place of their labels"""
    w = place(c, name)
    for n in clicks: x, y = map(int, n.split('.')); c.at(w, x, y); time.sleep(0.3); survey(c, w, f'{name}-at-{x}', PLACES[name][2], name not in LISTS, lambda: (c.restart(ALL), place(c, name), c.at(c.popup(), x, y), c.popup())[3])
def s_analog(c, kind):
    """the channel window with another channel type: its analog half"""
    w = place(c, 'channel'); f = [x for x in F.fields(c.picture(w)) if x[0] == 'combo'][0]; c.choose(w, f, int(kind), 4); C.press('tab'); time.sleep(0.3); survey(c, w, f'channel-type-{kind}', 'Channel Information Edit', texts=False, skip={(165, 516), (165, 540)})
class Tee:
    """what is printed goes to a file of the encrypted view. The log is public: it gets lines with a hash that this script made, and nothing that the CPS said or exported"""
    HASH = re.compile(r'^[\w .:-]+ \d+ bytes, SHA-256 [0-9a-f]{64}$')
    def __init__(s, f): s.f, s.o, s.rest = f, sys.stdout, ''
    def write(s, t):
        s.f.write(t); s.f.flush(); s.rest += t; *lines, s.rest = s.rest.split('\n')
        for x in lines:
            if s.HASH.match(x): s.o.write(x + '\n')
    def flush(s): s.o.flush()
def main():
    exe, out, what = sys.argv[1:4]; os.makedirs(out, exist_ok=True); sys.stdout = Tee(open(out + '/said.txt', 'w', encoding='utf-8')); print('screen:', C.screen(1920, 1080)); c = C.Cps(exe, out)
    def late(): print('too late: stopped by the clock'); W.shot(out + '/too-late.png'); c.p.kill(); os._exit(4)
    clock = threading.Timer(600, late); clock.daemon = True; clock.start()
    try:
        if what.startswith('x-'): globals()[what.replace('-', '_')](c)
        elif what.startswith('s-'): print('options:', c.options(ALL)); c.keep('main'); globals()['s_' + what.split('-')[1]](c, *what.split('-')[2:])
    except C.Terms as e: print('terms are shown in', e); sys.exit(3)
    except Exception: traceback.print_exc(file=sys.stdout); c.keep('failed'); sys.exit(1)
    finally: c.close(); sys.stdout.flush()
if __name__ == '__main__': main()
