# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Reads and works windows from outside, with Windows' own messages only: no debugger, and no look at another program's memory."""
import ctypes, re, struct, time, zlib
from ctypes import wintypes as T
if not hasattr(ctypes, 'windll'): raise ImportError('Windows only')
U = ctypes.WinDLL('user32', use_last_error=True); G = ctypes.WinDLL('gdi32'); K = ctypes.WinDLL('kernel32')
LRESULT = ctypes.c_ssize_t; ENUM = ctypes.WINFUNCTYPE(T.BOOL, T.HWND, T.LPARAM)
def _f(lib, name, res, *args): f = getattr(lib, name); f.restype = res; f.argtypes = args; return f
_f(U, 'EnumWindows', T.BOOL, ENUM, T.LPARAM); _f(U, 'EnumChildWindows', T.BOOL, T.HWND, ENUM, T.LPARAM)
_f(U, 'SendMessageTimeoutW', LRESULT, T.HWND, T.UINT, T.WPARAM, ctypes.c_void_p, T.UINT, T.UINT, ctypes.POINTER(ctypes.c_size_t))
_f(U, 'PostMessageW', T.BOOL, T.HWND, T.UINT, T.WPARAM, T.LPARAM); _f(U, 'GetClassNameW', ctypes.c_int, T.HWND, T.LPWSTR, ctypes.c_int)
for n in ('IsWindowVisible', 'IsWindowEnabled', 'IsWindow', 'SetForegroundWindow', 'UpdateWindow'): _f(U, n, T.BOOL, T.HWND)
_f(U, 'GetWindowRect', T.BOOL, T.HWND, ctypes.POINTER(T.RECT)); _f(U, 'GetClientRect', T.BOOL, T.HWND, ctypes.POINTER(T.RECT)); _f(U, 'GetDlgCtrlID', ctypes.c_int, T.HWND); _f(U, 'GetParent', T.HWND, T.HWND)
_f(U, 'GetWindow', T.HWND, T.HWND, T.UINT); _f(U, 'GetWindowLongW', T.LONG, T.HWND, ctypes.c_int); _f(U, 'GetWindowThreadProcessId', T.DWORD, T.HWND, ctypes.POINTER(T.DWORD))
_f(U, 'GetMenu', T.HMENU, T.HWND); _f(U, 'GetSubMenu', T.HMENU, T.HMENU, ctypes.c_int); _f(U, 'GetMenuItemCount', ctypes.c_int, T.HMENU); _f(U, 'GetMenuItemID', T.UINT, T.HMENU, ctypes.c_int)
_f(U, 'GetMenuStringW', ctypes.c_int, T.HMENU, T.UINT, T.LPWSTR, ctypes.c_int, T.UINT); _f(U, 'GetMenuState', T.UINT, T.HMENU, T.UINT, T.UINT)
_f(U, 'GetDC', T.HDC, T.HWND); _f(U, 'ReleaseDC', ctypes.c_int, T.HWND, T.HDC); _f(U, 'GetForegroundWindow', T.HWND); _f(U, 'WindowFromPoint', T.HWND, T.POINT); _f(U, 'ClientToScreen', T.BOOL, T.HWND, ctypes.POINTER(T.POINT))
_f(G, 'CreateCompatibleDC', T.HDC, T.HDC); _f(G, 'CreateCompatibleBitmap', T.HBITMAP, T.HDC, ctypes.c_int, ctypes.c_int); _f(G, 'SelectObject', T.HGDIOBJ, T.HDC, T.HGDIOBJ)
_f(G, 'BitBlt', T.BOOL, T.HDC, *[ctypes.c_int]*4, T.HDC, ctypes.c_int, ctypes.c_int, T.DWORD); _f(G, 'DeleteObject', T.BOOL, T.HGDIOBJ); _f(G, 'DeleteDC', T.BOOL, T.HDC)
_f(G, 'GetDIBits', ctypes.c_int, T.HDC, T.HBITMAP, T.UINT, T.UINT, ctypes.c_void_p, ctypes.c_void_p, T.UINT)
class NoAnswer(Exception): pass
def send(h, m, w=0, l=0, ms=20000):
    r = ctypes.c_size_t()
    if not U.SendMessageTimeoutW(h, m, w, l, 2, ms, ctypes.byref(r)): raise NoAnswer(f'message {m:#x}')
    v = r.value; return v - (1 << 64) if v >> 63 else v
def signed(v): v &= 0xffffffff; return v - (1 << 32) if v >> 31 else v
def post(h, m, w=0, l=0): return U.PostMessageW(h, m, w, l)
def cls(h): b = ctypes.create_unicode_buffer(256); U.GetClassNameW(h, b, 256); return b.value
def text(h):
    try:
        n = send(h, 0x0E); b = ctypes.create_unicode_buffer(n + 2); send(h, 0x0D, n + 1, ctypes.cast(b, ctypes.c_void_p).value); return b.value
    except NoAnswer: return ''
def set_text(h, s): b = ctypes.create_unicode_buffer(s); return send(h, 0x0C, 0, ctypes.cast(b, ctypes.c_void_p).value)
def pid(h): p = T.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(p)); return p.value
def rect(h): r = T.RECT(); U.GetWindowRect(h, ctypes.byref(r)); return r.left, r.top, r.right, r.bottom
def bar(h):
    """how high the title bar of a window is: from its upper edge to where its inside begins"""
    p = T.POINT(0, 0); U.ClientToScreen(h, ctypes.byref(p)); return p.y - rect(h)[1]
def top(process=None, hidden=False):
    a = []; cb = ENUM(lambda h, l: a.append(h) or True); U.EnumWindows(cb, 0)
    return [h for h in a if (hidden or U.IsWindowVisible(h)) and (process is None or pid(h) == process)]
def kids(w, hidden=False):
    a = []; cb = ENUM(lambda h, l: a.append(h) or True); U.EnumChildWindows(w, cb, 0); return [h for h in a if hidden or U.IsWindowVisible(h)]
class GUI(ctypes.Structure): _fields_ = [('size', T.DWORD), ('flags', T.DWORD), ('active', T.HWND), ('focus', T.HWND), ('capture', T.HWND), ('menu', T.HWND), ('move', T.HWND), ('caret', T.HWND), ('box', T.RECT)]
_f(U, 'GetGUIThreadInfo', T.BOOL, T.DWORD, ctypes.POINTER(GUI))
def focus(process):
    """the place and the text of the window that has the focus, or None if it is another program's"""
    g = GUI(size=ctypes.sizeof(GUI)); return (rect(g.focus), text(g.focus) if 'button' in cls(g.focus).lower() else '') if U.GetGUIThreadInfo(0, ctypes.byref(g)) and g.focus and pid(g.focus) == process else None
def style(h): return U.GetWindowLongW(h, -16) & 0xffffffff
def owner(h): return U.GetWindow(h, 4)
def menu(w):
    out = []
    def walk(m, path):
        for i in range(max(0, U.GetMenuItemCount(m))):
            b = ctypes.create_unicode_buffer(300); U.GetMenuStringW(m, i, b, 300, 0x400); sub = U.GetSubMenu(m, i); t = path + '/' + b.value.replace('\t', ' <') .replace('&', '')
            out.append((None if sub else U.GetMenuItemID(m, i), t, U.GetMenuState(m, i, 0x400)))
            if sub: walk(sub, t)
    m = U.GetMenu(w)
    if m: walk(m, '')
    return out
def lb(h, count, length, get):      # the texts of a list box or combo box
    out = []
    for i in range(max(0, signed(send(h, count)))):
        n = signed(send(h, length, i))
        if n < 0 or n > 100000: out.append(None); continue
        b = ctypes.create_unicode_buffer(n + 2); send(h, get, i, ctypes.cast(b, ctypes.c_void_p).value); out.append(b.value)
    return out
def choices(h): return lb(h, 0x146, 0x149, 0x148)
def listed(h): return lb(h, 0x18B, 0x18A, 0x189)
def describe(h):
    """one control: class, id, place, text, and what its kind can tell"""
    c = cls(h); d = dict(h=h, cls=c, id=U.GetDlgCtrlID(h), text=text(h), on=bool(U.IsWindowEnabled(h)), rect=rect(h), style=style(h), parent=U.GetParent(h)); k = c.lower()
    try:
        if 'combobox' in k and 'ex' not in k: d['choices'] = choices(h); d['sel'] = signed(send(h, 0x147))
        elif 'listbox' in k: d['choices'] = listed(h); d['sel'] = signed(send(h, 0x188))
        elif 'edit' in k: d['limit'] = send(h, 0xD5)
        elif 'button' in k or 'check' in k or 'radio' in k: d['checked'] = send(h, 0xF0)
        elif 'syslistview' in k or k == 'tlistview': d['rows'] = send(h, 0x1004)
        elif 'tabcontrol' in k: d['tabs'] = send(h, 0x1304); d['tab'] = signed(send(h, 0x130B))
        elif 'treeview' in k: d['nodes'] = send(h, 0x1105)
        elif 'updown' in k: r = send(h, 0x466); d['range'] = (r & 0xffff, r >> 16 & 0xffff)
    except NoAnswer: d['no answer'] = True
    return d
def png(w, h, rgb):
    def chunk(k, d): return struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    raw = b''.join(b'\0' + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')
def grab(x, y, w, h):
    """a part of the screen as (width, height, colors)"""
    dc = U.GetDC(0); mem = G.CreateCompatibleDC(dc); bmp = G.CreateCompatibleBitmap(dc, w, h); old = G.SelectObject(mem, bmp); G.BitBlt(mem, 0, 0, w, h, dc, x, y, 0x40CC0020)
    head = struct.pack('<IiiHHIIiiII', 40, w, -h, 1, 32, 0, 0, 0, 0, 0, 0); buf = ctypes.create_string_buffer(w * h * 4); info = ctypes.create_string_buffer(head, 40 + 16)
    G.SelectObject(mem, old); G.GetDIBits(mem, bmp, 0, h, buf, info, 0); G.DeleteObject(bmp); G.DeleteDC(mem); U.ReleaseDC(0, dc)
    raw = buf.raw; out = bytearray(w * h * 3); out[0::3] = raw[2::4]; out[1::3] = raw[1::4]; out[2::3] = raw[0::4]; return w, h, bytes(out)
def shot(path, area=None):
    """a picture of the screen, or of one part of it"""
    x, y, r, b = area or (0, 0, U.GetSystemMetrics(0), U.GetSystemMetrics(1)); x = max(0, x); y = max(0, y)
    if r - x < 1 or b - y < 1: return
    with open(path, 'wb') as f: f.write(png(*grab(x, y, r - x, b - y)))
