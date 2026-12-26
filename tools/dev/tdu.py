"""🎮 兩張卡：假的驅動＋假的用量＋假的跳舞 AI，跳舞整套真的跑（claim、_scan、finish）；0／1／2 張、關著、借還、太熱、出錯、比對、200 支壓力."""
import os, sys, time, types, subprocess, json, shutil, threading, random
D0 = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(os.path.dirname(os.path.dirname(D0)), 'app'); sys.path.insert(0, APP)
SO, CF = '/tmp/b2t/libfnv.so', '/tmp/b2t/cards.txt'; subprocess.run(['gcc', '-shared', '-fPIC', '-w', '-o', SO, D0 + '/fake_nvml.c'], check=True); os.environ.update(VS_NVML=SO, VS_NVML_CARDS=CF)
A, B = 'GPU-aaaa', 'GPU-bbbb'; ST = {'ta': 60, 'tb': 60, 'oa': 0, 'ob': 0}
def put(two=True): open(CF, 'w').write(f"NVIDIA GeForce RTX 3060|{A}|1|7|1|12288|10|{ST['ta']}|0|0\n" + (f"NVIDIA GeForce GTX 1080 Ti|{B}|5|4|0|11264|10|{ST['tb']}|0|0\n" if two else ''))
put()
import vs_nvml as N, vs_gpus as G, vs_dual as U, vs_yield as Y
G.S['fake_dx'] = [{'i': 0, 'name': 'NVIDIA GeForce RTX 3060', 'ven': 0x10DE, 'soft': False, 'luid': 'L0', 'bus': 1, 'out': True}, {'i': 1, 'name': 'NVIDIA GeForce GTX 1080 Ti', 'ven': 0x10DE, 'soft': False, 'luid': 'L1', 'bus': 5, 'out': False}]
fy = types.SimpleNamespace(E=None, tk=None, sample={}, gov=None, th={}); Y.get = lambda: fy
def oth(a=0, b=0): fy.sample['by'] = {A: {'gpu': a, 'gpu_vs': 0}, B: {'gpu': b, 'gpu_vs': 0}}; put(); N.N['all_t'] = 0; U.S['smp'] = 0
import vs_dance as D, core
D.TK = False                                                                     # 這份測的是交給 TikLive 以前的流程（程式還留著）
class C(dict):
    def set(s, k, v): s[k] = v
T = '/tmp/b2t/tdu'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/src'); os.makedirs(T + '/out'); LG = []
E = types.SimpleNamespace(data=T, ff='ffmpeg', ffprobe='ffprobe', cfg=C(dance={'src': T + '/src', 'out': T + '/out', 'lpar': 2, 'auto': False}, dance_fast_cmp={'ok': True}), log=types.SimpleNamespace(w=lambda m, *a: LG.append(m), err=lambda *a: LG.append('ERR ' + str(a) + __import__('traceback').format_exc())), perf=types.SimpleNamespace(cpu=30, ram=40, gpu={}, gpus=[]))
SC = '''#!/usr/bin/env python3
import os, sys, json, time, random
a = json.loads(os.environ['TLM_AI_ARGS']) if os.environ.get('TLM_AI_ARGS') else sys.argv[1:]; g = lambda k: a[a.index(k) + 1]; dv = os.environ.get('VS_GPU_DML', '-'); cu = os.environ.get('CUDA_VISIBLE_DEVICES', '-'); M = json.load(open('/tmp/b2t/tdu/mode.json'))
open('/tmp/b2t/tdu/run.txt', 'a').write(f"{os.path.basename(g('--src'))} {dv} {cu} {time.time():.2f}\\n")
if M.get('crash') == dv: sys.stderr.write('device removed'); sys.exit(3)
if M.get('mem') == dv: sys.stderr.write('not enough memory 8007000e'); sys.exit(3)
p = 0; n = M['sec']
while p < 100:
    time.sleep(.05)
    try:
        c = json.load(open(g('--ctl')))
        if c.get('cancel'): sys.exit(1)
        if c.get('pause'): continue
    except Exception: pass
    p += 5 / n; json.dump({'pct': min(100, p), 'stage': 't'}, open(g('--prog') + '.t', 'w')); os.replace(g('--prog') + '.t', g('--prog'))
json.dump({'v': 1, 'dur': 600, 'kf': {'np': [1, 1, 2 if M.get('diff') == dv else 1] * 30, 'st': [.5] * 90}, 'dn': []}, open(g('--out'), 'w'))
'''
for n in ('tlm_ai/tlm_ai', 'tlm_sing/tlm_sing'): p = str(D.adir(E)) + '/' + n; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(SC); os.chmod(p, 0o755)
def mode(**k): json.dump(dict({'sec': 1}, **k), open(T + '/mode.json', 'w'))
def files(n, k='a'):
    for i in range(n): open(f'{T}/src/{k}{i % 7}-20260101-{i}.mp4', 'wb').write(os.urandom(200) + b'x' * i)
def runs(): return [l.split() for l in open(T + '/run.txt')] if os.path.exists(T + '/run.txt') else []
def clear(): open(T + '/run.txt', 'w').close(); D._LC['t'] = 0; D._ORD['k'] = None
def go(sec=60):
    D.S['job'].update(run=False, stop=False, stop_t=0); r = D.start(E); assert r['ok'], r; t = time.time()
    while D.S['job']['run'] and time.time() - t < sec: time.sleep(.1)
    if D.S['job']['run']: D.stop(E); time.sleep(5)
    return time.time() - t
D.move_bad = lambda *a: None; D.ensure_ff = lambda E_: True; D._salvage = lambda E_, p, J, R: R; mode()
# ---- 一張卡／開關沒開：環境、指令完全一樣
U.start(E); cap = []; o_ = subprocess.Popen
class P2(o_):
    def __init__(s, *a, **k): cap.append((list(a[0]), k.get('env'), sorted(k))); super().__init__(*a, **k)
def one(): cap.clear(); subprocess.Popen = P2; core.subprocess.Popen = P2; P = core.Proc(['true', 'cuda', '-c:v', 'hevc_nvenc', '-bf', '3'], 'below', 'conv').start(); P.p.wait(); subprocess.Popen = o_; return cap[0]
put(False); N.N.update(cards=None, all_t=0); G.S['sig'] = None; E.cfg['gpu2'] = {'on': True}; a1 = one(); assert not U.active(E) and U.pick(E, 'dance') == '' and D._ffenv('px') == ({}, '')
put(); N.N.update(cards=None, all_t=0); G.S['sig'] = None; E.cfg['gpu2'] = {'on': False}; assert not U.active(E) and one() == a1 and a1[1] is None and '-bf' in a1[0]; print('✔ 一張卡、或開關沒開：指令和環境跟以前一樣')
files(6); clear(); go(); R = runs(); assert len(R) == 6 and all(r[1] == '-' for r in R), R; print('✔ 沒開：6 支都看完、沒指定卡')
# ---- 打開：第二張卡、比對、借 3060
assert U.setup(E, {'on': True})['ok']; assert U.pick(E, 'dance') == B and U.pick(E, 'conv') == A; x = one(); assert x[1]['CUDA_VISIBLE_DEVICES'] == A; U.setup(E, {'k': 'conv', 'v': B}); x = one(); assert x[1]['CUDA_VISIBLE_DEVICES'] == B and '-bf' not in x[0]; U.setup(E, {'k': 'conv', 'v': 'auto'}); print('✔ 轉檔：預設 3060；選 1080 Ti 會拿掉它不會的設定')
oth(80); files(12, 'b'); clear(); go(); R = runs(); g = [r[1] for r in R]; assert g.count('0') == 0 and g.count('1') == 12 and all(r[2] == B for r in R if r[1] == '1'), g; print('✔ 3060 有人在用：都在 1080 Ti')
oth(0); U.S['idle'][A] = time.time() - 200; files(16, 'c'); clear(); t = go(); R = runs(); g = [r[1] for r in R]; assert g.count('0') >= 4 and g.count('1') >= 4 and len({r[0] for r in R}) == 16 and len(R) == 17, g; assert E.cfg['gpu2']['cmp']['ok']; print(f'✔ 3060 閒著：兩張一起，{g.count("1")}＋{g.count("0")} 支（第一支兩張各看一次比對）、沒有重複，{t:.1f} 秒')
# ---- 還人：停在原地、不重做
mode(sec=4); files(4, 'd'); clear(); U.S['idle'][A] = time.time() - 200; oth(0); U.S['idle'][A] = time.time() - 200
def later(): time.sleep(3); oth(90); time.sleep(6); oth(0); U._tick(E); U.S['idle'][A] = time.time() - 900
threading.Thread(target=later).start(); t = go(); R = runs(); assert len(R) == 4 and any(r[1] == '0' for r in R), R; assert 9 < t < 22 and len(U.S['bh']) >= 1, (t, U.S['bh']); print(f'✔ 別人要用 3060：停在原地、之後接著看（沒重做），{t:.1f} 秒')
# ---- 太熱
mode(sec=2); files(3, 'e'); clear(); ST['tb'] = 85; oth(80); w = []
def cool(): time.sleep(2); w.append(U.hold(E, B, 'dance')); ST['tb'] = 76; oth(80)
threading.Thread(target=cool).start(); go(); assert '太熱' in w[0] and len(runs()) == 3, w; ST['tb'] = 60; print('✔ 太熱停、涼了繼續：', w[0])
# ---- 一張一直出錯 → 換另一張；一天三次 → 自動關掉
mode(crash='1'); files(5, 'f'); clear(); oth(0); U.S['idle'][A] = time.time() - 200; go(90); R = runs(); L = [f for f in os.listdir(T + '/src') if f.startswith('f')]; rs = D.results(E); assert all(r['st'] != 'todo' for r in rs if r['n'].startswith('f')); bad = [r for r in rs if r['n'].startswith('f') and r['st'] == 'err']; assert U._resting(B), LG[-6:]; print(f'✔ 1080 Ti 壞掉：休息、另一張接手（{len(bad)} 支記成出錯）', [m for m in LG if '休息' in m][-1]); assert not bad
for _ in range(6): U.fail(E, B, 'x')
assert not U.active(E) and '自動關掉' in E.cfg['gpu2']['off_why']; print('✔ 一天三次：', E.cfg['gpu2']['off_why']); mode(); files(3, 'g'); clear(); go(); assert all(r[1] == '-' for r in runs()) and len(runs()) == 3
# ---- 記憶體不夠：只減那張
U.S['rest'].clear(); U.setup(E, {'on': True}); D.S['cardx'] = {}; U.fail(E, B, 'not enough memory 8007000e', 'dance'); assert U.S['hp'][B] == 2 and U.slots(E, 2, 3).count(B) == 2 and not U.S['err'].get(B); print('✔ 記憶體不夠：1080 Ti 少一支、3060 不變'); U.S['hp'].clear()
# ---- 結果不一樣 → 不用第二張
E.cfg['gpu2'].pop('cmp', None); mode(diff='1'); files(2, 'h'); clear(); oth(0); U.S['idle'][A] = time.time() - 900; go(); assert U.pick(E, 'dance') == A and '不一樣' in E.cfg['gpu2']['off_why']; print('✔ 結果不一樣：', E.cfg['gpu2']['off_why']); E.cfg['gpu2']['k'] = {}; E.cfg['gpu2']['cmp'] = {'id': B, 'ok': True}
# ---- 兩張卡時跳舞和 AI 大腦
oth(80); D.S['job']['run'] = True; D.S['jw'] = {0: D._JW(cur='x', _gid=B)}; sys._vs_b2G = {'gid': B, 'ev': {}}; assert D.brain_should_pause(); sys._vs_b2G = {'gid': A, 'ev': {}}; assert D.brain_should_pause() == ''; D.S['job']['run'] = False; print('✔ 同一張才輪流')
v = U.view(E); json.dump(v, open('/tmp/b2t/gpu2.json', 'w'), ensure_ascii=False); print('  ', [(c['short'], c['why']) for c in v['cards']])
# ---- 壓力：200 支
mode(sec=.15); files(200, 'z'); clear(); D.AT2['n'] = 4; E.cfg['dance']['lpar'] = 3; oth(0); U.S['idle'][A] = time.time() - 900; m0 = len(threading.enumerate()); stop = []
def shake():
    while not stop: oth(random.choice((0, 0, 0, 60))); U._tick(E); U.S['idle'][A] = U.S['idle'].get(A) and time.time() - 900; time.sleep(1.2)
threading.Thread(target=shake, daemon=True).start(); t = go(150); stop.append(1); time.sleep(1.5); R = runs(); left = [r for r in D.results(E) if r['st'] == 'todo']; assert not left, len(left); g = [r[1] for r in R]; print(f'✔ 200 支：{t:.0f} 秒、1080 Ti {g.count("1")}、3060 {g.count("0")}、重複 {len(R) - len({r[0] for r in R})}、登記剩 {len(G.ON)}、執行緒 {m0}→{len(threading.enumerate())}'); assert not G.ON and len(R) - len({r[0] for r in R}) == 0
# ---- 熱更新：兩張卡都在忙時換新的一份程式
mode(sec=1.5); files(14, 'y'); clear(); D.S['job'].update(run=False, stop=False, stop_t=0); oth(0); U.S['idle'][A] = time.time() - 900; D.start(E); time.sleep(4); assert len(G.ON) >= 2, G.ON; old = D
for m in ('vs_dance', 'vs_dual', 'vs_gpus'): sys.modules.pop(m)
import vs_dance as D, vs_dual as U, vs_gpus as G; D.TK = False; D.move_bad = lambda *a: None; D.ensure_ff = lambda E_: True; U.start(E); t = time.time()
while time.time() - t < 60 and any(r['st'] == 'todo' for r in D.results(E)):
    if not D.S['job']['run']: D.S['job']['stop_t'] = 0; D.start(E)
    D._LC['t'] = 0; time.sleep(.5)
while D.S['job']['run'] and time.time() - t < 80: time.sleep(.2)
R = runs(); assert len(R) == 14 == len({r[0] for r in R}), (len(R), len({r[0] for r in R})); print(f'✔ 兩張都在忙時熱更新：14 支都做完、沒有重做，{time.time() - t:.0f} 秒')
print([x for x in LG if 'ERR' in x][:3]); print('全部通過'); os._exit(0)
