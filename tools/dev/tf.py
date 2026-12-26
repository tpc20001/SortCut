"""跳舞 AI 加速版：第一支比一次、結果不一樣就不用、跑不起來 3 次就停用（假的 tlm_ai）."""
import os, sys, stat, time, types, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import vs_dance as D
D.TK = False
T = '/tmp/b2t/tf'; shutil.rmtree(T, ignore_errors=True)
SC = '''#!/usr/bin/env python3
import os, sys, json, time
a = json.loads(os.environ['TLM_AI_ARGS']) if os.environ.get('TLM_AI_ARGS') else sys.argv[1:]; fast = 'TLM_AI_ARGS' in os.environ; M = open('/tmp/b2t/tf/mode').read()
if fast: assert sys.argv[1] == 'test' and sys.argv[2].endswith('vs_aicore.py') and os.environ['TLM_AI_HOME'].endswith('tlm_ai')
if fast and M == 'crash': sys.stderr.write('打不開'); sys.exit(3)
time.sleep(0.2 if fast else 2.5); json.dump({'v': 1, 'dur': 600, 'fast': fast, 'kf': {'np': [1, 1, 2 if fast and M == 'diff' else 1] * 30, 'st': [.5] * 90}, 'dn': []}, open(a[a.index('--out') + 1], 'w'))
'''
for n in ('tlm_ai/tlm_ai', 'tlm_sing/tlm_sing'): p = f'{T}/tlm_ai/{n}'; os.makedirs(os.path.dirname(p)); open(p, 'w').write(SC); os.chmod(p, 0o755)
class C(dict):
    def set(s, k, v): s[k] = v
E = types.SimpleNamespace(data=T, ff='ffmpeg', cfg=C(), log=types.SimpleNamespace(w=lambda *a: print('  ', *a), err=print)); J = lambda: {'stop': False}
def go(m): open(T + '/mode', 'w').write(m); t = time.time(); R = D._scan(E, '/x.mp4', J()); print(m, 'fast' if R['fast'] else '原本', round(time.time() - t, 1)); return R['fast']
assert D.fast_state(E)['have']; assert not go('ok') and E.cfg['dance_fast_cmp']['ok']; assert go('ok')                 # 第一支比過、之後用加速版
D.fast_set(E, 'on'); assert not go('diff') and E.cfg['dance_fast_cmp'] and not E.cfg['dance_fast_cmp']['ok'] and not go('diff')
D.fast_set(E, 'on'); [go('crash') for _ in range(3)]; assert D.fast_state(E)['bad'] and D.fast_exe(E) is None; D.fast_set(E, 'off'); D.FAST['bad'] = 0; assert D.fast_exe(E) is None; print('✔ 加速版')
import vs_daily as Y; E.perf = types.SimpleNamespace(cpu=20.0); Y.tick(E); import json; x = json.load(open(T + '/daily.json')); d = max(x); x['20261222'] = {'n': 5, 'mem': 9000, 'memx': 9900, 'cpu': 30}; x['20261223'] = {'n': 5, 'mem': 8000, 'memx': 9000, 'cpu': 25}; json.dump(x, open(T + '/daily.json', 'w')); Y.S['d'] = '20261223'; Y.tick(E); Y.tick(E); assert json.load(open(T + '/daily.json'))['20261223']['said']; print('✔ 每天')
