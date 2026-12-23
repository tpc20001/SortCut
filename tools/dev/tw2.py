import sys, os, time, types, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import h
B, E, D, Y = h.setup()
E.perf = types.SimpleNamespace(cpu=55.0, ram=41.0, gpu={'name': 'RTX 3060', 'util': 70.0, 'enc': 40.0, 'dec': 30.0, 'mem': 8000.0, 'mem_t': 12288.0, 'temp': 66.0}); E.cv_active = {}; E.th_active = {}
import vs_who as W
me = os.getpid()
class FakeW:
    """假的量測：照 vs_yield._Win.gpu 的規則回數字（每一組用 pid in S 判斷）."""
    def procs(s): return [(me, 1, 'videosift.exe'), (100, me, 'python.exe'), (101, 100, 'ffmpeg.exe'), (200, me, 'tlm_ai.exe'), (300, me, 'ffmpeg.exe'), (400, me, 'ffmpeg.exe'), (500, 1, 'tlm_aifast.exe'), (600, 1, 'chrome.exe')]
    def cpu_of(s, pids, now): return float(sum({me: 3, 100: 2, 101: 9, 200: 14, 300: 6, 400: 1, 500: 8}.get(p, 0) for p in pids))
    def prune(s, alive): s.alive = alive
    def gpu(s, groups):
        use = {100: ('gpu', 33.0), 200: ('gpu', 21.0), 300: ('enc', 40.0), 500: ('gpu', 12.0), 600: ('gpu', 4.0)}; out = {'gpu': 70.0, 'enc': 40.0, 'dec': 30.0}; mem = {}
        for g in groups:
            for k in ('gpu', 'enc', 'dec'): out[f'{k}_{g}'] = 0.0
        for pid, (k, v) in use.items():
            who = next((g for g, S in groups.items() if pid in S), 'x'); out[f'{k}_{who}'] = out.get(f'{k}_{who}', 0) + v; mem[who] = mem.get(who, 0) + 500 * 1048576
        out['vram_b'] = mem; return out
B.G['w'] = types.SimpleNamespace(p=types.SimpleNamespace(pid=100, poll=lambda: None))
W.reg('px', 300)
W._sample(E, FakeW()); C = W.ST['data']['cards']; T = W.ST['data']['tot']
for k, c in C.items(): print(f'  {k:6}', c)
print('  tot', T)
assert C['b2']['cpu'] == 11 and C['b2']['gpu'] == 33 and C['b2']['n'] == 2
assert C['dance']['cpu'] == 14 and C['dance']['gpu'] == 21
assert C['px']['enc'] == 40 and C['px']['cpu'] == 6
assert C['main']['cpu'] == 4 and C['main']['n'] == 2          # 主程式自己＋沒登記的 ffmpeg(400)
assert C['tk']['cpu'] == 8 and C['tk']['gpu'] == 12
assert C['other']['gpu'] == 4 and C['other']['cpu'] == 55 - (11 + 14 + 6 + 4 + 8)
print('✔ 顯示卡分組、其他程式的算法都對')
