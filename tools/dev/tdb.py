"""🎮 AI 大腦用兩張卡：假的驅動＋假模型；指定卡、請另一張幫忙、還回去、壞掉補算、換卡重開、資料庫沒少."""
import os, sys, time, types, subprocess, json, shutil, signal
D0 = os.path.dirname(os.path.abspath(__file__)); SO, CF = '/tmp/b2t/libfnv.so', '/tmp/b2t/cards.txt'; subprocess.run(['gcc', '-shared', '-fPIC', '-w', '-o', SO, D0 + '/fake_nvml.c'], check=True); os.environ.update(VS_NVML=SO, VS_NVML_CARDS=CF)
A, B_ = 'GPU-aaaa', 'GPU-bbbb'; open(CF, 'w').write(f"NVIDIA GeForce RTX 3060|{A}|1|7|1|12288|10|60|0|0\nNVIDIA GeForce GTX 1080 Ti|{B_}|5|4|0|11264|10|60|0|0\n")
import h; B, E, D, Y = h.setup()
import vs_gpus as G, vs_dual as U
G.S['fake_dx'] = [{'i': 0, 'name': 'NVIDIA GeForce RTX 3060', 'ven': 0x10DE, 'soft': False, 'luid': 'L0', 'bus': 1, 'out': True}, {'i': 1, 'name': 'NVIDIA GeForce GTX 1080 Ti', 'ven': 0x10DE, 'soft': False, 'luid': 'L1', 'bus': 5, 'out': False}]
def oth(a): Y.obj.sample = {'by': {A: {'gpu': a, 'gpu_vs': 0}, B_: {'gpu': 0, 'gpu_vs': 0}}}; U.S['smp'] = 0; U._tick(E); U.S['idle'][A] = 0 if a >= 20 else time.time() - 900
U.start(E); assert U.setup(E, {'on': True})['ok']; oth(0)
SL = [1]; ot_ = B._tell; B._tell = lambda op, k, v: ot_(op, k, 6.0 if op == 'duty' and SL[0] else v)      # 假模型太快：放慢（第二張卡沒有中央給的份量）
M = '/tmp/b2t/media3'; shutil.rmtree(M, ignore_errors=True); os.makedirs(M)
subprocess.run(['/usr/local/bin/python3', '-c', f"from PIL import Image; import random\nfor i in range(9000): Image.new('RGB', (64, 48), (random.randrange(256), random.randrange(256), i % 256)).save('{M}/p%05d.jpg' % i)"], check=True)
kids = lambda: [l for l in subprocess.run(['ps', '-eo', 'pid,args'], capture_output=True, text=True).stdout.splitlines() if '--embed' in l and 'ps -eo' not in l]
B.root_add(E, M); ev = B.G['ev']; B.job_start(E); w = h.wait(lambda: B.G.get('w'), 20); h.wait(lambda: (ev.get('photos') or {}).get('done', 0) > 0, 60, what='開始做'); assert w.gid == B_; e = open(f'/proc/{w.p.pid}/environ').read(); assert 'VS_GPU_DML=1' in e and f'CUDA_VISIBLE_DEVICES={B_}' in e; print('✔ 工人指定在 1080 Ti（DirectML 第 1 張）')
h.wait(lambda: 'ef' in (ev.get('photos') or {}), 40, .05); C0 = B._cards; ev_ = lambda: ev.get('card2') or {}
def force(v):
    def f(E_): (ev.get('photos') or {}).update(ef=v); return C0(E_)
    B._cards = f
force(0.2); time.sleep(2.5); assert not kids(); print('✔ 顯示卡不是瓶頸：不開第二張')
force(0.9); h.wait(lambda: ev_().get('run'), 40, .1, what='另一張開起來'); assert len(kids()) == 1 and G.where('b2') == ['1080 Ti', '3060'], (kids(), G.where('b2')); print('✔ 瓶頸是顯示卡、3060 閒著 → 一起算：', ev_()['msg'])
n = ev['photos']['done']; time.sleep(1.5); assert ev['photos']['done'] > n; os.kill(int(kids()[0].split()[0]), signal.SIGKILL); h.wait(lambda: not ev_().get('run'), 30, .1, what='發現壞了'); assert ev['photos']['run']; print('✔ 另一張壞掉：自己補算，不中斷')
oth(80); time.sleep(3); assert not kids() and not B.G.get('c2on') and G.where('b2') == ['1080 Ti']; print('✔ 3060 有人用：還回去')
p0 = w.p.pid; U.setup(E, {'k': 'b2', 'v': A}); h.wait(lambda: B.G.get('w') and B.G['w'].p and B.G['w'].p.pid != p0 and B.G['w'].gid == A, 60, what='換卡'); print('✔ 設定改成 3060：做完手上這批就換過去')
SL[0] = 0; h.wait(lambda: not B.job_get(E).get('on'), 100, what='做完'); assert h.cnt() == {'p1': 9000}, h.cnt(); time.sleep(1); assert not G.ON; print('✔ 全部做完', h.cnt()); B.shutdown(); time.sleep(1); assert not kids(); os._exit(0)
