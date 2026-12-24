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
