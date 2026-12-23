import sys, os, time, subprocess, types, json, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import h
B, E, D, Y = h.setup()
E.perf = types.SimpleNamespace(cpu=0.0, ram=41.0, gpu=None); E.cv_active = {}; E.th_active = {}; E.bg_pause = {}; E.bg_auto = {}
D.S = {'job': {'run': False}}; D.HS = {}; D.HL = {}; D.PXJ = {}; D.PX = {}; D.SMQ = {}; D.SBS = {}; D._cfg = lambda E: {'local': False}; D.lab = lambda k: k
import vs_who as W
busy = "while :; do :; done"
a = subprocess.Popen(['sh', '-c', busy]); W.reg('dance', a.pid)
b = subprocess.Popen(['sh', '-c', f"sh -c '{busy}' & sleep 300"]); B.G['w'] = types.SimpleNamespace(p=b)          # 工人自己不忙，它底下開的那個很忙 → 也要算 b2
c = subprocess.Popen(['sh', '-c', busy])                                                                       # 沒登記 → 算主程式
class P_:                                                                                                       # 轉檔：core.Proc 包一層
    def __init__(s, p): s.p = p
d = subprocess.Popen(['sleep', '300']); E.cv_active = {7: {'proc': P_(d), 'name': '測試.mp4'}}
shutil.copy('/bin/sleep', '/tmp/b2t/tlm_sing'); subprocess.run(['sh', '-c', '/tmp/b2t/tlm_sing 300 >/dev/null 2>&1 &'])   # 不在我們底下、名字 tlm_ → TikLive
try:
    for i in range(4):
        r = W.view(E); time.sleep(2.2)
    r = W.view(E)
    print('ready', r['ready'], 'err', r['err'], 'tot', r['tot'])
    for c_ in r['cards']: print(f"  {c_['k']:6} cpu {c_['cpu']:5} gpu {c_['gpu']} n {c_['n']} {c_['state']:5} | {c_['text']} | {c_['sub']} | hist {c_['hist']['cpu'][-3:]}")
    K = {c_['k']: c_ for c_ in r['cards']}
    assert K['dance']['cpu'] > 20 and K['b2']['cpu'] > 20 and K['main']['cpu'] > 20, '分組不對'
    assert K['conv']['n'] == 1 and K['conv']['state'] == 'wait' and K['tk']['n'] >= 1
    assert K['px']['cpu'] == 0 and K['px']['state'] == 'idle'
    print('✔ 分組、CPU、狀態都對')
finally:
    for p in (a, b, c, d): p.kill()
    subprocess.run(['pkill', '-f', 'sleep 300']); subprocess.run(['pkill', '-f', 'tlm_sing']); subprocess.run(['pkill', '-f', 'while :; do :; done'])
