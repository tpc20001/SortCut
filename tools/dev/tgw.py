"""📟 兩張卡時「誰在用」：假的 Windows 計數器（vs_yield._Win.gpu 真的跑）、每一格分卡、最近 1 小時分卡；一張卡時欄位跟以前一樣."""
import os, sys, types, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vs_yield as Y, vs_gpus as G, vs_who as W
A, B_, I = '0X00000000_0X0000A001', '0X00000000_0X0000A003', '0X00000000_0X0000A000'
def ctr(n, l, e): return f'pid_{n}_luid_{l.replace("X", "x")}_phys_0_eng_0_engtype_{e}'
UT = [(ctr(11, A, '3D'), 5), (ctr(11, B_, 'Compute_0'), 92), (ctr(22, B_, 'VideoDecode'), 40), (ctr(22, B_, 'VideoEncode'), 30), (ctr(33, A, 'Compute_0'), 55), (ctr(44, I, '3D'), 99)]; MM = [(ctr(11, B_, ''), 3 << 30), (ctr(33, A, ''), 5 << 30)]
w = Y._Win.__new__(Y._Win); w.pdh = types.SimpleNamespace(PdhCollectQueryData=lambda q: 0); w.q = 0; w.cg, w.cm = 'g', 'm'; w._arr = lambda c, large=False: UT if c == 'g' else MM
S = {'b2': {11}, 'px': {22}, 'tk': {33}}
G.multi = lambda: False; o = w.gpu(S); assert 'by' not in o and o['gpu'] == 92; print('✔ 一張卡：跟以前一樣（最忙的那張）')
C_ = [{'id': 'a', 'short': '3060', 'luid': A, 'disp': True}, {'id': 'b', 'short': '1080 Ti', 'luid': B_, 'disp': False}]; G.multi = lambda: True; G.cards = lambda fresh=False: C_
o = w.gpu(S); assert o['by']['b']['gpu_b2'] == 92 and o['by']['a']['gpu_tk'] == 55 and o['by']['b']['enc_px'] == 30 and o['by']['b']['vram_b2'] == 3 << 30 and o['gpu'] == 92, o; print('✔ 兩張卡各自算、內建顯示不算')
class M(W._Lin):
    def procs(s): return [(1, 0, 'x'), (os.getpid(), 1, 'sortcut'), (11, os.getpid(), 'py'), (22, os.getpid(), 'ffmpeg'), (33, 1, 'tlm_x')]
    def gpu(s, g): return w.gpu(g)
E = types.SimpleNamespace(perf=types.SimpleNamespace(cpu=50, ram=40, gpu={'name': 'RTX 3060', 'util': 55, 'enc': 0, 'dec': 0, 'mem': 6000, 'mem_t': 12288, 'temp': 60}, gpus=[dict(id='a', short='3060', util=55, enc=0, dec=0, mem=6000, mem_t=12288, temp=60, disp=True), dict(id='b', short='1080 Ti', util=92, enc=30, dec=40, mem=4000, mem_t=11264, temp=84, disp=False)]), cv_active={}, th_active={}, bg_pause={}, bg_auto={}, cfg={}, bg_progress=lambda: {})
W.reg('b2', 11); W.reg('px', 22); W._sample(E, M()); W.ST['qw'] = M(); W.ST['qg'] = W.GEN
for _ in range(4): W.quick(E)
W._meter = M; v = W.view(E); time.sleep(2.5); v = W.view(E); K = {c['k']: c for c in v['cards']}; assert K['b2']['by'][-1]['g'] == '1080 Ti' and K['b2']['gpu'] == 92 and [x[0] for x in v['hour']['per']] == ['1080 Ti', '3060']; print('✔ 九格分卡', K['b2']['by'], v['hour']['per'])
t = time.time(); [w.gpu(S) for _ in range(500)]; a = time.time() - t; G.multi = lambda: False; t = time.time(); [w.gpu(S) for _ in range(500)]; print(f'✔ 算一次：兩張 {a * 2:.3f} 毫秒、一張 {(time.time() - t) * 2:.3f} 毫秒')
json.dump({'/api/who': v, '/api/perf': {'ok': True, 'time': '10:50', 'cpu': 55, 'ram': 40, 'ram_total': 64e9, 'ram_used': 26e9, 'gpu': E.perf.gpu, 'gpus': E.perf.gpus, 'hist': {}, 'jobs': {'th': 1, 'cv': 0, 'cut': 0}, 'disks': []}}, open('/tmp/b2t/who2.json', 'w')); os._exit(0)
