"""🎮 這台有哪些顯示卡（V0.9.11，為了 3060＋1080 Ti 兩張卡）.

同一張卡有好幾種叫法，全部對到驅動給的硬體編號（UUID，重開機、換插槽、換順序都不會變）：
- 驅動（nvml）：第幾張、名稱、記憶體、溫度、匯流排位置
- DirectML（AI 用的 device_id）：DXGI 排的順序，通常第 0 張＝接螢幕的
- Windows 工作管理員（GPU Engine 計數器）：LUID
- 轉檔（FFmpeg 的 NVENC／NVDEC）：用環境變數 CUDA_VISIBLE_DEVICES=UUID 指定，指令不用改
匯流排位置（PCI bus）是中間的橋：LUID → D3DKMT 問到 bus → 跟驅動的 bus 對起來.
只算 NVIDIA 的實體卡；內建顯示、虛擬顯示卡（遠端軟體裝的）、微軟的軟體顯示卡不算.
只有一張卡（或量不到）時 multi() 是 False，其他地方一律走原本的路.
沒有 Qt，AI 工人（另一個程式）也能 import.
"""
import ctypes
import os
import re
import sys
import threading
import time

import vs_nvml

S = sys.__dict__.setdefault('_vs_gpus', {'dx': None, 'dx_t': 0.0, 'sig': None, 'note': '', 'lock': threading.RLock(), 'fake_dx': None})
MACH = ('1060', '3060', '4080')
ARCH = {2: 'kepler', 3: 'maxwell', 4: 'pascal', 5: 'volta', 6: 'turing', 7: 'ampere', 8: 'ada', 10: 'blackwell'}


def short(name):
    """'NVIDIA GeForce GTX 1080 Ti' → '1080 Ti'."""
    m = re.search(r'(\d{3,4})\s*(Ti SUPER|Ti|SUPER)?\b', str(name or ''), re.I)
    return (m.group(1) + (' ' + m.group(2).replace('ti', 'Ti').replace('TI', 'Ti') if m.group(2) else '')) if m else re.sub(r'(?i)nvidia|geforce|rtx|gtx', '', str(name or '')).strip()[:16] or '顯示卡'


def arch(c):
    if c.get('arch') in ARCH: return ARCH[c['arch']]
    n = re.search(r'\d{3,4}', str(c.get('name') or '')); n = int(n.group()) if n else 0
    return 'pascal' if 1000 <= n < 1100 else 'turing' if 1600 <= n < 2100 else 'ampere' if 3000 <= n < 3100 else 'ada' if 4000 <= n < 4100 else 'blackwell' if 5000 <= n < 5100 else 'maxwell' if 700 <= n < 1000 else ''


def caps(c):
    """這張卡轉檔會什麼（NVIDIA 的支援表）：h265、10 bit、H.265 的 B 幀、AV1 編／解、幾顆編碼晶片."""
    a = arch(c); n = str(c.get('name') or ''); ti = bool(re.search(r'1080\s*Ti|1080\b|1070', n, re.I))
    o = {'h264': True, 'hevc': a not in ('kepler', ''), 'hevc10': a not in ('kepler', 'maxwell', ''), 'hevc_b': a in ('turing', 'ampere', 'ada', 'blackwell'),
         'av1_enc': a in ('ada', 'blackwell'), 'av1_dec': a in ('ampere', 'ada', 'blackwell'), 'nvenc': 2 if (a == 'pascal' and ti) or (a in ('ada', 'blackwell') and bool(re.search(r'[45]0[789]0', n))) else 1}
    if a == 'turing' and re.search(r'1650(?! SUPER)', n, re.I): o['hevc_b'] = False
    return o


# ---------------------------------------------------------------- Windows 那邊的叫法（DXGI 順序＝DirectML 的 device_id、LUID＝工作管理員）
class _GUID(ctypes.Structure): _fields_ = [('a', ctypes.c_uint32), ('b', ctypes.c_uint16), ('c', ctypes.c_uint16), ('d', ctypes.c_ubyte * 8)]
class _LUID(ctypes.Structure): _fields_ = [('lo', ctypes.c_uint32), ('hi', ctypes.c_int32)]
class _DESC(ctypes.Structure):
    _fields_ = [('desc', ctypes.c_uint16 * 128), ('ven', ctypes.c_uint32), ('dev', ctypes.c_uint32), ('sub', ctypes.c_uint32), ('rev', ctypes.c_uint32), ('vm', ctypes.c_size_t), ('sm', ctypes.c_size_t), ('shm', ctypes.c_size_t), ('luid', _LUID), ('flags', ctypes.c_uint32)]
class _KOPEN(ctypes.Structure): _fields_ = [('luid', _LUID), ('h', ctypes.c_uint32)]
class _KQ(ctypes.Structure): _fields_ = [('h', ctypes.c_uint32), ('t', ctypes.c_uint32), ('p', ctypes.c_void_p), ('n', ctypes.c_uint32)]
class _KADDR(ctypes.Structure): _fields_ = [('bus', ctypes.c_uint32), ('dev', ctypes.c_uint32), ('fn', ctypes.c_uint32)]


def _bus_of(luid):
    """LUID → PCI bus；問不到回 None."""
    g = ctypes.windll.gdi32; o = _KOPEN(); o.luid = luid
    if g.D3DKMTOpenAdapterFromLuid(ctypes.byref(o)) != 0: return None
    try:
        a = _KADDR(); q = _KQ(); q.h = o.h; q.t = 6; q.p = ctypes.addressof(a); q.n = ctypes.sizeof(a)
        return int(a.bus) if g.D3DKMTQueryAdapterInfo(ctypes.byref(q)) == 0 else None
    finally:
        h = ctypes.c_uint32(o.h); g.D3DKMTCloseAdapter(ctypes.byref(h))


def _dxgi():
    """[{i（DirectML 的號碼）, name, ven, luid（跟工作管理員計數器同一種寫法）, bus, out（有沒有接螢幕）}]；不是 Windows 回 []."""
    if S['fake_dx'] is not None: return [dict(x) for x in S['fake_dx']]
    if os.name != 'nt': return []
    HR = ctypes.c_long; P = ctypes.c_void_p; dll = ctypes.WinDLL('dxgi'); iid = _GUID(0x770aae78, 0xf26f, 0x4dba, (ctypes.c_ubyte * 8)(0xa8, 0x29, 0x25, 0x3c, 0x83, 0xd1, 0xb3, 0x87)); f = P()
    if dll.CreateDXGIFactory1(ctypes.byref(iid), ctypes.byref(f)) != 0: return []
    def call(o, k, *sig): return ctypes.WINFUNCTYPE(HR, P, *sig)(ctypes.cast(ctypes.cast(o, ctypes.POINTER(P))[0], ctypes.POINTER(P))[k])
    out = []
    try:
        for i in range(16):
            a = P()
            if call(f, 12, ctypes.c_uint, ctypes.POINTER(P))(f, i, ctypes.byref(a)) != 0: break
            try:
                d = _DESC()
                if call(a, 10, ctypes.POINTER(_DESC))(a, ctypes.byref(d)) != 0: continue
                q = P(); has = call(a, 7, ctypes.c_uint, ctypes.POINTER(P))(a, 0, ctypes.byref(q)) == 0
                if has and q: call(q, 2)(q)
                nm = bytes(d.desc).decode('utf-16-le', 'ignore').split('\0')[0]
                try: bus = _bus_of(d.luid)
                except Exception: bus = None
                out.append({'i': i, 'name': nm, 'ven': int(d.ven), 'soft': bool(d.flags & 2), 'vm': d.vm / 1048576, 'luid': f'0x{d.luid.hi & 0xFFFFFFFF:08X}_0x{d.luid.lo:08X}'.upper(), 'bus': bus, 'out': has})
            finally: call(a, 2)(a)
    finally: call(f, 2)(f)
    return out


def _match(C, D):
    """把 Windows 的叫法貼到驅動的每張卡上：先用匯流排位置，問不到再用名稱（同名的照順序）."""
    D = [x for x in D if x.get('ven') == 0x10DE and not x.get('soft')]; used = set()
    for c in C:
        x = next((x for x in D if x['i'] not in used and x.get('bus') is not None and x['bus'] == c.get('bus')), None)
        if x is None: x = next((x for x in D if x['i'] not in used and x.get('bus') is None and str(x['name']).strip().lower() == str(c['name']).strip().lower()), None)
        if x is None and len(C) == 1 and len(D) == 1 and D[0]['i'] not in used: x = D[0]
        if x is not None: used.add(x['i']); c.update(dml=x['i'], luid=x['luid'], out=bool(x.get('out')))
        else: c.update(dml=None, luid='', out=None)
        if c.get('out') is None: c['out'] = c.get('disp')
    return C


def cards(fresh=False):
    """[{id（UUID）, i, name, short, mem_t, bus, arch, caps, dml, luid, disp（接螢幕）}]；照驅動的順序."""
    with S['lock']:
        if vs_nvml.N['cards'] is None or fresh: vs_nvml.query_all(0 if fresh else 5)
        C = vs_nvml.static(); sig = tuple((c['i'], c['uuid']) for c in C)
        if fresh or sig != S['sig'] or time.time() - S['dx_t'] > 600:            # Windows 那邊的順序：卡數變了、或 10 分鐘才重看
            try: S['dx'] = _dxgi()
            except Exception: S['dx'] = []
            S['dx_t'] = time.time(); S['sig'] = sig
        C = _match(C, S['dx'] or [])
        out = [{'id': c['uuid'] or f"n{c['i']}", 'i': c['i'], 'name': c['name'], 'short': short(c['name']), 'mem_t': c.get('mem_t'), 'bus': c.get('bus'), 'arch': arch(c), 'caps': caps(c), 'dml': c['dml'], 'luid': c['luid'], 'disp': bool(c.get('out') or c.get('disp'))} for c in C]
        nm = [c['short'] for c in out]
        for k, c in enumerate(out):
            if nm.count(c['short']) > 1: c['short'] += f' #{nm[:k + 1].count(c["short"])}'    # 兩張一樣的：加編號
        if len(out) > 1 and sum(c['disp'] for c in out) != 1:                    # 兩張都接螢幕／都看不出來：第 0 張 DirectML 那張當主要的
            m = next((c for c in out if c['dml'] == 0), out[0]) if not any(c['disp'] for c in out) else next(c for c in out if c['disp'])
            for c in out: c['disp'] = c is m
        return out


def multi(): return len(cards()) > 1


def get(gid): return next((c for c in cards() if c['id'] == gid), None)


def use(age=1.5):
    """[{每張卡的資料＋現在的用量}]."""
    U = {x['uuid'] or f"n{x['i']}": x for x in vs_nvml.query_all(age) or []}; out = []
    for c in cards():
        u = U.get(c['id'])
        if u: out.append(dict(c, **{k: u[k] for k in ('util', 'enc', 'dec', 'mem', 'mem_t', 'temp', 'nenc')}))
    return out


def machine():
    """顯示卡看得出是哪一台嗎（插了 1080 Ti 還是認成 3060）；看不出來回 ''."""
    L = [m for c in cards() for m in re.findall(r'\d{4}', c['name']) if m in MACH]
    return L[0] if L else ''


# ---------------------------------------------------------------- 誰現在在哪張卡上（開程式的地方自己登記；畫面看）
ON = sys.__dict__.setdefault('_vs_gpuOn', {})                                    # {號碼: (哪一件, 卡的代號, 時間)}


def begin(kind, gid):
    if not gid: return 0
    k = S['seq'] = S.get('seq', 0) + 1; ON[k] = (kind, gid, time.time()); return k


def end(tok): ON.pop(tok, None)


def where(kind):
    """這件事現在在哪張卡：['1080 Ti']；只有一張卡時一律回 []（畫面跟以前一樣）."""
    try:
        if not ON or not multi(): return []
        n = {c['id']: c['short'] for c in cards()}; return sorted({n[g] for k, g, _t in list(ON.values()) if k == kind and g in n})
    except Exception: return []


def load(gid):
    """這張卡上現在有幾件：{哪一件: 幾個}."""
    o = {}
    for k, g, _t in list(ON.values()):
        if g == gid: o[k] = o.get(k, 0) + 1
    return o


# ---------------------------------------------------------------- 開程式時看一次：卡數變了、驅動不合
def check(E):
    """背景跑：跟上次記的比 → 有變就寫 LOG 和一行提醒；1080 Ti 配到 590 以上的驅動也提醒."""
    try: C = cards(True)
    except Exception: return ''
    if not C: return ''
    now = [[c['id'], c['short']] for c in C]; old = E.cfg.get('gpus_seen') or []; m = []
    if old != now:
        add = [x[1] for x in now if x[0] not in [o[0] for o in old]]; gone = [o[1] for o in old if o[0] not in [x[0] for x in now]]
        if old and (add or gone): m.append('🎮 顯示卡變了：' + '、'.join([f'多了 {x}' for x in add] + [f'少了 {x}' for x in gone]) + f'（現在 {len(C)} 張：' + '、'.join(x[1] for x in now) + '）')
        E.cfg.set('gpus_seen', now)
    drv = str(vs_nvml.N.get('drv') or ''); v = int(drv.split('.')[0]) if drv.split('.')[0].isdigit() else 0
    bad = [c['short'] for c in C if c['arch'] in ('maxwell', 'pascal', 'volta')]
    if bad and v >= 590: m.append(f'⚠ 驅動 {drv} 不支援 {"、".join(bad)} 了：請換回 580 那一代的驅動')
    elif bad and len(C) > 1 and v: m.append(f'🎮 {"、".join(bad)} 只能用到 580 這一代的驅動（現在 {drv}，沒問題）；不要讓 GeForce 程式自動更新到 590')
    for x in m: E.log.w(x)
    if len(C) > 1: E.log.w('🎮 顯示卡：' + '；'.join(f"{c['short']}（{(c['mem_t'] or 0) / 1024:.0f} GB，DirectML 第 {c['dml']} 張{'，接螢幕' if c['disp'] else ''}）" for c in C))
    S['note'] = '\n'.join(m); return S['note']
