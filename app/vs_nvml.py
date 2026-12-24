"""直接問 NVIDIA 驅動（nvml.dll）顯示卡用多少（V0.9.04）：不用每 2 秒開一次 nvidia-smi. 不行就回 None，改用原本的 nvidia-smi.

V0.9.11 兩張卡：query_all() 每張一份；query() 還是一份（主要那張），只有一張卡時內容跟以前一模一樣.
每張卡用驅動給的硬體編號（UUID）認，不看順序；名稱、記憶體、匯流排位置這些不會變的只問一次，每次只問用量.
一張卡壞掉、被拔掉：那張跳過，其他的照樣量."""
import os, re, time, ctypes, threading

N = {'dll': None, 'bad': 0.0, 'lock': threading.Lock(), 'cards': None, 'cnt': 0, 't': 0.0, 'all': None, 'all_t': 0.0}


class _Mem(ctypes.Structure): _fields_ = [('total', ctypes.c_ulonglong), ('free', ctypes.c_ulonglong), ('used', ctypes.c_ulonglong)]


class _Pci(ctypes.Structure):
    _fields_ = [('legacy', ctypes.c_char * 16), ('domain', ctypes.c_uint), ('bus', ctypes.c_uint), ('device', ctypes.c_uint), ('dev_id', ctypes.c_uint), ('sub_id', ctypes.c_uint), ('bus_id', ctypes.c_char * 32)]


def _dll():
    if N['bad'] > time.time(): return None
    if N['dll'] is None:
        p = os.environ.get('VS_NVML') or ''                                      # 測試用：假的驅動
        if not p and os.name == 'nt':
            p = next((x for x in (os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', 'nvml.dll'), r'C:\Program Files\NVIDIA Corporation\NVSMI\nvml.dll') if os.path.exists(x)), '')
        d = ctypes.CDLL(p) if p else None
        if d is None or d.nvmlInit_v2() != 0: N['bad'] = time.time() + 3600; return None
        N['dll'] = d; N['cards'] = None
    return N['dll']


def _enum(d, cnt):
    """每張卡不會變的資料（只在開始、卡數變了、出錯之後問）."""
    out = []; s = ctypes.create_string_buffer(128); u = ctypes.c_uint(0); drv = s.value.decode('utf-8', 'ignore') if d.nvmlSystemGetDriverVersion(s, ctypes.c_uint(80)) == 0 else ''; N['drv'] = drv
    for i in range(min(cnt, 8)):
        h = ctypes.c_void_p(); m = _Mem()
        if d.nvmlDeviceGetHandleByIndex_v2(ctypes.c_uint(i), ctypes.byref(h)) != 0: continue
        nm = s.value.decode('utf-8', 'ignore') if d.nvmlDeviceGetName(h, s, ctypes.c_uint(128)) == 0 else ''
        c = {'i': i, 'h': h, 'name': nm, 'uuid': '', 'bus': None, 'dev': None, 'arch': None, 'disp': None}
        for f in (_uuid, _pci, _arch, _disp):                                    # 舊驅動少了哪一個都不影響其他的
            try: f(d, h, c, s, u)
            except Exception: pass
        if d.nvmlDeviceGetMemoryInfo(h, ctypes.byref(m)) == 0: c['mem_t'] = m.total / 1048576
        out.append(c)
    return out


def _uuid(d, h, c, s, u):
    if d.nvmlDeviceGetUUID(h, s, ctypes.c_uint(96)) == 0: c['uuid'] = s.value.decode('ascii', 'ignore')


def _pci(d, h, c, s, u):
    p = _Pci()
    if d.nvmlDeviceGetPciInfo_v3(h, ctypes.byref(p)) == 0: c['bus'] = int(p.bus); c['dev'] = int(p.device)


def _arch(d, h, c, s, u):
    if d.nvmlDeviceGetArchitecture(h, ctypes.byref(u)) == 0: c['arch'] = int(u.value)


def _disp(d, h, c, s, u):
    if d.nvmlDeviceGetDisplayActive(h, ctypes.byref(u)) == 0: c['disp'] = bool(u.value)


def _one(d, c, ex=True):
    """一張卡現在的用量；讀不到回 None（掉了、正在重設）."""
    h = c['h']; u = (ctypes.c_uint * 2)(); a = ctypes.c_uint(0); b = ctypes.c_uint(0); m = _Mem()
    if d.nvmlDeviceGetUtilizationRates(h, ctypes.byref(u)) != 0 or d.nvmlDeviceGetMemoryInfo(h, ctypes.byref(m)) != 0: return None
    o = {'name': c['name'], 'util': float(u[0]), 'mem': m.used / 1048576, 'mem_t': m.total / 1048576}
    for k, f in (('enc', d.nvmlDeviceGetEncoderUtilization), ('dec', d.nvmlDeviceGetDecoderUtilization)): o[k] = float(a.value) if f(h, ctypes.byref(a), ctypes.byref(b)) == 0 else 0.0
    o['temp'] = float(a.value) if d.nvmlDeviceGetTemperature(h, ctypes.c_uint(0), ctypes.byref(a)) == 0 else 0.0
    f1, f2 = ctypes.c_uint(0), ctypes.c_uint(0); o['nenc'] = int(a.value) if d.nvmlDeviceGetEncoderStats(h, ctypes.byref(a), ctypes.byref(f1), ctypes.byref(f2)) == 0 else None
    o['drv'] = N.get('drv', ''); return o


def _refresh():
    d = _dll()
    if d is None: return None
    n = ctypes.c_uint(0); cnt = int(n.value) if d.nvmlDeviceGetCount_v2(ctypes.byref(n)) == 0 else 0
    if N['cards'] is None or cnt != N['cnt'] or time.time() - N['t'] > 600:     # 10 分鐘重看一次（螢幕換插到別張也會知道）
        N['cards'] = _enum(d, cnt); N['cnt'] = cnt; N['t'] = time.time()
    L = []
    for c in N['cards']:
        o = _one(d, c)
        if o is None: N['t'] = min(N['t'], time.time() - 570); continue           # 這張讀不到：30 秒後重新認一次
        o['i'] = c['i']; o['uuid'] = c['uuid']; L.append(o)
    if not L: raise OSError('read')
    return L


def main_i(L):
    """主要那張：接螢幕的；看不出來就第一張."""
    if len(L) < 2: return 0
    by = {c['i']: c for c in N['cards'] or []}
    return next((k for k, o in enumerate(L) if (by.get(o['i']) or {}).get('disp')), 0)


def query_all(age=0.0):
    """[每張卡的用量]；這台不行回 None. age 秒內量過就用那一份（好幾個地方同時問只量一次）."""
    with N['lock']:
        if age and N['all'] is not None and time.time() - N['all_t'] < age: return [dict(x) for x in N['all']]
        try: L = _refresh()
        except Exception: N['dll'] = None; N['cards'] = None; N['bad'] = time.time() + 600; L = None   # 驅動剛更新之類：10 分鐘後再試
        N['all'] = L; N['all_t'] = time.time(); return [dict(x) for x in L] if L else None


def query(age=0.0):
    """{name, util, enc, dec, mem, mem_t（MB）, temp, drv, nenc（這台總共開了幾條編碼）}；這台不行回 None. 兩張卡時是主要那張."""
    L = query_all(age)
    if not L: return None
    o = dict(L[main_i(L)]); o.pop('i', None); o.pop('uuid', None)
    if len(L) > 1:
        k = [x['nenc'] for x in L if x.get('nenc') is not None]; o['nenc'] = sum(k) if k else None    # 條數上限是整台合計
    return o


def static():
    """每張卡不會變的資料（不含把手）."""
    with N['lock']: return [{k: v for k, v in c.items() if k != 'h'} for c in N['cards'] or []]
