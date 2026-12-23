"""直接問 NVIDIA 驅動（nvml.dll）顯示卡用多少（V0.9.04）：不用每 2 秒開一次 nvidia-smi（一天四萬多次，每次都要開一個程式）. 不行就回 None，改用原本的 nvidia-smi."""
import os, time, ctypes, threading

N = {'dll': None, 'bad': 0.0, 'lock': threading.Lock()}


class _Mem(ctypes.Structure): _fields_ = [('total', ctypes.c_ulonglong), ('free', ctypes.c_ulonglong), ('used', ctypes.c_ulonglong)]


def _dll():
    if N['bad'] > time.time(): return None
    if N['dll'] is None:
        if os.name == 'nt':
            p = next((x for x in (os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32', 'nvml.dll'), r'C:\Program Files\NVIDIA Corporation\NVSMI\nvml.dll') if os.path.exists(x)), '')
        else: p = ''
        d = ctypes.CDLL(p) if p else None
        if d is None or d.nvmlInit_v2() != 0: N['bad'] = time.time() + 3600; return None
        N['dll'] = d
    return N['dll']


def query():
    """{name, util, enc, dec, mem, mem_t（MB）, temp, drv, nenc（開了幾條編碼）}；這台不行回 None."""
    with N['lock']:
        try:
            d = _dll()
            if d is None: return None
            h = ctypes.c_void_p(); s = ctypes.create_string_buffer(128); u = (ctypes.c_uint * 2)(); a = ctypes.c_uint(0); b = ctypes.c_uint(0); m = _Mem()
            if d.nvmlDeviceGetHandleByIndex_v2(ctypes.c_uint(0), ctypes.byref(h)) != 0: raise OSError('handle')
            if d.nvmlDeviceGetUtilizationRates(h, ctypes.byref(u)) != 0 or d.nvmlDeviceGetMemoryInfo(h, ctypes.byref(m)) != 0: raise OSError('read')
            d.nvmlDeviceGetName(h, s, ctypes.c_uint(128)); o = {'name': s.value.decode('utf-8', 'ignore'), 'util': float(u[0]), 'mem': m.used / 1048576, 'mem_t': m.total / 1048576}
            for k, f in (('enc', d.nvmlDeviceGetEncoderUtilization), ('dec', d.nvmlDeviceGetDecoderUtilization)): o[k] = float(a.value) if f(h, ctypes.byref(a), ctypes.byref(b)) == 0 else 0.0
            o['temp'] = float(a.value) if d.nvmlDeviceGetTemperature(h, ctypes.c_uint(0), ctypes.byref(a)) == 0 else 0.0
            if 'drv' not in N: N['drv'] = s.value.decode('utf-8', 'ignore') if d.nvmlSystemGetDriverVersion(s, ctypes.c_uint(80)) == 0 else ''
            f1, f2 = ctypes.c_uint(0), ctypes.c_uint(0); o['nenc'] = int(a.value) if d.nvmlDeviceGetEncoderStats(h, ctypes.byref(a), ctypes.byref(f1), ctypes.byref(f2)) == 0 else None
            o['drv'] = N['drv']; return o
        except Exception:
            N['dll'] = None; N['bad'] = time.time() + 600                       # 驅動剛更新之類：10 分鐘後再試
            return None
