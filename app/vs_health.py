"""🩺 主程式順不順（V0.9.11）：開程式、熱更新、關程式各花幾秒；手機請求要等多久；記憶體 24 小時曲線；資料庫被誰佔著.
量的地方都很輕（記幾個數字），每 10 分鐘在背景存一次 Data/health.json. 沒有 Qt."""
import json
import os
import sys
import threading
import time
import traceback
from collections import deque
from pathlib import Path

H = sys.__dict__.setdefault('_vs_health', {})
for _k, _v in (('web', None), ('mem', None), ('boot', None), ('hot', None), ('quit', None), ('db', None), ('hstep', None), ('ld', False), ('sv', 0.0)): H.setdefault(_k, _v)
if H['web'] is None: H['web'] = deque(maxlen=3000)                              # (時間, 秒, 前面還有幾個在做, CPU)
for _k, _n in (('mem', 1500), ('boot', 20), ('hot', 20), ('quit', 20), ('db', 40)):
    if H[_k] is None: H[_k] = deque(maxlen=_n)


def _f(E): return Path(E.data) / 'health.json'


def load(E):
    if H['ld']: return
    H['ld'] = True
    try:
        d = json.loads(_f(E).read_text(encoding='utf-8'))
        for k in ('mem', 'boot', 'hot', 'quit', 'db'):
            L = [x for x in d.get(k) or [] if isinstance(x, list)]; new = list(H[k]); H[k].clear(); H[k].extend(L + new)
    except Exception: pass


def save(E):
    try:
        load(E); f = _f(E); t = f.with_suffix('.tmp'); t.write_text(json.dumps({k: list(H[k]) for k in ('mem', 'boot', 'hot', 'quit', 'db')}, ensure_ascii=False), encoding='utf-8'); os.replace(str(t), str(f)); H['sv'] = time.time()
    except Exception: pass


def tick(E, mb):
    """每 3 分鐘（在背景那條線）：記一點記憶體；10 分鐘存一次."""
    load(E); P = getattr(E, 'perf', None)
    if mb: H['mem'].append([round(time.time()), round(mb), round(float(getattr(P, 'cpu', 0) or 0))])
    if time.time() - H['sv'] > 600: save(E)


def boot(E, sec_win, sec_ok, ver):
    H['boot'].append([round(time.time()), round(sec_win, 1), round(sec_ok, 1), ver]); E.log.w(f'🩺 開程式：{sec_win:.1f} 秒看到畫面、{sec_ok:.1f} 秒可以操作'); threading.Thread(target=save, args=(E,), daemon=True).start()


def hot(step, sec):
    """熱更新的一步做完（step 空＝整個做完）."""
    a = H['hstep']
    if a is None: a = H['hstep'] = [round(time.time()), []]
    if step: a[1].append([step, round(sec, 1)])


def hot_end(ver, sec):
    a = H['hstep'] or [round(time.time()), []]; H['hstep'] = None; H['hot'].append([a[0], ver, round(sec, 1), a[1]])


def quit_(E, sec, steps):
    H['quit'].append([round(time.time()), round(sec, 1), [[n, round(s, 1)] for n, s in steps if s >= 0.3]])
    if sec > 5: E.log.w(f'🩺 關程式花了 {sec:.1f} 秒：' + '、'.join(f'{n} {s:.1f} 秒' for n, s in sorted(steps, key=lambda x: -x[1])[:4]))
    save(E)


def web(dt, ahead):
    P = None
    try: P = getattr(H.get('E'), 'perf', None)
    except Exception: pass
    H['web'].append((time.time(), dt, ahead, float(getattr(P, 'cpu', 0) or 0)))


class DbLock:
    """資料庫的鎖：跟 RLock 用法一樣，多記「現在是誰拿著、拿多久」；等超過 3 秒就寫是誰佔的（同一個人 10 分鐘寫一次）."""
    def __init__(self, log=None): self.l = threading.RLock(); self.own = None; self.t = 0.0; self.n = 0; self.log = log; self.said = {}

    def _got(self):
        self.n += 1
        if self.n == 1: self.own = threading.get_ident(); self.t = time.time()

    def acquire(self, blocking=True, timeout=-1):
        if self.l.acquire(False): self._got(); return True
        if not blocking: return False
        if 0 <= timeout <= 3: ok = self.l.acquire(True, timeout)
        else:
            ok = self.l.acquire(True, 3.0)
            if not ok: self._who(); ok = self.l.acquire(True, -1 if timeout < 0 else timeout - 3.0)
        if ok: self._got()
        return ok

    def release(self):
        self.n -= 1
        if not self.n: self.own = None
        self.l.release()

    def __enter__(self): self.acquire(); return self
    def __exit__(self, *a): self.release()

    def _who(self):
        try:
            o = self.own; nm = next((t.name for t in threading.enumerate() if t.ident == o), '?'); f = sys._current_frames().get(o); st = traceback.extract_stack(f)[-8:] if f is not None else []
            at = ' ← '.join(f'{os.path.basename(x.filename)} {x.name}' for x in reversed(st) if 'vs_health' not in x.filename and x.name not in ('q', 'one', 'x', 'run'))[:160]; now = time.time()
            if now - self.said.get(nm, 0) < 600: return
            if len(self.said) > 100: self.said.clear()
            self.said[nm] = now; H['db'].append([round(now), nm, round(now - self.t, 1), at])
            if self.log: self.log.w(f'🐢 資料庫被「{nm}」佔著 {now - self.t:.0f} 秒了（{at}），「{threading.current_thread().name}」在等')
        except Exception: pass


def _pct(L, p): return L[min(len(L) - 1, int(len(L) * p))] if L else None


def view(E):
    """給畫面：全部是數字."""
    H['E'] = E; load(E); now = time.time(); W = [w for w in list(H['web']) if now - w[0] < 86400]
    def st(L):
        d = sorted(x[1] for x in L); return {'n': len(d), 'p50': round(_pct(d, .5), 3), 'p95': round(_pct(d, .95), 3), 'max': round(d[-1], 2), 'q': max(x[2] for x in L)} if d else {'n': 0}
    M = [m for m in list(H['mem']) if now - m[0] < 48 * 3600]; step = max(1, len(M) // 240)
    a = [m[1] for m in M if now - m[0] < 24 * 3600]; k = max(1, len(a) // 6); grow = round(sum(a[-k:]) / k - sum(a[:k]) / k) if len(a) >= 24 else None
    return {'ok': True, 'web': st(W), 'webBusy': st([w for w in W if w[3] >= 90]), 'mem': [[m[0], m[1]] for m in M[::step]], 'grow': grow, 'boot': list(H['boot'])[-6:][::-1], 'hot': list(H['hot'])[-6:][::-1], 'quit': list(H['quit'])[-6:][::-1], 'db': list(H['db'])[-8:][::-1]}
