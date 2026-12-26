"""🚦 停和繼續 80 項的驗收：真的中央＋假的跳舞 AI. 總開關關著也聽「先停」、放行、「繼續」解開自己的暫停、重開記得、剛開先問、LOG、q／for／block."""
import os, sys, json, time, types, shutil, threading, importlib.util
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(D0)), 'app'))
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sp = importlib.util.spec_from_file_location('sched', os.environ.get('TIK', '/home/claude/tik') + '/app/sched.py'); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
T = '/tmp/b2t/tfo'; shutil.rmtree(T, ignore_errors=True)
for x in ('src', 'out', 'cen'): os.makedirs(f'{T}/{x}')
PACKAGE_ROOT = T + '/cen'; APP_VERSION = 't'
def _side_module(n): return K
class Win:
    sysmon = types.SimpleNamespace(data={'cpu': 10})
    def _hlp_role(s): return False
    def pc_role(s): return 'main'
W = Win()
class Hd(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s): K.handle(W, s, 'GET')
    def do_POST(s): K.handle(W, s, 'POST')
srv = ThreadingHTTPServer(('127.0.0.1', 0), Hd); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start()
import vs_sched as C, vs_dance as D, vs_yield as Y
D.TK = False                                                                     # 先測「還沒交給 TikLive」的舊流程（停和繼續 80 項），最後才測交接
class Cf(dict):
    def set(s, k, v): s[k] = v
LG = []; Q = {'conv': 7}
def _q(s, a=()): return ([('.ts', 0, 'r', Q['conv'], 7 * 10 ** 9, 7 * 3600.0)] if Q['conv'] else []) if 'GROUP BY 1, 2, 3' in s else [] if 'ORDER BY' in s else [(0, 0, 0)]      # V0.9.23 還剩多少：排著 7 部 TS
class En:
    data = T; ff = 'ffmpeg'; ffprobe = 'ffprobe'; perf = types.SimpleNamespace(cpu=30, ram=40, gpu={'name': 'RTX 3060'}, gpus=[]); boot_go = True; bg_pause = {}; bg_auto = {}; cut_q = []; _cq = []
    cfg = Cf(dance={'src': T + '/src', 'out': T + '/out', 'lpar': 1, 'auto': True}, sched_url=f'http://127.0.0.1:{srv.server_port}', sched_secret=K.key(W), sched_me='3060')
    log = types.SimpleNamespace(w=lambda m, *a: LG.append(m), err=lambda *a: LG.append('ERR ' + str(a) + __import__('traceback').format_exc()))
    db = types.SimpleNamespace(one=lambda q, *a: (Q['conv'] if 'cv_state' in q else 0,), q=_q)
    def boot_left(s): return 0 if s.boot_go else 99
    def bg_running(s, k): return 0
    def bg_sched_hold(s, k): return ''
    def bg_set_pause(s, k, on, why=''): s.bg_pause.pop(k, None) if not on else s.bg_pause.update({k: True})
E = En(); C.ACTS = tuple(a for a in C.ACTS)
SC = '''#!/usr/bin/env python3
import sys, json, time, os
a = sys.argv; g = lambda k: a[a.index(k) + 1]; p = 0
while p < 100:
    time.sleep(.1)
    try:
        c = json.load(open(g('--ctl')))
        if c.get('cancel'): sys.exit(1)
        if c.get('pause'): continue
    except Exception: pass
    p += 2; json.dump({'pct': min(100, p), 'stage': 't'}, open(g('--prog') + '.t', 'w')); os.replace(g('--prog') + '.t', g('--prog'))
json.dump({'v': 1, 'dur': 600, 'kf': {'np': [1] * 90, 'st': [.5] * 90}, 'dn': []}, open(g('--out'), 'w'))
'''
p = str(D.adir(E)) + '/tlm_ai/tlm_ai'; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(SC); os.chmod(p, 0o755)
D.move_bad = lambda *a: None; D.ensure_ff = lambda E_: True; D._salvage = lambda E_, p, J, R: R; D.sb_start = lambda E_: None; D.sys_now = lambda E_: {}; D.av_prewarm = lambda *a: None
for i in range(4): open(f'{T}/src/a{i}-20260101-{i}.mp4', 'wb').write(os.urandom(300 + i))
def put(aid, on): r = K.set_cfg(W, {'holds': {f'SortCut/{aid}@3060': on}}); assert r['ok'], r; C.S['D'].poke()
def act(aid): return next((a for a in (K.st(W)['rep'].get(('3060', 'SortCut')) or {}).get('acts') or [] if a['id'] == aid), {})
def wait(f, s=10, what=''):
    t = time.time()
    while time.time() - t < s:
        if f(): return time.time() - t
        time.sleep(.1)
    raise SystemExit(f'✖ {what}：等了 {s} 秒 {act("dance")} {D.S["job"]} {LG[-6:]}')
# 剛開：先問，問到了才開始（按著先停的不會先跑）
put_ = K.set_cfg(W, {'holds': {'SortCut/dance@3060': True}}); C.S['t0'] = time.time(); C.start(E, '0.9.20'); assert C.gate('dance') and C.bgw('conv'); D.kick(E); wait(lambda: C.S['D'].r, what='連上')
assert not (C.S['D'].r or {}).get('enabled') and C.resp() is None; time.sleep(3); assert '先停' in C.gate('dance') and not D.S['job'].get('cur') and not C.bgw('conv'); C.S['D'].poke(); wait(lambda: act('dance').get('state') == 'wait' and act('dance').get('q') == 4, what='剛開就按著先停'); print('✔ 剛開先問；總開關關著也聽「先停」；q＝4、報「在等」', act('dance'))
put('dance', False); s = wait(lambda: act('dance').get('state') == 'run', 10, '繼續'); print(f'✔ 按「繼續」{s:.1f} 秒開始跑'); time.sleep(2)
put('dance', True); wait(lambda: act('dance').get('state') == 'wait', 8, '跑到一半先停'); p0 = D.S['job']['pct']; time.sleep(2); a = act('dance'); assert D.S['job']['paused'] and D.S['job']['pct'] == p0 and a['q'] in (3, 4), (a, p0, D.S['job']); print('✔ 跑到一半停在原地', a['q'], p0)
put('dance', False); s = wait(lambda: act('dance').get('state') == 'run', 10, '再繼續'); assert s < 10; print(f'✔ {s:.1f} 秒接著跑，進度留著', D.S['job']['pct'] >= p0)
assert any('停在這裡' in x and '先停' in x for x in LG) and any('繼續了' in x for x in LG), LG; assert not any('ERR' in x for x in LG), LG
# 自己的暫停：報 block，按繼續會解開；同一次不會再解第二次（重開也記得）
E.bg_pause['conv'] = True; C.S['qc'].clear(); C.S['D'].poke(); wait(lambda: act('conv').get('blk'), 8, 'block'); a = act('conv'); assert a['state'] == 'wait' and a['q'] == 7 and '暫停' in a['blk'], a; print('✔ 自己按的暫停：', a['blk'], a['q'])
assert a['wk'] == [{'w': 'TS 影片', 'n': 7, 'gb': 7.0, 'h': 7.0}] and '加入轉檔' in a['ab'], a; v = C.view(E); x = next(y for y in v['acts'] if y['id'] == 'conv'); assert x['work'][0]['n'] == 7 and x['all']['of'] == 7 and x['block'] and x['go'] is not None, x; assert all(y.get('ab') for y in K.st(W)['rep'][('3060', 'SortCut')]['acts']); print('✔ 中央收到：還有什麼、幾 GB、幾小時、每一格都有說明')
put('conv', True); time.sleep(1.5); put('conv', False); wait(lambda: not E.bg_pause, 8, '解開暫停'); n = E.cfg['sched_force']['conv']; assert n and n == C.free('conv') and C.free_any()
E.bg_pause['conv'] = True; C.S['D'].poke(); time.sleep(1.5); assert E.bg_pause, '同一次按的不能再解'; C.S['D'].stop(); C.S.update(D=None, sig=None, t0=time.time()); C.start(E); wait(lambda: C.S['D'].r); time.sleep(1.5); assert E.bg_pause; print('✔ 同一次只解一次，重開也記得')
E.boot_go = False; put('conv', True); time.sleep(1.2); put('conv', False); wait(lambda: not E.bg_pause and E.boot_go, 8, '又按一次'); print('✔ 又按一次＝再解一次')
# 不聽別的軟體叫停；慢慢加；停太久放掉模型
import json as _j; D.TLS.update(t=0, v=None); D.SBS['tl'] = {'want': True, 't': time.time()}; assert D.sb_share(E) == 90 and D.tl_share() is None; C.S['D'].r['actions'] = {}; assert D.sb_share(E) == 45; C.S['D'].poke()
C.S['ramp']['conv'] = time.time(); assert C.slow_n('conv', 5) == 1; C.S['ramp']['conv'] -= 31; assert C.slow_n('conv', 5) == 3; C.S['ramp']['conv'] -= 60; assert C.slow_n('conv', 5) == 5
wait(lambda: C.free('conv') and C.S['f0'].get('conv'), 8, '看到 force'); f_ = C.free('conv'); C.S['f0']['conv'] = (f_, time.time()); assert f_ and not C.forced('conv'); C.S['f0']['conv'] = (f_, time.time() - 80); assert C.forced('conv') == f_; a_ = C.S['D'].r['actions']['conv']; a_['mode'] = 'normal'; assert not C.free('conv') and not C.forced('conv'); C.S['f0'].clear(); a_['mode'] = 'force'; assert C.free('conv') == C.forced('conv') == f_; a_.pop('mode'); print('✔ 放行（照常）照設定的時段；強制繼續才不管（中央有寫 mode 就直接照它）')
time.sleep(1.5); put('conv', True); wait(lambda: C.bgw('conv')); C.S['h0']['conv'] = time.time() - 601; assert C.unload('conv'); print('✔ 別的軟體叫停不聽、第一分鐘慢慢加、停超過 10 分鐘放掉模型')
# ---- V0.9.22 交給 TikLive：調度的總開關開著、正在看的時候更新 → 手上那支照中央的份量看完（不會卡住等點頭）、不再接新的、出交接單、調度不再報 dance
put('conv', False); K.cfg(W)['enabled'] = True; K.st(W)['calc'] = None; C.S['D'].poke(); wait(lambda: C.resp(), 10, '打開總開關')
wait(lambda: act('dance').get('state') == 'run' and D.S['job'].get('cur') and 5 < float(D.S['job'].get('pct') or 0) < 60, 30, '在看'); cur = D.S['job']['cur']; n0 = len([f for f in os.listdir(T + '/dance') if len(f) == 25])
sys.modules.pop('vs_dance'); import vs_dance as D2; assert D2.TK and len(D2.oldies()) == 1 and not D2.S['job']['run']; D2.QUIET = 2; D2.HD['load'] = 0; D2.kick(E); t0 = time.time()
time.sleep(2.5); a = act('dance'); assert a.get('state') == 'run' and a.get('q') in (0, None), a; assert D2.hand_view(E)['st'] == 'stop'
wait(lambda: not D2.oldies(), 15, '手上那支看完'); s1 = time.time() - t0; assert s1 < 9, f'手上那支被卡住了：{s1:.1f} 秒'
wait(lambda: D2.hand_view(E)['st'] == 'done', 20, '出交接單'); d = json.load(open(T + '/dance/' + D2.HAND)); ok = [x['n'] for x in d['items'] if x['st'] == 'ok']; assert cur in ok and len(ok) == n0 + 1 and len(d['items']) == 4, (cur, ok, n0)
C.S['D'].poke(); wait(lambda: not act('dance') and act('conv'), 10, '調度不再報 dance'); time.sleep(3); assert len([f for f in os.listdir(T + '/dance') if len(f) == 25]) == n0 + 1 and not D2.S['job']['run']
print(f'✔ 交給 TikLive：總開關開著時手上那支 {s1:.1f} 秒看完（沒被卡住）、沒有再接新的、交接單出了、調度不再報 dance', d['sum']); D = D2; D.HD['frz'] = False
# 幫別台：for；檔名不外流
D.HS['scs'] = {'x': 1}; D.HS['sc'] = {'n': 1, 'pct': 5}; D.S['job']['stop'] = True; wait(lambda: not D.S['job']['run'], 12); E.cfg['dance'] = dict(E.cfg['dance'], helper={'on': True, 'master': 'https://the_tower_3060.x.ts.net', 'key': 'k', 'name': 'x'}); C.S['me'] = '4080'
assert C._for(E, 'dance') == '3060', C._for(E, 'dance'); assert C._clean(r'等 E:\影片\a b.mp4 好 http://x/y?token=1') == '等 … … 好 …', C._clean(r'等 E:\影片\a b.mp4 好 http://x/y?token=1')
rep = json.dumps(C.S['D'].report(), ensure_ascii=False); assert T not in rep and '.mp4' not in rep and K.key(W) not in rep; assert not any('ERR' in x for x in LG), LG; print('✔ 幫 3060 算會寫 for；沒有檔名、路徑、金鑰'); print('\n'.join(x for x in LG if '🚦' in x)); sys.stdout.flush(); os._exit(0)
