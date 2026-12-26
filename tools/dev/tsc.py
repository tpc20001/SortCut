"""🚦 效能調度中心的客戶端：接真的中央（TikLive 的 app/sched.py，路徑用 TIK= 指定）跑一遍；沒有就只跑「中央壞掉」那半."""
import os, sys, time, json, types, threading, shutil, subprocess, socket, importlib.util, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import h
B, E, _D, _Y = h.setup(); E.perf = types.SimpleNamespace(cpu=33.0, ram=41.0, gpu={'name': 'NVIDIA GeForce GTX 1080 Ti / RTX 3060', 'util': 50, 'mem': 4096, 'mem_t': 12288}); E.bg_running = lambda k: 0
import vs_sched as C
TIK = os.environ.get('TIK', '/home/claude/tik') + '/app/sched.py'; MODE = {'m': 'ok'}
spec = importlib.util.spec_from_file_location('sched', TIK); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
shutil.rmtree('/tmp/b2t/cen', ignore_errors=True); os.makedirs('/tmp/b2t/cen'); PACKAGE_ROOT = '/tmp/b2t/cen'; APP_VERSION = 'test'
def _side_module(n): return K
class Win:
    sysmon = types.SimpleNamespace(data={'cpu': 10})
    def _hlp_role(s): return False
    def pc_role(s): return 'main'
W = Win()
class Hd(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def go(s, m):
        x = MODE['m']
        if x == 'slow': time.sleep(9)
        if x == 'bad': b = b'<html>oops'; s.send_response(200); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b); return
        if x == 'odd': b = json.dumps({'ok': True, 'enabled': True, 'actions': {'ai_brain': 'x', 'dance': {'go': None, 'share': 'zz'}}, 'cpu_share': 'q', 'next_s': 'w', 'peers': None}).encode(); s.rfile.read(int(s.headers.get('Content-Length') or 0)); s.send_response(200); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b); return
        if x == '500': return s.send_error(500)
        K.handle(W, s, m)
    def do_GET(s): s.go('GET')
    def do_POST(s): s.go('POST')
srv = ThreadingHTTPServer(('127.0.0.1', 0), Hd); srv.daemon_threads = True; PT = srv.server_port; threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{PT}'
assert C.gate('ai_brain') == '' and C.resp() is None and not C.ready(E); C.start(E, '0.9.10'); assert C.S.get('D') is None; print('✔ 沒設定：不開線、照原本的')
assert not C.setup(E, {'url': 'ftp://x'})['ok'] and not C.setup(E, {'key': '短'})['ok']
C.setup(E, {'url': U, 'key': 'f' * 48}); time.sleep(2.5); v = C.view(E); assert v['mode'] == 'fallback' and '金鑰' in v['tip'], v
C.setup(E, {'key': K.key(W)}); h.wait(lambda: C.view(E)['mode'] == 'view', 10, what='連上'); assert C.resp() is None and C.gate('dance') == ''; v = C.view(E); assert v['me'] == '3060' and K.key(W) not in json.dumps(v) and v['open'].startswith(U + '/view#v=') and C.test(E)['tests'][0][1]; print('✔ 連上了；調度關著＝照原本的；兩張卡也認得是 3060')
rep = json.dumps(C.S['D'].report(), ensure_ascii=False); assert K.key(W) not in rep and '/tmp' not in rep; print('  ', rep[:300])
K.cfg(W)['enabled'] = True; K.st(W)['calc'] = None; C.S['D'].poke(); h.wait(lambda: C.resp(), 10, what='開啟')
def comfy(state, ex=True): return K.ingest(W, {'v': 2, 'from': '3060', 'app': 'ComfyRemote', 'actions': [{'id': 'gen_video', 'label': '生影片', 'kind': 'compute', 'exclusive': ex, 'state': state}]})
# --- AI 大腦：開工先問、叫停、放掉模型、接著做完
if not os.path.isdir('/tmp/b2t/media'): subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'mk.py'), '/tmp/b2t/media'], check=True)
M3 = '/tmp/b2t/media3'
if not os.path.isdir(M3) or len(os.listdir(M3)) < 9000: os.makedirs(M3, exist_ok=True); subprocess.run(['/usr/local/bin/python3', '-c', f"from PIL import Image\nfor i in range(9000): Image.new('RGB', (64, 48), (i % 251, i % 241, i % 256)).save('{M3}/p%05d.jpg' % i)"], check=True)
SL = [1]; osh = C.share; C.share = lambda a: 6.0 if a == 'ai_brain' and SL[0] else osh(a)      # 假模型太快：放慢才看得到讓路
B.root_add(E, M3); B.job_start(E)
ST = lambda a: K.st(W)['rep'].get(('3060', 'SortCut'), {}).get('acts') and {x['id']: x['state'] for x in K.st(W)['rep'][('3060', 'SortCut')]['acts']}[a]
h.wait(lambda: ST('ai_brain') == 'run', 60, .1, what='AI 大腦在跑'); print('✔ AI 大腦：先問、拿到、才跑', C.S['D'].r['actions']['ai_brain'])
t0 = time.time(); r = comfy('wait'); go = h.wait(lambda: comfy('wait')['actions']['gen_video']['go'], 40, .3, what='讓出來'); print(f'✔ ComfyRemote 要整張卡：{time.time() - t0:.1f} 秒拿到'); assert time.time() - t0 < 15
for i in range(8): comfy('run'); time.sleep(1)
a = h.cnt(); comfy('run'); time.sleep(3); assert h.cnt() == a and ST('ai_brain') == 'wait', (a, h.cnt()); print('✔ 讓路中真的停著', a, B.G.get('yld'))
SL[0] = 0; comfy('idle'); h.wait(lambda: not B.job_get(E).get('on'), 200, what='AI 大腦做完'); print('✔ 接著做完了', h.cnt()); assert not h.cnt().get('p0') and not h.cnt().get('v0')
h.wait(lambda: ST('ai_brain') == 'idle', 30, what='做完報 idle')
# --- 跳舞：重新載入真的 vs_dance，假的 tlm_ai
sys.modules.pop('vs_dance'); import vs_dance as D; D.TK = False; D.S['job']['run'] = True; D.S['job']['cur'] = 'x.mp4'; T = '/tmp/b2t/tsc'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/tlm_ai')
open(T + '/tlm_ai/tlm_ai', 'w').write('''#!/usr/bin/env python3
import sys, json, time
a = sys.argv; g = lambda k: a[a.index(k) + 1]; p = 0; n = float(open('/tmp/b2t/tsc/sec').read())
while p < 100:
    time.sleep(.2)
    try:
        c = json.load(open(g('--ctl')))
        if c.get('cancel'): sys.exit(1)
        if c.get('pause'): continue
    except Exception: pass
    p += 20 / n; json.dump({'pct': min(100, p), 'stage': 't'}, open(g('--prog'), 'w'))
json.dump({'v': 1, 'dur': 100, 'kf': {'np': [1], 'st': [1]}, 'dn': []}, open(g('--out'), 'w'))
'''); os.chmod(T + '/tlm_ai/tlm_ai', 0o755); D.adir = lambda E_: __import__('pathlib').Path(T); D.jdir = lambda E_: __import__('pathlib').Path(T)
def dance(sec):
    open(T + '/sec', 'w').write(str(sec)); R = {}
    def go():
        J = {'stop': False, 'pct': 0}
        try: D._sc_gate(J); R['r'] = D._scan1(E, '/x.mp4', J)
        except D.GiveUp: R['give'] = True
        except Exception as ex: R['ex'] = ex
    th = threading.Thread(target=go); th.start(); return th, R
C.S['go'].clear(); th, R = dance(400); h.wait(lambda: ST('dance') == 'run', 15, what='跳舞在跑'); time.sleep(3); t0 = time.time(); h.wait(lambda: comfy('wait')['actions']['gen_video']['go'], 40, .3, what='跳舞讓出來'); th.join(5); assert R.get('give'), R; print(f'✔ 跳舞剛開始就被叫停：放回去排隊，{time.time() - t0:.1f} 秒讓出來')
th, R = dance(8); time.sleep(4); assert th.is_alive() and ST('dance') == 'wait', ST('dance'); comfy('idle'); th.join(40); assert R.get('r'), R; print('✔ 還沒開始的：等到可以才開始')
th, R = dance(12); time.sleep(6); t0 = time.time(); [(comfy('wait'), time.sleep(1)) for _ in range(9)]; th.join(20); assert R.get('r') and time.time() - t0 < 30, R; print('✔ 快看完的：讓它看完'); comfy('idle'); D.S['job']['run'] = False
# --- 份量：TikLive 也在搶（中 2：低 1）
def tl(s): return K.ingest(W, {'v': 2, 'from': '3060', 'app': 'TikLive', 'actions': [{'id': 'ai_dance', 'label': 'AI 看跳舞', 'kind': 'compute', 'state': s}]})
D.S['job']['run'] = True; C.S['go']['dance'] = time.time() + 30; tl('run'); C.S['D'].poke(); time.sleep(1); tl('run'); C.S['D'].poke(); time.sleep(1.5); print('  份量', D.ai_cap(E), 'cpu', C.cpu(), C.S['D'].r['peers']); assert 25 <= D.ai_cap(E) <= 40 and C.peer('TikLive') and D.sb_share(E) == 100
D.S['job']['run'] = False; C.S['go'].clear()
v = C.view(E); json.dump(v, open('/tmp/b2t/sched_view.json', 'w'), ensure_ascii=False)
import urllib.request as ur; hd = {'X-Sched-View': v['open'].split('#v=')[1]}; st = json.loads(ur.urlopen(ur.Request(U + '/api/sched/state', headers=hd)).read()); assert '3060' in st['machines']; print('✔ 只能看的金鑰打得開公版畫面的資料')
# --- V0.9.15 每個功能單獨控制：順位、先停、放行、先做、先停太久
def put(**k): r = K.set_cfg(W, k); assert r['ok'], r; C.S['D'].poke(); time.sleep(1.2)
A_ = lambda i: C.S['D'].r['actions'][i]
tl('idle'); put(tiers={'SortCut/dance@3060': 3, 'SortCut/ai_brain@3060': 1}); assert C.S['D'].order(['ai_brain', 'dance'])[0] == 'dance'; put(tiers={'SortCut/dance@3060': 1, 'SortCut/ai_brain@3060': 3}); assert C.S['D'].order(['dance', 'ai_brain'])[0] == 'ai_brain'; print('✔ 順位改了，先後跟著變')
put(tiers={'SortCut/dance@3060': 2, 'SortCut/ai_brain@3060': 2}); C.S['go'].clear(); D.S['job']['run'] = True
th, R = dance(30); h.wait(lambda: ST('dance') == 'run', 15, what='跳舞在跑'); time.sleep(2); put(holds={'SortCut/dance@3060': True}); time.sleep(3)
J0 = open(T + '/sec').read(); assert ST('dance') == 'wait' and th.is_alive() and '先停' in C.gate('dance'); assert C.gate('ai_brain') is not None and A_('ai_brain')['go']; print('✔ 先停：停在原地、別的功能照跑', C.gate('dance'))
v = C.view(E); assert next(x for x in v['mine'] if x['id'] == 'dance')['why']; json.dump(v, open('/tmp/b2t/sched_view.json', 'w'), ensure_ascii=False)
put(holds={'SortCut/dance@3060': False}); th.join(60); assert R.get('r'), R; print('✔ 放行：自己接著做完，不算失敗')
C.DROP = 4; th, R = dance(200); h.wait(lambda: ST('dance') == 'run', 15, what='跳舞在跑'); put(holds={'SortCut/dance@3060': True}); th.join(20); assert R.get('give'), R; print('✔ 先停太久：AI 關掉、放回排隊（不是失敗）'); put(holds={'SortCut/dance@3060': False}); C.DROP = 600
th, R = dance(200); h.wait(lambda: ST('dance') == 'run', 15, what='跳舞在跑'); time.sleep(1); t0 = time.time(); od_ = C._doing; C._doing = lambda E_: dict(od_(E_), ai_brain=(True, 10, '')); K.set_boost(W, {'app': 'SortCut', 'action': 'ai_brain', 'machine': '3060', 'minutes': 30}); h.wait(lambda: C.gate('ai_brain') == '', 40, .3, what='先做 AI 大腦'); th.join(10); assert R.get('give'); C.gate('ai_brain'); C.S['D'].poke(); time.sleep(1.5); assert C.gate('ai_brain') == '' and C.gate('dance'), (C.gate('ai_brain'), C.gate('dance'), C.S['D'].acked, C.S['D'].r['actions']); print(f'✔ 先做 AI 大腦：{time.time() - t0:.0f} 秒內跳舞讓開、大腦真的開始')
K.set_boost(W, {'off': True}); th, R = dance(8); [(C.gate('ai_brain'), time.sleep(.5)) for _ in range(6)]; th.join(40); assert R.get('r'), R; print('✔ 取消先做：跳舞自己接著做'); C._doing = od_
D.S['job']['run'] = False; C.S['go'].clear(); C.S['hold'].clear()
put(holds={'SortCut/dance_b@3060': True, 'SortCut/conv@3060': True, 'SortCut/to480@3060': True}); Q_ = [True]; E.db = types.SimpleNamespace(one=lambda q, *a: (3 if Q_[0] and 'cv_state' in q else 0,), q=lambda s, *a: [] if 'ORDER BY' in s or 'GROUP BY' in s else [(0, 0, 0)])
C.S['qc'].clear(); C.bgw('to480', True); C.S['D'].poke(); time.sleep(1.5); assert C.kind('conv') and not C.kind('thumb') and C.bgw('to480', True) and C.gate('dance') is not None and ST('conv') == 'wait' and ST('to480') == 'wait' and ST('thumb') == 'idle'; Q_[0] = False; C.S['qc'].clear(); C.S['D'].poke(); time.sleep(1.5); assert ST('conv') == 'idle'; print('✔ 轉檔、轉 480p 也能單獨先停；有東西在排才報「在等」')
# --- V0.9.17 🚛 搬檔也是一格：先停、放行、中央給速度上限
import vs_xfer as XF, collections
XL = {'run': True, 'pause': False, 'stop': False, 'hist': collections.deque(maxlen=80), 'done_n': 30, 'skip': 20, 'total_n': 200, 'total_b': 10, 'done_b': 1, 'cap_live': 100}; E.__dict__['_xferG'] = {'live': {1: XL}, 'E': E}
C.S['D'].poke(); time.sleep(1.5); a_ = next(x for x in C.S['D'].report()['actions'] if x['id'] == 'xfer'); assert ST('xfer') == 'run' and a_['note'] == '50/200 個' and a_['limit']['cap'] == 100 and a_['prog'] == 25, a_
put(holds={'SortCut/xfer@3060': True}); R_ = []; th = threading.Thread(target=lambda: R_.append(XF._wait(XL)), daemon=True); th.start(); time.sleep(2); assert not R_ and '先停' in XL['note']; C.S['D'].poke(); time.sleep(1); assert ST('xfer') == 'wait'
put(holds={'SortCut/xfer@3060': False}); th.join(8); assert R_ == [True] and not XL['note']; time.sleep(1.2)
C.S['D'].r['actions']['xfer']['limit'] = 30; XF._DP[0] = 0; assert XF._cap(XL) == 30; C.S['D'].r['actions']['xfer']['limit'] = 0; XF._DP[0] = 0; assert XF._cap(XL) == 100; XL['run'] = False; print('✔ 搬檔：回報、先停、放行、中央給的速度上限都對')
import importlib as il; sys.modules.pop('vs_yield'); import vs_yield as VY; y = VY.Yield(E, 'x') if hasattr(VY, 'Yield') else next(v for k, v in vars(VY).items() if isinstance(v, type) and hasattr(v, 'write_sc'))(E, 'x')
y.sample = {'cpu_vs': 41.0, 'gpu_vs': 7.0}; y.t = time.time(); g0_ = VY.get; VY.get = lambda: y; assert C.S['D'].report()['use'] == {'cpu': 41.0, 'gpu': 7.0}; C.S['D'].poke(); time.sleep(1.2); VY.get = g0_; print('✔ 回報整套用了多少 CPU'); y.sample = {}
y.on = True; y.gov.level = 1; y.gov.max_level = 1; y.hs_d = {'cpu_cap': 5, 'no_new_heavy': True, 'why': 'x'}; y.tk_pids = {1}; y.read_alert = lambda: None
assert y.level == 10 and '先停' in y.hold('conv') and y.hold('thumb') == '' and y.hs_cpu_cap() in (None, C.cpu()); put(holds={'SortCut/conv@3060': False, 'SortCut/to480@3060': False, 'SortCut/dance_b@3060': False}); assert y.hold('conv') == '' and y.hs_cpu_cap() in (None, C.cpu()), y.hold('conv')
VY.LINK_DIR = __import__('pathlib').Path('/tmp/b2t/rl'); y.write_sc(); j_ = json.load(open('/tmp/b2t/rl/sortcut.json')); assert 'level' not in j_ and 'why' in j_, j_; print('✔ 中央在管：舊的握手不插手；sortcut.json 沒有 level')
K.set_cfg(W, {'enabled': False}); C.S['D'].poke(); h.wait(lambda: C.resp() is None, 10, what='關掉'); assert C.free_any() and y.level == 10 and not y.hold('conv') and y.hs_cpu_cap() is None; K.cfg(W)['forces'] = {}; C.S['D'].poke(); h.wait(lambda: not C.free_any(), 10, what='沒按過繼續'); assert y.level == 1 and y.hold('conv') and y.hs_cpu_cap() == 5.0; print('✔ 總開關關著：按過「繼續」＝不聽別人叫停；沒按過＝保底照舊'); K.set_cfg(W, {'enabled': True}); C.S['D'].poke(); h.wait(lambda: C.resp(), 10, what='打開')
assert C.S['D'].report()['ui'] == 3
sys.modules['vs_yield'] = _Y
# --- 演練：中央壞掉
MODE['m'] = 'odd'; C.S['D'].poke(); time.sleep(1); assert C.gate('ai_brain') != None and C.share('dance') in (None, 100) and C.cpu() is None and D.ai_cap(E) >= 10; C.view(E); print('✔ 回奇怪的東西：不出錯')
for m in ('slow', 'bad', '500', 'dead'):
    MODE['m'] = 'ok'; C.S['D'].fails = 0; C.S['D'].poke(); h.wait(lambda: C.resp(), 15, what='恢復')
    if m == 'dead': srv.shutdown(); srv.server_close()
    MODE['m'] = m; t0 = time.time(); mx = 0
    while C.resp() is not None:
        t = time.time(); C.gate('dance'); C.view(E); D.ai_cap(E); mx = max(mx, time.time() - t); time.sleep(.2); assert time.time() - t0 < 30
    t = time.time(); assert C.gate('ai_brain') == '' and time.time() - t < .05; assert C.btn()['mode'] == 'fallback'; print(f'✔ {m}：{time.time() - t0:.0f} 秒回到原本的做法，問一次最久 {mx * 1000:.1f} 毫秒', C.btn()['tip'])
import importlib; old = C.S['D']; [sys.modules.pop(m) for m in ('vs_sched', 'sched_client')]; import vs_sched as C2; C2.start(E, '0.9.99'); assert C2.S['D'] is not old and old._stop and C2.S['D'].ver == 'V0.9.99'; C2.setup(E, {'on': False}); assert C2.S['D'] is None and C2.gate('dance') == '' and C2.btn()['mode'] == 'off'; print('✔ 熱更新換手、先不要連')
B.shutdown(); print('全部通過'); os._exit(0)
