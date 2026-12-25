"""🚛 穩定搬檔・搬移：E 和 N 兩邊都有檔時（一樣的刪來源、內容不同的兩個都留、N 沒有的搬過去）."""
import os, sys, shutil, types, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import vs_xfer as X
T = '/tmp/b2t/xf'; shutil.rmtree(T, ignore_errors=True)
def w(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
w(T + '/E/圖/a.jpg', b'A' * 900000); w(T + '/N/圖/a.jpg', b'A' * 900000)                 # 一樣
w(T + '/E/圖/b.jpg', b'B' * 400000 + b'x' + b'B' * 499999); w(T + '/N/圖/b.jpg', b'B' * 900000)      # 同名同大小、中間一個字不同
w(T + '/E/圖/c.jpg', b'C' * 100); w(T + '/N/圖/d.jpg', b'D' * 100)
w(T + '/E/圖/子/e.jpg', b'1' * 50); w(T + '/N/圖/子/e.jpg', b'2' * 60)                       # 同名不同大小
E_ = types.SimpleNamespace(data=T + '/data', log=types.SimpleNamespace(w=print, err=lambda m: (print(m), __import__('traceback').print_exc())), cfg=types.SimpleNamespace(get=lambda k, d=None: d, set=lambda *a: None), stop_all=False)
X._disk = lambda p: 'E' if '/E' in str(p) else 'N'; X._yield = lambda *a: True; X._wait = lambda L: not L['stop']; X._event = lambda *a: None; X._set_state = lambda *a, **k: None
L = collections.defaultdict(int, stop=False, scan=True, fail=[], hist=collections.deque(), msg='', cur='', t0=__import__('time').time(), ren=[], lim=0)
try: X._run(E_, {'id': 1, 'mode': 'move', 'src': [T + '/E/圖'], 'dst': T + '/N', 'disks': []}, L)
except Exception as ex: print('收尾', repr(ex))
R = {os.path.relpath(os.path.join(d, f), T): open(os.path.join(d, f), 'rb').read() for x in 'EN' for d, _, F in os.walk(f'{T}/{x}') for f in F}
print(sorted(R)); assert not any(k.startswith('E') for k in R) and R['N/圖/b.jpg'] == b'B' * 900000 and any(b'x' in v for v in R.values()) and R['N/圖/c.jpg'] == b'C' * 100 and b'1' * 50 in R.values() and b'2' * 60 in R.values() and len(R) == 7
print('✔ 一樣的只留 N 的、內容不同的兩個都留、N 沒有的搬過去')
