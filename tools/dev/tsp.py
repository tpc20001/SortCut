"""📊 每個功能在做什麼、多快、還剩多少（vs_spd.py）：真的引擎和資料庫、假的時鐘；有 TikLive 的 sched.py 就真的拿它來收（欄位不能被它丟掉）."""
import os, sys, time, json, types, tempfile, collections, importlib.util
A = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'); sys.path.insert(0, A); os.environ['VIDEOSIFT_SELFTEST'] = '1'
from pathlib import Path
import core, vs_spd as P, vs_sched as C, vs_gentle as VG, vs_xfer as X
T0 = 1_800_000_000.0; NOW = [T0]; CLK = types.SimpleNamespace(time=lambda: NOW[0], perf_counter=time.perf_counter, sleep=lambda s: None); P.time = CLK
R = Path(tempfile.mkdtemp()); [(R / d).mkdir() for d in ('Data', 'LOG', 'UPDATE')]; ERR = []
E = core.Engine(R, start=False, version='0.0.0'); E.log.err = lambda *a: ERR.append(str(a) + __import__('traceback').format_exc())
V = R / '影片庫'; V.mkdir(); OFF = str(R / '沒接上的硬碟'); E.cfg.d['roots'] = [str(V), OFF]
def rows(L):
    E.db.xm('INSERT INTO files(path,root,folder,name,ext,size,dur,probed,has_v,cv_state,cv_t,cv_osz,cv_nsz,cv_redo,th_state,cv_q) VALUES(?,?,?,?,?,?,?,1,1,?,?,?,?,?,?,?)', L)
G9 = 10 ** 9; H = 3600.0; k = 0
def r(ext, n, z, d, st=1, t=0, o=0, nz=0, redo=0, root=None, th=2):
    global k; L = []; root = root or str(V)
    for _ in range(n): k += 1; L.append((f'{root}/{k}{ext}', root, root, f'{k}{ext}', ext, z, d, st, t, o, nz, redo, th, k))
    rows(L)
r('.ts', 200, 5 * G9, 2 * H); r('.avi', 40, 1 * G9, H); r('.MP4', 20, 3 * G9, H); r('.mp4', 6, G9, H, redo=1); r('.ts', 9, G9, H, root=OFF)
r('.mp4', 4, 2 * G9, H, st=3, t=T0 - 7200, o=5 * G9, nz=2 * G9); r('.avi', 1, G9, H, st=6, t=T0 - 7200, o=G9, nz=2 * G9); r('.mp4', 7, 2 * G9, H, st=3, t=T0 - 90000, o=5 * G9, nz=2 * G9); r('.ts', 3, G9, H, st=4)
def settle(n=200):
    for _ in range(n):
        if not P.S['q'] and P.S.get('th') is None: return
        time.sleep(.02)
    raise SystemExit('✖ 後面那條線沒做完')
def more(aid, st='run', **k):
    P.more(E, aid, st, **k); settle(); return P.more(E, aid, st, **k)
def run(sec, f=None, busy=(), step=5):
    for _ in range(int(sec / step)):
        NOW[0] += step; f and f(step); P.tick(E, busy)
# 🔁 轉檔：排著什麼、多大、多長、做了多少、沒接上的不算
P.tick(E); o = more('conv', 'idle'); W = {w['what']: w for w in o['work']}
assert list(W) == ['TS 影片', 'MP4 影片', 'AVI 影片', '重轉的影片', '硬碟沒接上的'] and W['硬碟沒接上的'] == {'what': '硬碟沒接上的', 'n': 9} and W['TS 影片'] == {'what': 'TS 影片', 'n': 200, 'gb': 1000.0, 'h': 400.0} and W['MP4 影片']['n'] == 20 and W['重轉的影片']['n'] == 6, W
assert o['speed'] == {'n': 5, 'h': 5.0, 'unit': '倍速'} and o['got'] == '省下 12 GB' and 'bad' not in o and o['q'] == 266 and '加入轉檔' in o['about'] and 'cur' not in o and 'now' not in o['speed'], o
# 兩部一起轉、各 3 倍速 → 現在 6 倍速；轉完一部、收尾、抽查；讓路時平均會掉
class Pr: out_us = 0
def act(i, ext, z, d, ph='enc'): E.cv_active[i] = {'id': i, 'name': 'x', 'path': 'x', 'pct': 0, 'phase': ph, 'proc': Pr(), 'speed': '3.0x', 'size': z, 'dur': d, 'ext': ext, 't0': NOW[0]}; return E.cv_active[i]
E.db.x('UPDATE files SET cv_state=2 WHERE id IN (1,2)'); a, b = act(1, '.ts', 5 * G9, 7200.0), act(2, '.ts', 5 * G9, 7200.0)
def go(J, x):
    def f(s): J['proc'].out_us += s * x * 1e6; J['pct'] = min(90, J['proc'].out_us / 1e6 / J['dur'] * 90)
    return f
ga, gb = go(a, 3), go(b, 3); P.tick(E, {'conv'}); o = more('conv'); assert o['speed']['now'] == 6.0 and 'avg' not in o['speed'], ('剛開始用 FFmpeg 說的', o)
run(600, lambda s: (ga(s), gb(s)), {'conv'}); o = more('conv'); assert abs(o['speed']['now'] - 6) < .1 and abs(o['speed']['avg'] - 6) < .2 and o['cur'] == {'what': '影片', 'n': 2, 'gb': 10.0, 'h': 4.0} and 20 < o['prog'] < 25, o
assert o['all']['of'] == 266 and o['all']['n'] == 0 and 0 < o['all']['p'] < 1, o['all']
a['phase'] = 'finish'; run(60, gb, {'conv'}); E.cv_done_log.append((NOW[0], 7200.0, 5 * G9, G9)); E.db.x('UPDATE files SET cv_state=3, cv_t=?, cv_osz=?, cv_nsz=? WHERE id=1', (NOW[0], 5 * G9, G9)); E.cv_active.pop(1); run(5, gb, {'conv'})
d = P.day('conv'); assert d[0] == 1 and abs(d[1] - (7200 + b['proc'].out_us / 1e6)) < 1, ('轉完的那一部整部都算進去', d, b['proc'].out_us)
NOW[0] += 70; b['phase'] = 'check'; o = more('conv'); assert o['cur']['what'] == 'TS 影片 抽查畫質' and 'now' not in o['speed'] and o['speed']['n'] == 6 and o['got'] == '省下 16 GB' and o['all']['n'] == 1, o
b['phase'] = 'enc'; v0 = P.avg('conv', 1); run(1800, None, {'conv'}); o = more('conv'); assert o['speed']['now'] == 0 and P.avg('conv', 1) < v0 / 2, ('讓路停著的時間也算', o['speed'], v0); v1 = P.avg('conv', 1); run(1800); assert P.avg('conv', 1) == v1, '自己按停的不算'
r('.ts', 2, G9, H, st=4); NOW[0] += 70; more('conv'); assert more('conv')['bad'] == 2, '最近一天失敗幾件（以前就失敗的不算）'
P.tick(E, {'conv'}); more('conv'); NOW[0] += 16 * 60; o = more('conv'); assert o['still'] >= 16, o; b['enc'] = '換一個設定'; assert 'still' not in more('conv')      # 手上這件沒動靜
# 帳本：重開接得上；超過 24 小時的不算
P.save(E, True); j = json.load(open(E.data / 'sched_speed.json')); assert j['bt'].get('conv') == T0 + 0 or j['bt']['conv'] >= T0; d0 = P.day('conv'); P.S.update(led=None, cum={}, ring={}, seen={}, c={}); P._led(E); d1 = P.day('conv'); assert all(abs(x - y) < 1 for x, y in zip(d0, d1)), (d0, d1)
t_ = NOW[0]; NOW[0] += 86400 * 1.2; assert P.day('conv') == [0] * 4; NOW[0] = t_; E.cv_active.clear()
# 🖼 預覽圖
r('.ts', 50, G9, H, st=0, th=0); P.tick(E); E.th_active[7] = {'pct': 40, 't0': 0, 'lane': ''}
def th(s): E.th_done_log.append((NOW[0], 600.0, ''))
run(900, th, {'thumb'}); o = more('thumb'); assert o['work'] == [{'what': '影片', 'n': 50, 'gb': 50.0, 'h': 50.0}] and abs(o['speed']['now'] - 120) < 3 and abs(o['left_s'] - 50 * 3600 / 120) < 60 and o['prog'] == 40 and o['cur'] == {'what': '影片', 'n': 1}, o
E.th_active.clear()
# ✂ 剪片
J = {'segs': [(0, 60), (100, 160)], 'task': {'pct': 50}, 't_start': NOW[0], 'state': 'run'}; E.cut_cur = J; E.cut_q.append({'segs': [(0, 1800)]}); P.tick(E, {'cut'}); NOW[0] += 5; J['task']['pct'] = 100; J.update(state='done', t_end=NOW[0]); E.cut_hist.append(J); E.cut_cur = None; P.tick(E, {'cut'})
o = more('cut'); assert o['work'] == [{'what': '要剪的影片', 'n': 1, 'h': 0.5}] and abs(P.day('cut')[1] - 120) < 1, (o, P.day('cut')); E.cut_q.clear()
# 🚛 搬檔：還有幾 GB、每秒幾 MB；跳過的不算速度；🚚 搬硬碟和 📤 複製也算
L = {'run': True, 'pause': False, 'total_b': 100 * G9, 'total_n': 1000, 'done_b': 0, 'done_n': 0, 'skip': 0, 'scan': False, 'cur': 'x', 'cur_sz': 4 * G9, 'cur_b': 0, 'rb': 0, 'hist': [], 'fail': []}
E.__dict__['_xferG'] = {'live': {1: L}, 'est': {1: {'n': 1000, 'b': 100 * G9, 'scan': False}, 2: {'n': 5, 'b': 20 * G9, 'scan': False}}}
E.cfg.d['xferq'] = [{'id': 1, 'state': 'run', 'mode': 'move', 'src': [], 'dst': ''}, {'id': 2, 'state': 'wait', 'mode': 'copy', 'src': [], 'dst': ''}, {'id': 3, 'state': 'done', 'mode': 'copy', 'src': [], 'dst': ''}]; P.tick(E, {'xfer'})
L['done_b'] = 30 * G9; L['skip'] = 300                                           # 一開始就跳過 30 GB：不能算成很快
def mv(s): L['done_b'] += 40 * 10 ** 6 * s; L['rb'] += 40 * 10 ** 6 * s; L['cur_b'] = min(4 * G9, L['cur_b'] + 40 * 10 ** 6 * s); L['done_n'] += 1
run(600, mv, {'xfer'}); o = more('xfer'); W = {w['what']: w for w in o['work']}
assert abs(o['speed']['now'] - 40) < 1 and abs(o['speed']['avg'] - 40) < 1 and o['speed']['unit'] == 'MB/s' and o['got'] == '搬了 24 GB' and abs(o['left_s'] - 66 * G9 / 40e6) < 60 and W['要複製的檔'] == {'what': '要複製的檔', 'n': 5, 'gb': 20.0} and W['要搬的檔']['gb'] == 46.0 and o['cur'] == {'what': '檔案', 'n': 1, 'gb': 4.0} and o['prog'] == 45.0, o
E.cfg.d['disk_move'] = {'state': 'run', 'done_b': 0, 'done_n': 0}; E._mv_st.update(run=True, total_b=500 * G9, total_n=50, rb=0); o = more('xfer'); assert any(w['what'] == '搬硬碟的檔' and w['gb'] == 500.0 for w in o['work']), o; x = C._xfer(E); assert x and x['note'].endswith('/1050 個'), x
E.cfg.d['xferq'][1]['msg'] = '等硬碟 K: 接上'; L['fail'].append(1); P.tick(E, {'xfer'}); o = more('xfer'); assert o['ask'] == '接上硬碟 有 1 筆搬檔在等它' and o['bad'] == 1, o; E.cfg.d['disk_move'] = {}; E._mv_st['run'] = False; E.__dict__.pop('_xferG'); E.cfg.d['xferq'] = []; assert C._xfer(E) is None
# 🧠 AI 大腦：照片、影片分開；影片多長用看過的估；硬碟沒接上的另外寫
import vs_brain2 as B, vs_b2_worker as BW, sqlite3
bd = B.ddir(E); bd.mkdir(parents=True, exist_ok=True); c = sqlite3.connect(bd / 'brain2.sqlite3'); c.executescript(BW.DDL if isinstance(BW.DDL, str) else ''.join(BW.DDL)); sep = os.sep
ins = lambda n, kd, z, d, st, t=0.0, root=str(V): c.executemany('INSERT INTO files(path, folder, kind, size, mtime, state, dur, t) VALUES(?,?,?,?,0,?,?,?)', [(f'{root}{sep}b{kd}{st}{t}{i}.x', root, kd, z, st, d, t) for i in range(n)])
ins(500, 'p', 4 * 10 ** 6, 0, 0); ins(83, 'v', G9 // 2, 0, 0); ins(1000, 'p', 4 * 10 ** 6, 0, 1); ins(120, 'p', 4 * 10 ** 6, 0, 1, T0 + 10); ins(100, 'v', G9, 1000.0, 1); ins(30, 'v', G9, 1000.0, 1, T0 + 10); ins(77, 'p', G9, 0, 0, root=OFF); c.commit()
E.cfg.d['b2_roots'] = [{'path': str(V), 'photo': True, 'video': True}, {'path': OFF, 'photo': True, 'video': False}]; E.cfg.d['b2_job'] = {'on': True, 'phase': 'photos'}; NOW[0] = T0 + 5000; P.S['t'] = NOW[0]
ev = {'job': {'run': True, 'phase': 'photos', 'state': 'run', 'done': 0, 'left': 500, 't0': 1}}; sys._vs_b2G = B.G; B.G['ev'] = ev; P.tick(E, {'ai_brain'})
def ph(s): ev['job']['done'] += 15
run(600, ph, {'ai_brain'}); o = more('ai_brain'); W = {w['what']: w for w in o['work']}
assert W['照片'] == {'what': '照片', 'n': 500, 'gb': 2.0, 'x': 3.0, 'u': '張/秒', 's': 167}, W; assert W['影片']['n'] == 83 and W['影片']['gb'] == 41.5 and abs(W['影片']['h'] - 41.5 * 1000 / 3600) < .1 and 'x' not in W['影片'] and 'left_s' not in o, W
assert o['speed'] == {'now': 3.0, 'avg': 3.0, 'n': 120, 'unit': '張/秒'} and o['q'] == 583 and o['prog'] == round(1120 / 1620 * 100, 1) and W['硬碟沒接上的'] == {'what': '硬碟沒接上的', 'n': 77} and o['got'] == '看了照片 120 張、影片 8.3 小時' and 'cur' not in o and o['note'] == '看照片', o
ev['job'].update(phase='videos', done=0, done_sec=130000.0, t0=2, x=11.5, cur=f'{V}{sep}bv00.00.x'); P.tick(E, {'ai_brain'}); o = more('ai_brain'); assert o['speed']['now'] == 11.5 and o['speed']['unit'] == '倍速' and o['cur'] == {'what': '影片', 'gb': 0.5, 'h': 0.14}, o
def vd(s):
    if int(NOW[0]) % 50 == 0: ev['job']['done'] += 1; ev['job']['done_sec'] += 500.0
run(1500, vd, {'ai_brain'}); o = more('ai_brain'); W = {w['what']: w for w in o['work']}; assert abs(o['speed']['now'] - 10) < .6 and abs(W['影片']['x'] - 10) < .6 and abs(o['left_s'] - (167 + 41500 / 10)) < 300 and o['speed']['h'] == 8.33, (o, W)
x = more('brain_b', owner=False); assert list(x) == ['about'], x; assert C._own('ai_brain', {'brain_b': 1}) is False and C._own('brain_b', {'brain_b': 1}) and C._own('conv', {})
E.cfg.d['b2_job'] = {'on': False, 'phase': 'done'}; ev['job'] = {}; NOW[0] += 100; o = more('ai_brain', 'idle'); assert 'work' not in o and 'now' not in o['speed'] and 'left_s' not in o, o; c.close()
# 🗂 整理、🗜 瘦身（真的整理引擎）
import fc_core
R2 = Path(tempfile.mkdtemp()); [(R2 / d).mkdir() for d in ('Data', 'LOG', 'UPDATE')]; F = fc_core.Engine(R2, start=False, version='0'); sys.modules['fc_app'] = types.SimpleNamespace(ENG=F)
F.db.xm("INSERT INTO files(path,root,size,mtime,ext,kind,seen,meta,health,dur,state) VALUES(?,?,?,0,?,?,0,?,?,?,'')", [(f'{V}{sep}f{i}.jpg', str(V), 10 ** 6, '.jpg', 'photo', 1 if i < 60 else 0, 'ok' if i < 30 else '', 0) for i in range(100)] + [(f'{V}{sep}g{i}.mp4', str(V), G9, '.mp4', 'video', 1, 'ok', 3600.0) for i in range(5)])
F.fc_run['meta'] = [0, 0]; P.tick(E, {'tidy'})
def td(s): F.fc_run['meta'][0] += 10
run(600, td, {'tidy'}); o = more('tidy'); assert o['work'] == [{'what': '讀拍攝資訊', 'n': 40, 'gb': .04}, {'what': '檢查有沒有壞', 'n': 70, 'gb': .07}] and o['speed']['now'] == 2.0 and o['speed']['unit'] == '件/秒' and o['left_s'] == 55, o
ids = [int(x[0]) for x in F.db.q("SELECT id FROM files WHERE kind='video'")]; S_ = F.slim.st; S_.update(run=True, n=2, total=5, ok=1, bad=0, keep=0, pct=0, phase='轉檔 CQ 28', dur=3600.0, sz=G9, ids=ids, src='x', cur='x'); P.tick(E, {'slim'})
def sl(s): S_['pct'] = min(99, S_['pct'] + 1)
run(400, sl, {'slim'}, 4); o = more('slim'); assert o['work'] == [{'what': '大檔影片', 'n': 3, 'gb': 3.0, 'h': 3.0}] and o['all'] == {'p': 20.0, 'n': 1, 'of': 5} and o['cur'] == {'what': '影片', 'n': 1, 'gb': 1.0, 'h': 1.0} and abs(o['speed']['now'] - 9) < .5, o; assert 'ids' not in F.slim.status()
S_['run'] = False
# 🚦 整份回報：每一格都有說明；沒有檔名、路徑；TikLive 收得進去、字沒有被它吃掉
P.time = time; C.S['E'] = E; P.S['t'] = 0
E.db.x('UPDATE files SET cv_state=1 WHERE id IN (2)'); L = C.actions(E); settle(); L = C.actions(E); J = json.dumps(L, ensure_ascii=False); assert all(a.get('about') for a in L) and str(R) not in J and '.mp4' not in J and '影片庫' not in J, J
a = {x['id']: x for x in L}; assert a['conv']['q'] == 265 and sum(w['n'] for w in a['conv']['work']) == 265 + 9 and 'all' in a['conv'], a['conv']; print(json.dumps(a['conv'], ensure_ascii=False)); print('整份', len(J.encode()), 'bytes')
f = os.environ.get('TIK', '/home/claude/tik') + '/app/sched.py'
if os.path.exists(f):
    sp = importlib.util.spec_from_file_location('sched', f); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
    for x in L:
        assert K._txt(x['about'], 60) == x['about'], x['about']; assert not x.get('block') or K._txt(x['block'], 40) == x['block'], x['block']
        for w, v in zip(x.get('work') or [], K._wks(x.get('work') or [])): assert v['w'] == w['what'] and v['n'] == w.get('n'), (w, v)
        if x.get('speed'): v = K._spd(x['speed']); assert v and v['u'] == x['speed']['unit'], (x['speed'], v)
        assert not x.get('got') or K._txt(x['got'], 24) == x['got'], x['got']
    for w in ('接上硬碟 有 3 筆搬檔在等它', '接上放上傳資料夾的硬碟 有 3 個在等', '放上傳資料夾的硬碟滿了 清一點空間再按繼續'): assert K._txt(w, 40) == w, w
    for w in ('TS 影片 抽查畫質', 'M2TS 影片 抽查畫質', '清空來源的檔', '要放去上傳的'): assert K._wk({'what': w, 'n': 1})['w'] == w, w
    print('✔ TikLive 的調度中心收得進去')
# 🚫 TikLive 的兩個暫存資料夾：不掃、不搬、不轉；以前掃進來的拿掉
for d in ('TikLive 工作暫存', 'TikLive 舊帳號暫存'):
    for q in (V / d, V / 'A' / d): q.mkdir(parents=True); (q / 'a.mp4').write_bytes(b'1' * 5000)
(V / 'A' / 'ok.mp4').write_bytes(b'1' * 5000); E.cfg.d['roots'] = [str(V)]; E.scan_st['running'] = True; E.retired = False; E._scan([str(V)])
G = [x[0] for x in E.db.q("SELECT name FROM files WHERE missing=0 AND folder LIKE '%暫存%'")]; assert not G and E.db.one("SELECT COUNT(*) FROM files WHERE name='ok.mp4' AND missing=0")[0] == 1, G
import fc_fcore; assert [os.path.basename(x[0]) for x in fc_fcore.walk(str(V))] == ['ok.mp4'] and [os.path.basename(x[0]) for x in X._walk(str(V))] == ['ok.mp4']
E.db.x("INSERT INTO files(path,root,folder,name,ext,size,cv_state) VALUES('z1',?,?,'z1','.ts',1,1)", (str(V), 'F:\\舊\\TikLive 工作暫存\\x')); sl_ = core.time.sleep; core.time.sleep = lambda s: None; E._tk_clean(); core.time.sleep = sl_
z = E.db.one("SELECT missing, cv_state FROM files WHERE path='z1'"); assert tuple(z) == (1, 0), tuple(z); assert VG.tkd('E:\\TikLive 舊帳號暫存') and VG.tkd('/a/TikLive 工作暫存/b.mp4') and not VG.tkd('E:\\TikLive\\工作暫存')
F.db.x("INSERT INTO files(path,root,size,mtime,ext,kind,seen,state) VALUES(?,?,1,0,'.mp4','video',0,'')", (str(V / 'TikLive 工作暫存' / 'a.mp4'), str(V))); assert F.tk_mark() == 1 and F.tk_mark() == 0
W = BW.Worker.__new__(BW.Worker) if hasattr(BW, 'Worker') else None
if W is not None: W.ex = (); assert W.in_ex(f'{V}{sep}TikLive 工作暫存{sep}b') and not W.in_ex(str(V)) and W.in_ex(str(V / 'A' / 'TikLive 舊帳號暫存'))
assert not ERR, ERR; print('✔ 速度、手上的、還剩多少、成果、要處理的；TikLive 的暫存跳過'); sys.stdout.flush(); os._exit(0)
