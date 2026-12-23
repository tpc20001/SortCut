"""設定檔：重要的馬上存、常改的合成一次；熱更新接手不掉；小縮圖清舊的；關程式把外面的程式收掉."""
import os, sys, time, json, types, subprocess, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import core; from pathlib import Path
T = Path('/tmp/b2t/tc'); shutil.rmtree(T, ignore_errors=True); T.mkdir(parents=True); f = T / 'settings.json'
L = []; c = core.Settings(f); c.log = types.SimpleNamespace(w=L.append); rd = lambda: json.loads(f.read_text(encoding='utf-8'))
c.set('ai_models', ['x']); assert rd()['ai_models'] == ['x']
m = 0
for i in range(200):
    c.set('mf_lag_ms', i); c.set('side_w', i)
assert rd().get('side_w') != 199; time.sleep(1.4); assert rd()['side_w'] == 199
c.set('side_w', 5); d = core.Settings(f); assert d.get('side_w') == 5 and rd()['side_w'] == 5
c.set('side_w', 6); c.set('ai_models', ['y']); assert rd()['side_w'] == 6
c.set('dance', {k: 1 for k in 'abcdefgh'}); c.set('dance', dict(c.get('dance'), c=2)); print(L[-1]); assert '{"c": 1}' in L[-1] and '{"c": 2}' in L[-1]
import vs_brain2 as B, vs_dance as D
E = types.SimpleNamespace(data=T, cfg=c, log=c.log); p = B.ddir(E) / 'pth'; p.mkdir(parents=True)
for i in range(50): (p / f'{i}.jpg').write_bytes(b'x' * 1000); os.utime(p / f'{i}.jpg', (i, i))
n = B.pth_trim(E, 30000); left = sorted(int(x.stem) for x in p.iterdir()); print(n, left[0], len(left)); assert left[-1] == 49 and len(left) == 24
pr = subprocess.Popen(['sleep', '60']); D._own(pr); q = subprocess.Popen(['sleep', '61']); D.shutdown(); assert pr.wait(3) != 0 and q.poll() is None; q.kill()
c.d['ai_idx'] = 3; c.d['ai_hist'] = [1]; E.log.err = print; import vs_ai; vs_ai.retire(E); time.sleep(.3); assert 'ai_idx' not in rd() and json.loads((vs_ai.adir(E) / 'settings_1.0.json').read_text())['ai_hist'] == [1]
import vs_mainfirst as M; M._start(); t1 = M._reg()['th']; del sys.modules['vs_mainfirst']; import vs_mainfirst as M; M._start(); time.sleep(.5); assert not t1.is_alive() and M._reg()['th'].is_alive(); print('✔ tc')
