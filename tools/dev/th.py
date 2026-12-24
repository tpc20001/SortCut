"""🩺 主程式順不順：資料庫鎖、錯誤合成一條、記憶體曲線、開關程式、手機請求."""
import os, sys, time, types, threading, shutil, json, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
from pathlib import Path
import vs_health as H, core
T = Path('/tmp/b2t/th'); shutil.rmtree(T, ignore_errors=True); T.mkdir(parents=True); LG = core.Log(T / 'LOG'); E = types.SimpleNamespace(data=T, log=LG, perf=types.SimpleNamespace(cpu=95.0), cfg={})
db = core.Store(T / 'a.sqlite3'); db.lock.log = LG; assert isinstance(db.lock, H.DbLock)
def hog():
    with db.lock:
        with db.lock: time.sleep(4.2)
t = threading.Thread(target=hog, name='佔著的人'); t.start(); time.sleep(.1); w = threading.Thread(target=lambda: db.lock.acquire() and db.lock.release(), name='等的人'); w.start(); w.join(); t.join(); assert '佔著的人' in H.H['db'][-1][1] and db.lock.own is None and db.lock.n == 0, H.H['db']; print('✔ 誰佔著', H.H['db'][-1])
assert db.lock.acquire(timeout=.1); r = []; x = threading.Thread(target=lambda: r.append(db.lock.acquire(timeout=.2))); x.start(); x.join(); assert r == [False]; db.lock.release()
C = [0]
def add():
    for _ in range(3000):
        with db.lock: v = C[0]; C[0] = v + 1
L = [threading.Thread(target=add) for _ in range(8)]; t0 = time.time(); [t.start() for t in L]; [t.join() for t in L]; assert C[0] == 24000; print(f'✔ 8 條線 24000 次 {time.time() - t0:.2f} 秒')
for i in range(500):
    try: raise ValueError(f'第 {i} 個')
    except Exception: LG.err('同一種錯誤')
n = (T / 'LOG' / 'app_log.txt').read_text(encoding='utf-8').count('同一種錯誤'); assert n == 3, n
k = list(LG._ef.values())[0]; k[0] -= 700
try: raise ValueError('第 9 個')
except Exception: LG.err('同一種錯誤')
assert '有 500 次' in (T / 'LOG' / 'app_log.txt').read_text(encoding='utf-8'); print('✔ 500 個一樣的錯誤 → 4 行')
for i in range(400): H.H['mem'].append([round(time.time() - (400 - i) * 180), 3000 + i, 50])
H.boot(E, 3.2, 5.1, '0.9.11'); H.hot('建新畫面', 1.2); H.hot_end('0.9.12', 2.5); H.quit_(E, 6.0, [('停 AI', 4.0), ('寫到各硬碟', 1.0)])
import vs_mainfirst as M; k = M.web_begin('/api/state'); time.sleep(.05); M.web_end(k); v = H.view(E); print(json.dumps(v, ensure_ascii=False)[-420:]); assert v['web']['n'] == 1 and v['webBusy']['n'] == 1 or v['web']['n'] == 1; assert v['grow'] > 200 and v['quit'][0][1] == 6.0 and v['hot'][0][3]; json.dump(v, open('/tmp/b2t/health.json', 'w'))
H.save(E); H.H.update(ld=False); [H.H[k].clear() for k in ('mem', 'boot')]; H.load(E); assert len(H.H['boot']) == 1 and len(H.H['mem']) == 400; print('✔ 存、讀')
