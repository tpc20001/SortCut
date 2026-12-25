"""📟 誰在用 CPU／GPU：雲端的 Windows 上真的量一次（V0.9.07）——假的 ffmpeg.exe（其實是很忙的 Python）登記成「轉 480p」，要分到那張卡；沒登記的算主程式."""
import os, sys, time, types, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_xfer import eng
import tempfile, vs_who as W
E = eng(tempfile.mkdtemp()); E.perf = types.SimpleNamespace(cpu=0.0, ram=40.0, gpu=None); E.cv_active = {}; E.th_active = {}; E.bg_pause = {}; E.bg_auto = {}
busy = [sys.executable, '-c', 'while True: pass']; a = subprocess.Popen(busy); b = subprocess.Popen(busy); W.reg('px', a.pid)
try:
    for _ in range(5): r = W.view(E); time.sleep(2.2)
    r = W.view(E); K = {c['k']: c for c in r['cards']}; print(r['ready'], r['err'], {k: (c['cpu'], c['gpu'], c['n']) for k, c in K.items()}, flush=True)
    assert r['ready'] and K['px']['cpu'] > 5 and K['px']['n'] >= 1 and K['main']['cpu'] > 5 and K['b2']['cpu'] == 0; print('WHO OK', flush=True)
finally: a.kill(); b.kill()
import vs_gpus as G_; print('DXGI', G_._dxgi(), flush=True); assert os.name != 'nt' or G_._dxgi(), 'DXGI 列不出來'; assert G_.cards() == [] and not G_.multi()

# V0.9.18 🚦 AI 程式的 CPU 硬上限（連它開的子程式）、主程式沒了要跟著結束、整套分 CPU
import vs_yield as Y
y = Y.Yield.__new__(Y.Yield); y.sample = {'cpu_me': 4.0, 'cpu_ai': 50.0, 'cpu_md': 0.0}; y.ai = {1}; y.media = set(); y._me = None; C = types.SimpleNamespace(cpu=lambda: 30.0); y.sched = lambda: C
assert y.cpu_split() == (26.0, 13.0), y.cpu_split()                               # 只有 AI：全部給它（先扣主程式的 4）
y.media = {2}; y.sample['cpu_md'] = 20.0; assert y.cpu_split() == (13.0, 13.0); y.sample['cpu_md'] = 3.0; assert y.cpu_split()[0] == 23.0; C.cpu = lambda: 100.0; assert y.cpu_split() == (None, None); y.sched = lambda: None; assert y.cpu_split() == (None, None)
if os.name == 'nt':
    w_ = Y._Win(); n = os.cpu_count(); kid = 'import subprocess,sys\nq=[subprocess.Popen([sys.executable,"-c","while True: pass"]) for _ in range(%d)]\nwhile True: pass' % n
    p = subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(1.5)\n' + kid]); w_.ai_job(15.0, {p.pid}); time.sleep(4)
    def use(): T = Y._tree(w_.procs(), [p.pid]); w_.cpu_of(T, time.time()); time.sleep(4); return len(T), w_.cpu_of(T, time.time())
    k_, u_ = use(); print(f'AI 限 15%：{k_} 個程式用了 {u_:.1f}%', flush=True); assert k_ > n and 6 < u_ < 20, u_
    w_.ai_job(None, {p.pid}); k_, u_ = use(); print(f'放開：{u_:.1f}%', flush=True); assert u_ > 40, u_
    q = subprocess.Popen([sys.executable, '-c', 'import time;time.sleep(1.5)\n' + kid]); w_.job_cap(12.0); w_.job_add({q.pid}); time.sleep(4); p, p_ = q, p; w_.ai_job(5.0, {p_.pid}); k_, u_ = use(); print(f'轉檔限 12%：{u_:.1f}%', flush=True); assert u_ < 17, u_; T = Y._tree(w_.procs(), [q.pid]); [subprocess.run(['taskkill', '/F', '/PID', str(x)], capture_output=True) for x in T]; p = p_
    T = Y._tree(w_.procs(), [p.pid]); w_.k.CloseHandle(__import__('ctypes').c_void_p(Y._reg()['ajob'])); time.sleep(2); L_ = {a for a, _b, _c in w_.procs()}; assert not (T & L_), '主程式的把手關了，AI 還在'; print('主程式沒了，AI 和它開的都跟著結束 OK', flush=True)
