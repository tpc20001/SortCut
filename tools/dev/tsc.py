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
sys.modules.pop('vs_dance'); import vs_dance as D; D.S['job']['run'] = True; D.S['job']['cur'] = 'x.mp4'; T = '/tmp/b2t/tsc'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/tlm_ai')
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
D.S['job']['run'] = True; C.S['go']['dance'] = time.time() + 30; tl('run'); C.S['D'].poke(); time.sleep(1); tl('run'); C.S['D'].poke(); time.sleep(1.5); print('  份量', D.ai_cap(E), 'cpu', C.cpu(), C.S['D'].r['peers']); assert 25 <= D.ai_cap(E) <= 40 and C.peer('TikLive') and D.sb_share(E) == 90
D.S['job']['run'] = False; C.S['go'].clear()
v = C.view(E); json.dump(v, open('/tmp/b2t/sched_view.json', 'w'), ensure_ascii=False)
import urllib.request as ur; hd = {'X-Sched-View': v['open'].split('#v=')[1]}; st = json.loads(ur.urlopen(ur.Request(U + '/api/sched/state', headers=hd)).read()); assert '3060' in st['machines']; print('✔ 只能看的金鑰打得開公版畫面的資料')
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
