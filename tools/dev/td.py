"""跳舞精華：壞檔再試一次、搬回去、很多結果時的清單速度、儀表板."""
import os, sys, time, types, shutil, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
from pathlib import Path
import vs_dance as D
D.TK = False                                                                     # 這份測的是交給 TikLive 以前的流程（程式還留著）
T = '/tmp/b2t/td'; shutil.rmtree(T, ignore_errors=True); src = T + '/src'; os.makedirs(src + '/甲'); os.makedirs(T + '/out')
class C(dict):
    def set(s, k, v): s[k] = v
E = types.SimpleNamespace(data=T, ff='ffmpeg', ffprobe='ffprobe', cfg=C(dance={'src': src, 'out': T + '/out'}), log=types.SimpleNamespace(w=lambda *a: print('  ', *a), err=print))
bad = src + '/甲/壞-20260101.mp4'; open(bad, 'wb').write(b'x' * 5000)
D._px_one(E, bad); assert os.path.exists(bad), '第一次不該搬走'; assert D.Q[bad]['who'] == '再試一次'
D._px_one(E, bad); assert not os.path.exists(bad), '第二次才搬'; assert D.bad_count(E) == 1
r = D.bad_back(E); print(r); assert r['n'] == 1 and os.path.exists(bad); os.remove(bad)
assert D.plain('moov atom not found').startswith('影片沒錄完'); assert D.plain('') == '' and D.plain('別的') == '別的'
N = 3000
for i in range(N):
    p = f'{src}/甲/人{i % 40}-20260101-{i}.mp4'; open(p, 'wb').write(b'x' * (100 + i)); D._res_path(E, p).write_text(json.dumps({'_segs': [[1, 9, .9]], 'dur': 100, '_out': p, '_t': 1}))
D.S.pop('resc', None); D.S.pop('lc', None)
for i in range(3):
    t = time.time(); s = D.state(E); print('state', round(time.time() - t, 2), '秒', len(json.dumps(s)) // 1024, 'KB')
t = time.time(); d = D.dash(E); print('dash', round(time.time() - t, 2), {k: d[k] for k in ('sq', 'pxgb', 'badn', 'use')}); print('✔ td')
assert len(s['rows']) == N and all(r['st'] == 'dance' and r['out'] == r['p'] and r['oz'] == r['z'] > 0 for r in s['rows'])
os.remove(rows0 := s['rows'][0]['p']); D._LC['t'] = 0; R = D.results(E); assert len(R) == N - 1; D.S.pop('resv', None); D._res_save(E, R, src); D.S.pop('resc'); D.S.pop('resl', None); D._LC['t'] = 0
n = [0]; o_ = os.stat; t = time.time(); s = D.state(E); print('剛開程式的第一次', round(time.time() - t, 3), '秒'); assert len(s['rows']) == N - 1; time.sleep(3); assert D.S['resc'][0] > t; print('✔ 清單存檔')
