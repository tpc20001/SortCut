"""AI 大腦 2.0 測試用：假的引擎、假的 vs_ai／vs_dance／vs_yield，工人用 python3（有 numpy）＋假模型."""
import os, sys, json, time, types, threading, shutil
APP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'); sys.path.insert(0, APP)


class Cfg:
    def __init__(s, d=None): s.d = dict(d or {})
    def get(s, k, d=None): return s.d.get(k, d)
    def set(s, k, v): s.d[k] = v


class Log:
    def w(s, *a): print('  [log]', *a, flush=True)
    def err(s, *a):
        import traceback; print('  [err]', *a, traceback.format_exc(), flush=True)


class Eng:
    def __init__(s, data):
        s.data = data; s.cfg = Cfg(); s.log = Log(); s.ff = 'ffmpeg'; s.ffprobe = 'ffprobe'


def setup(data='/tmp/b2t/data', fresh=True, env=None):
    if fresh: shutil.rmtree(data, ignore_errors=True)
    os.makedirs(data + '/ai', exist_ok=True)
    sys.modules.pop('vs_ai', None)
    import vs_ai as A                                                            # 真的 vs_ai（只把「AI 元件的 Python」換成這台有 numpy 的那個）
    A.py_exe = lambda E: '/usr/local/bin/python3'; A.installed = lambda E: True
    D = types.ModuleType('vs_dance'); D.TURN = {'who': 'dance', 'until': 0}; D.busy = False
    def bsp():
        if not D.busy: return ''
        if D.TURN['who'] == 'ai' and time.time() < D.TURN['until']: return ''
        if D.TURN['who'] == 'ai': D.TURN['who'] = 'dance'
        return '輪到 💃 跳舞精華用顯示卡（一邊一件）'
    D.brain_should_pause = bsp; sys.modules['vs_dance'] = D
    Y = types.ModuleType('vs_yield'); Y.obj = types.SimpleNamespace(th={'set': None}); Y.get = lambda: Y.obj; sys.modules['vs_yield'] = Y
    for k, v in (env or {}).items(): os.environ[k] = str(v)
    sys.modules.pop('vs_brain2', None)
    if hasattr(sys, '_vs_b2G'): del sys._vs_b2G
    import vs_brain2 as B
    E = Eng(data); E.cfg.set('ai_models', ['fake']); E.prev = None; return B, E, D, Y


def wait(fn, sec=120, step=0.3, what=''):
    t0 = time.time()
    while time.time() - t0 < sec:
        v = fn()
        if v: return v
        time.sleep(step)
    raise TimeoutError(f'等不到：{what}')


def db(data='/tmp/b2t/data'):
    import sqlite3; return sqlite3.connect(f'file:{data}/ai2/brain2.sqlite3?mode=ro', uri=True)


def cnt(data='/tmp/b2t/data'):
    c = db(data); r = {}
    for k, s_, n in c.execute('SELECT kind, state, COUNT(*) FROM files GROUP BY kind, state'): r[f'{k}{s_}'] = n
    c.close(); return r
