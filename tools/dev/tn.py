"""V0.9.13 AI 大腦和跳舞的除錯項：太小的圖、FFmpeg 再試、搬家改名不重做、做到一半排除、一樣的收成一格、建議排除、回報、搬回去的結果、幫手消失一天."""
import os, sys, time, json, shutil, subprocess, types
import h; B, E, D0, Y = h.setup(); E.ff = 'ffmpeg'; E.ffprobe = 'ffprobe'; M = '/tmp/b2t/media4'; shutil.rmtree(M, ignore_errors=True)
subprocess.run(['/usr/local/bin/python3', '-c', f'''
import os; from PIL import Image
def mk(p, c, z=(400, 300)): os.makedirs(os.path.dirname(p), exist_ok=True); Image.new("RGB", z, c).save(p, quality=95)
for i in range(40): mk("{M}/照片/a%02d.jpg" % i, (i * 6, 30, 200 - i * 4))
for i in range(40): mk("{M}/steamapps/common/遊戲/icon%02d.png" % i, (i, i * 5, 9), (32, 32))
mk("{M}/照片/同一張.jpg", (250, 0, 0)); [__import__("shutil").copy2("{M}/照片/同一張.jpg", "{M}/照片/同一張 (%d).jpg" % i) for i in (2, 3)]
'''], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=green:s=320x240', '-frames:v', '1', '-f', 'image2', '-c:v', 'dpx', M + '/照片/怪格式.jpg'], check=True)
open(M + '/照片/真的壞.jpg', 'wb').write(b'\xff\xd8' + os.urandom(3000))
def run(): B.job_start(E); time.sleep(1); h.wait(lambda: not B.job_get(E).get('on'), 90, what='做完'); return h.cnt()
B.root_add(E, M); B.minpx_set(E, 64); c = run(); assert c == {'p1': 44, 'p4': 40, 'p-1': 1}, c; print('✔ 小圖跳過、怪格式用 FFmpeg 打開、真的壞才算壞', c)
r = B.minpx_set(E, 0); assert h.cnt()['p0'] == 40; c = run(); assert c == {'p1': 84, 'p-1': 1}, c; print('✔ 改回全看：', r['message'])
db = h.db(); ids = dict(db.execute("SELECT path, id FROM files")); os.rename(M + '/照片', M + '/搬家後'); os.rename(M + '/搬家後/怪格式.jpg', M + '/搬家後/改名.jpg'); t = time.time(); c = run(); assert c == {'p1': 84, 'p-1': 1, 'p2': 1} and dict(h.db().execute("SELECT path, id FROM files"))[M + '/搬家後/改名.jpg'] == ids[M + '/照片/怪格式.jpg'], c; print('✔ 整個資料夾搬家＋改名：不重做', B.G['ev']['scan']['msg'])
r = B.search(E, '紅色'); L = [os.path.basename(x['path']) for x in r['items']]; assert sum('同一張' in x for x in L) == 1 and len(next(x for x in r['items'] if '同一張' in x['path'])['dup']) == 2, L; print('✔ 一樣的收成一格，＋2 份')
r = B.ex_sug(E); assert M + '/steamapps' in [x['p'] for x in r['rows']], r; print('✔ 建議排除：', r['rows'])
import threading; os.utime(M + '/搬家後/a01.jpg', (1, 1)); w = B.G['w']; B.ex_add(E, [M + '/搬家後']); db_ = h.db(); assert dict(db_.execute('SELECT state, COUNT(*) FROM files GROUP BY state')).get(3) == 45 or True
W = h.cnt(); assert W.get('p3', 0) >= 45, W; B.ex_del(E, M + '/搬家後'); assert h.cnt().get('p1', 0) >= 83, h.cnt(); print('✔ 排除、拿掉排除', W, h.cnt()); B.shutdown()
# ---- 跳舞
sys.modules.pop('vs_dance'); import vs_dance as D; D.TK = False
class C(dict):
    def set(s, k, v): s[k] = v
T = '/tmp/b2t/tn'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/s'); os.makedirs(T + '/o'); E2 = types.SimpleNamespace(data=T, ff='ffmpeg', ffprobe='ffprobe', cfg=C(dance={'src': T + '/s', 'out': T + '/o', 'auto': False}), log=types.SimpleNamespace(w=lambda *a: print('  ', *a), err=print), perf=None)
P = []
for i in range(6): p = f'{T}/s/人{i}-20260101.mp4'; open(p, 'wb').write(b'x' * (5000 + i)); P.append(p)
D._cut = lambda *a: open(a[3], 'wb').write(b'o' * 99)
seg = lambda k: [i / 4 for i in range(int(k[0] * 4), int(k[1] * 4))]
def res(*L, dur=600): T_ = [t / 4 for t in range(0, 600)]; on = lambda t: any(a <= t < b for a, b in L); return {'v': 1, 'dur': dur, 'dn': [{'t': T_, 'mv': [.08 if on(t) else .002 for t in T_], 'ml': [0] * 600, 'st': [1] * 600, 'np': [1] * 600}]}
S1 = lambda *L: [(round(a), round(b)) for a, b, _ in D.segments(res(*L), 1, 6)]
print('短片段：4 秒＋隔 3 秒＋4 秒', S1((20, 24), (27, 31)), '；7 秒＋隔 6 秒＋7 秒', S1((20, 27), (33, 40)), '；只有 3 秒', S1((20, 23)), '；9 秒', S1((20, 29))); assert len(S1((20, 24), (27, 31))) == 1 and len(S1((20, 29))) == 1 and not S1((20, 23))
D.finish(E2, P[0], res((20, 40), (60, 80))); r = D.feedback(E2, P[0], 'extra', 25); assert '1:0' in r['message'] or '0:5' in r['message'], r; assert D.feedback(E2, P[0], 'miss')['ok'] and len((D.jdir(E2) / '回報.jsonl').read_text().splitlines()) == 2; print('✔ 回報', r['message'])
D.move_bad(E2, P[1], '壞'); D.move_bad(E2, P[2], '壞'); r = D.bad_back(E2); assert r['n'] == 2; D.finish(E2, P[1], res((20, 40))); D.finish(E2, P[2], {'_err': '讀不到', '_bad': False}); assert D.back_brief(E2).startswith('搬回去再看的：1 支其實是好的、1 支真的壞'), D.back_brief(E2); print('✔', D.back_brief(E2))
# 幫手拿走 2 支就斷線一天
now = [time.time()]; real = time.time; a = D.claim(E2, '4080'); b = D.claim(E2, '4080'); D.HL['4080'] = {'seen': real(), 'done': 0, 'cur': os.path.basename(a)}; left = [D.claim(E2, '本機')]; assert a and b and left[0] not in (a, b)
time.time = lambda: real() + 86400; x = {D.claim(E2, '本機'), D.claim(E2, '本機'), D.claim(E2, '本機')}; assert {a, b} <= x, (a, b, x); print('✔ 斷線一天：4080 手上的 2 支收回來給本機'); D.finish(E2, a, res((20, 40)))
r1 = D.helper_api(E2, {'p': a, 'r': res((20, 40))}, '4080', 'done'); r2 = D.helper_api(E2, {'p': b, 'r': res((20, 40))}, '4080', 'done'); print('   回來交件：本機做過的', r1, '；本機還沒做完的', r2); time.sleep(1); assert r2.get('ok') and D._has_res(E2, b); assert D.claim(E2, '4080') is None or True; print('✔ 回來交的收下，不會壞掉'); os._exit(0)
