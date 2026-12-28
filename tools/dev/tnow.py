"""🚦 中央說「馬上停」（now＝1）和「這張卡 0%」（cards）：真的 FFmpeg 停在原地、從同一格接著轉；兩張卡換另一張."""
import os, sys, time, types, subprocess, tempfile, threading
D0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(D0)), 'app')); os.environ['VIDEOSIFT_SELFTEST'] = '1'
SO, CF = '/tmp/b2t/libfnv.so', '/tmp/b2t/cards.txt'; os.makedirs('/tmp/b2t', exist_ok=True); subprocess.run(['gcc', '-shared', '-fPIC', '-w', '-o', SO, D0 + '/fake_nvml.c'], check=True); os.environ.update(VS_NVML=SO, VS_NVML_CARDS=CF)
A, B = 'GPU-aaaa', 'GPU-bbbb'; open(CF, 'w').write(f'NVIDIA GeForce RTX 3060|{A}|1|7|1|12288|10|60|0|0\nNVIDIA GeForce GTX 1080|{B}|5|4|0|8192|10|60|0|0\n')
import core, vs_gpus as G, vs_sched as C, vs_dual as U
from pathlib import Path
G.S['fake_dx'] = [{'i': 0, 'name': 'NVIDIA GeForce RTX 3060', 'ven': 0x10DE, 'soft': False, 'luid': 'L0', 'bus': 1, 'out': True}, {'i': 1, 'name': 'NVIDIA GeForce GTX 1080', 'ven': 0x10DE, 'soft': False, 'luid': 'L1', 'bus': 5, 'out': False}]
class Cf(dict):
    def set(s, k, v): s[k] = v
LG = []; E = types.SimpleNamespace(cfg=Cf(gpu2={'on': False}), procs=set(), cv_active={}, prev=None, log=types.SimpleNamespace(w=lambda m, *a: LG.append(m), err=lambda *a: LG.append('ERR ' + str(a))))
R = {'enabled': True, 'actions': {'conv': {'go': True}}}; DD = types.SimpleNamespace(r=R, mode=lambda: 'central', held=lambda a: False, reason=lambda a: R['actions'].get(a, {}).get('why', ''), forced=lambda a: 0, ready=lambda: True, fails=0, acked={})
C.S.update(D=DD, E=E, me='3060'); U.S['E'] = E
import shutil
if shutil.which('ffmpeg'): FF = lambda d: ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-re', '-f', 'lavfi', '-i', f'testsrc=d={d}:r=10', '-progress', 'pipe:1', '-f', 'null', '-']
else: FF = lambda d: [sys.executable, '-u', '-c', f"import time\nfor i in range({d * 5}): print('out_time_us=%d' % (i * 200000)); time.sleep(.2)"]      # 發版那台沒有 FFmpeg：假的
# --- 真的 FFmpeg：停在原地、超過「卡住」的時間也不會被砍、接著轉到完
P = core.Proc(FF(6), 'normal', 'conv').start(); J = {'proc': P, 'enc': 'x'}; E.procs.add(P); E.cv_active[1] = J
rc = []; T = threading.Thread(target=lambda: rc.append(P.wait(stop=lambda: False, stall=3))); T.start(); time.sleep(2); C._freeze(E); assert not P.frozen
R['actions']['conv'] = {'go': False, 'why': '先讓別人'}; C._freeze(E); assert not P.frozen                                      # 沒有 now：手上這支照原本的做完
R['actions']['conv']['now'] = 1; t0 = time.time(); C._freeze(E); C._freeze(E); assert P.frozen and '先停在原地' in J['enc'] and C._state('conv', True, time.time()) == 'wait'; time.sleep(.6); a = P.out_us; time.sleep(5); assert P.out_us == a and not rc, (a, P.out_us, rc)
R['actions']['conv'] = {'go': True}; C._freeze(E); assert not P.frozen and J['enc'] == 'x' and P.fz_s > 5; T.join(12); assert rc == [0], rc; print('✔ 馬上停：停在原地 5 秒，再從同一格轉完；沒有被當成卡住'); assert not any('ERR' in x for x in LG), LG
# 連不到中央、不接了 → 放開
P = core.Proc(FF(30), 'normal', 'conv').start(); E.procs.add(P); R['actions']['conv'] = {'go': False, 'now': 1}; C._freeze(E); assert P.frozen
DD.mode = lambda: 'fallback'; C._freeze(E); assert not P.frozen; DD.mode = lambda: 'central'; C._freeze(E); assert P.frozen; C._freeze(E, True); assert not P.frozen; C._freeze(E); P.kill(); time.sleep(.5); C._freeze(E); assert not C.S['fz']; print('✔ 連不到中央就放開；停著的也取消得掉')
# --- 兩張卡
R['actions']['conv'] = {'go': True}; assert C.cards() == {} and C.card(A) == 100; R['cards'] = {'3060': 90, '1080': 20}; assert C.card(A) == 90 and C.card(B) == 20 and C.share2(B) == 20
assert U.pick(E, 'conv') == ''; C.S['two'] = 1; U._pin(E); assert os.environ.get('CUDA_VISIBLE_DEVICES') == A and os.environ.get('VS_GPU_DML') == '0'; print('✔ 兩張卡功能關著：固定用 3060，不會自己跑到 1080')
E.cfg['gpu2'] = {'on': True}; U._pin(E); assert 'VS_GPU_DML' not in os.environ and U.pick(E, 'b2') == B and U.pick(E, 'conv') == A
R['cards'] = {'3060': 0, '1080': 100}; assert U.pick(E, 'conv') == B; R['cards'] = {'3060': 90, '1080': 0}; assert U.pick(E, 'b2') == A and '0%' in U.hold(E, B, 'b2'); R['cards'] = {'3060': 90, '1080': 50}; R['lab'] = 1; assert U.pick(E, 'conv') == B and U.hold(E, A, 'conv') and not U.off(B); print('✔ 0% 的不用、實驗室要 3060 就換 1080')
R['cards']['1080'] = 0; assert U.pick(E, 'conv') == A and U.off(A); R['cpu_share'] = 2; assert C.cpu() == 2; print('✔ 全過'); sys.stdout.flush(); os._exit(0)
