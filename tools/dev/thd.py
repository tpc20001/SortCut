"""💃 跳舞分析交給 TikLive（V0.9.22）：手上的看完就停 → 出交接單 → 凍結；TikLive 真的程式讀得懂；幫手那台清暫存；調度不再報 dance."""
import os, sys, time, json, types, shutil, importlib.util, threading, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
from pathlib import Path
import vs_dance as D
assert D.TK is True; D.QUIET = 2; D.HD['load'] = 0
T = '/tmp/b2t/thd'; shutil.rmtree(T, ignore_errors=True); src, out = T + '/錄影', T + '/錄影/精華'
for d in (src + '/甲', src + '/_待查壞檔/甲', src + '/TikLive 舊帳號暫存', out + '/甲', out + '/_待刪除', T + '/dance/proxy'): os.makedirs(d)
class C(dict):
    def set(s, k, v): s[k] = v
LG = []
def eng(data=T, **cfg): return types.SimpleNamespace(data=data, ff='ffmpeg', ffprobe='ffprobe', cfg=C(cfg), boot_left=lambda: 0, log=types.SimpleNamespace(w=lambda m, *a: LG.append(m), err=lambda *a: LG.append('ERR ' + str(a) + __import__('traceback').format_exc())))
E = eng(dance={'src': src, 'out': out, 'smooth': False})
def mk(p, n): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(os.urandom(n)); return p
F = {k: mk(f'{src}/甲/{k}-20260101.mp4', 1000 + i * 7) for i, k in enumerate(('看完', '有跳舞', '出錯', '一半', '沒看', '幫手在看', '晚到'))}
mk(src + '/_待查壞檔/甲/壞1.mp4', 50); mk(src + '/_待查壞檔/甲/壞2.mp4', 50); open(src + '/_待查壞檔/_待查清單.txt', 'w').write('x'); mk(src + '/TikLive 舊帳號暫存/不算.mp4', 99); mk(src + '/甲/不是影片.txt', 5)
hl = mk(out + '/甲/有跳舞-20260101_跳舞精華.mp4', 3000); mk(out + '/甲/別的_跳舞精華.mp4', 2000); mk(out + '/_待刪除/丟掉的_跳舞精華.mp4', 10)
def res(k, **R): D._res_path(E, F[k]).write_text(json.dumps(dict({'dur': 120.5, 'kf': {'t': [1]}, '_t': 1}, **R), ensure_ascii=False), encoding='utf-8')
res('看完', _segs=[]); res('有跳舞', _segs=[[1, 9, .9]], _out=hl); res('出錯', _err='AI 卡住 2 分鐘沒動'); res('一半', _part=33, dur=33)
mk(T + '/dance/proxy/aa.mkv', 400); mk(T + '/dance/proxy/bb.mkv', 600)
# ---- 沒停好不出交接單；開始、接新的都不行
D.Q[F['幫手在看']] = {'who': 'H4080', 't': time.time()}; D.Q[F['晚到']] = {'who': 'H4080', 't': time.time()}
r = D.helper_api(E, {'p': F['幫手在看'], 'scan': True, 'pct': 50}, 'H4080', 'prog'); assert r['ok'], r
r = D.helper_api(E, {'p': F['晚到'], 'scan': False}, 'H4080', 'prog'); assert not r['ok'] and F['晚到'] not in D.Q, r                # 排著還沒算的：收回
assert D.helper_api(E, {}, 'H4080', 'take').get('none') and D.claim(E, '本機') is None and not D.start(E)['ok'] and not D.bad_back(E)['ok']
assert not D.setup(E, src=T)['ok'] and D._cfg(E)['src'] == src and D.setup(E, src=src, sens=1.2)['ok']
D.kick(E); time.sleep(4); v = D.state(E)['hand']; assert v['st'] == 'stop' and '幫手那台還有 1 支' in v['msg'], v; assert not (Path(T) / 'dance' / D.HAND).exists() and not D.S['job']['run'] and not D.HS['run']
print('✔ 不再開始、不再發新的；手上還有的時候不出交接單：', v['msg'])
# ---- 幫手交回來 → 收下 → 都停了 → 出交接單
r = D.helper_api(E, {'p': F['幫手在看'], 'r': {'dur': 88, 'kf': {'t': [1]}}}, 'H4080', 'done'); assert r['ok'], r
t0 = time.time()
while D.state(E)['hand']['st'] != 'done' and time.time() - t0 < 20: time.sleep(.3)
v = D.state(E)['hand']; assert v['st'] == 'done', (v, LG); J = Path(T) / 'dance'; d = json.loads((J / D.HAND).read_text(encoding='utf-8')); print('  ', v['txt'])
assert d['v'] == 1 and d['frozen'] is True and abs(d['t'] - time.time()) < 30 and not (J / (D.HAND + '.tmp')).exists(), d
I = {x['n']: x for x in d['items']}; assert set(I) == {os.path.basename(p) for p in F.values()}, sorted(I)
st = {k: I[os.path.basename(F[k])]['st'] for k in F}; assert st == {'看完': 'ok', '有跳舞': 'ok', '出錯': 'err', '一半': 'part', '沒看': 'none', '幫手在看': 'ok', '晚到': 'none'}, st
for k in F:
    x = I[os.path.basename(F[k])]; assert set(x) == {'n', 'z', 'k', 'dur', 'st'} and x['z'] == os.path.getsize(F[k]) and (x['k'] == D._key(F[k]) if st[k] != 'none' else x['k'] == '') and '/' not in x['n'] and '\\' not in x['n'], x
assert I[os.path.basename(F['看完'])]['dur'] == 120.5 and I[os.path.basename(F['幫手在看'])]['dur'] == 88 and I[os.path.basename(F['沒看'])]['dur'] == 0
sm = d['sum']; assert (sm['ok'], sm['none'], sm['part'], sm['err'], sm['bad'], sm['hl'], sm['hl_b'], sm['hl_del'], sm['px'], sm['px_b']) == (3, 2, 1, 1, 2, 2, 5000, 1, 2, 1000), sm
assert E.cfg['dance_hand']['st'] == 'done' and E.cfg['dance_hand']['sum'] == sm and v['px'] == [2, 1000]
# TikLive 真的程式讀這張單子
TKF = os.environ.get('TIK', '/home/claude/tik') + '/app/oldsc.py'
if os.path.exists(TKF):                                                            # 有 TikLive 的程式（V1.6.12 的 app/oldsc.py）就真的拿它來讀；雲端沒有就只對格式
    sp = importlib.util.spec_from_file_location('oldsc', TKF); K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
    HS_, HT = K.hand(J); assert {k: HS_[k] for k in ('t', 'n', 'ok', 'none', 'bad')} == {'t': d['t'], 'n': 7, 'ok': 3, 'none': 3, 'bad': 1} and all(d['sum'].get(k) == v for k, v in (HS_.get('sum') or {}).items()), HS_; assert K.HAND == D.HAND and K.VID == D.VID
    for k in F: s_ = os.stat(F[k]); assert K._key(F[k], s_) == D._key(F[k]) and HT[(os.path.basename(F[k]).lower(), s_.st_size)]['st'] == st[k]
    print('✔ 交接單：格式對、TikLive V1.6.12 的程式讀得懂', HS_)
else: print('✔ 交接單：格式對（這裡沒有 TikLive 的程式，沒拿它來讀）')
# ---- 凍結：結果檔、歷程、原檔都不再動
def snap(): return {str(f.relative_to(T)): (f.stat().st_size, f.stat().st_mtime_ns) for f in list(J.glob('*.json')) + list((J / '歷程').glob('*')) + [x for x in Path(src).rglob('*') if not str(x).startswith(out)] if f.is_file()}
S0 = snap(); time.sleep(0.05)
r = D.helper_api(E, {'p': F['晚到'], 'r': {'dur': 5}}, 'H4080', 'done'); assert not r['ok'], r; D.finish(E, F['沒看'], {'dur': 9}); D.finish(E, F['沒看'], {'_err': 'x', '_bad': True}); D.move_bad(E, F['沒看'])
D.hsy_add(E, 'x', {'cpu': 1}); assert not D.bad_back(E)['ok'] and not D.start(E)['ok'] and D.claim(E, 'x') is None
assert D.mark(E, F['有跳舞'], like=True, fav=True)['ok'] and D.feedback(E, F['有跳舞'], 'miss')['ok'] and D._edit_res(E, F['看完'], lambda R: R.__setitem__('_sm', 1))
r = D.trash(E, F['看完'], 'orig'); assert not r['ok'] and '交給 TikLive' in r['message'], r; r = D.trash(E, F['有跳舞'], 'both'); assert not r['ok']
(J / '回報.jsonl').unlink(); assert snap() == S0, [k for k in set(S0) | set(snap()) if S0.get(k) != snap().get(k)]
D.S.pop('resc', None); D._LC['t'] = 0; R = {r['n']: r for r in D.results(E)}; a = R[os.path.basename(F['有跳舞'])]; assert a['like'] and a['fav'] and a['st'] == 'dance' and R[os.path.basename(F['看完'])]['sm'] and not R[os.path.basename(F['一半'])]['like']
assert json.load(open(T + '/dance_marks.json'))[D._key(F['有跳舞'])]['_like'] is True
r = D.trash(E, F['有跳舞'], 'hl'); assert r['ok'] and not os.path.exists(hl) and snap() == S0, r                                  # 精華是使用者自己丟的：可以
assert D.frozen_file(E, F['沒看']) and not D.frozen_file(E, out + '/甲/別的_跳舞精華.mp4') and not D.frozen_file(E, src + '/_待查壞檔/甲/壞1.mp4') and not D.frozen_file(E, src + '/TikLive 舊帳號暫存/不算.mp4') and not D.frozen_file(E, src + '/甲/不是影片.txt') and not D.frozen_file(E, T + '/別的地方/x.mp4')
import core; assert core._tk_frozen(E, F['沒看']) and not core._tk_frozen(E, out + '/甲/別的_跳舞精華.mp4')
print('✔ 交接以後：結果檔、歷程、原檔一個位元都沒變；👍 ⭐ 另外記；精華可以自己丟；原片不能搬')
# ---- 調度不再報 dance；清 480p 暫存；重開還是凍結、單子不重出
import vs_sched as SC
E.perf = types.SimpleNamespace(cpu=1, ram=1, gpu={}); E.bg_running = lambda k: 0; E.cut_q = []; E.bg_pause = {}; E.bg_auto = {}; E.bg_sched_hold = lambda k: ''; E.db = types.SimpleNamespace(one=lambda *a: (0,), q=lambda s, *a: [] if 'ORDER BY' in s or 'GROUP BY' in s else [(0, 0, 0)])
ids = [a['id'] for a in SC.actions(E)]; assert 'dance' not in ids and 'dance_b' not in ids and {'ai_brain', 'to480', 'smooth', 'conv', 'xfer'} <= set(ids), ids
r = D.px_clear(E); assert r['ok']; time.sleep(1); assert not list((J / 'proxy').glob('*')) and snap() == S0 and os.path.exists(out + '/甲/別的_跳舞精華.mp4')
m0 = (J / D.HAND).stat().st_mtime_ns; cf = json.loads(json.dumps(E.cfg)); sys.modules.pop('vs_dance'); import vs_dance as D2; D2.QUIET = 1; D2.HD.update(frz=False, load=0); E2 = eng(**cf)
assert D2.frozen(E2) and D2.hand_view(E2)['st'] == 'done'; D2.kick(E2); time.sleep(2.5); assert (J / D.HAND).stat().st_mtime_ns == m0 and not D2.HD['run'] and D2.frozen_file(E2, F['沒看'])
print('✔ 調度不再報 dance、dance_b；480p 暫存按了才清；重開還是凍結')
# ---- 幫手那台：先傳好沒算的暫存清掉；沒有東西要交
T2 = T + '/h'; os.makedirs(T2 + '/dance_h'); mk(T2 + '/dance_h/sc_ab12.mp4', 500); open(T2 + '/dance_h/sc_ab12.mp4.json', 'w').write(json.dumps({'p': 'X:\\a.mp4', 'id': 'ab12', 'n': 'a.mp4', 'z': 500})); mk(T2 + '/dance_h/別的.txt', 3)
D2.HD.update(frz=False, ok_t=0, load=0); E3 = eng(T2, dance={'helper': {'on': True, 'master': 'http://127.0.0.1:9', 'key': 'k', 'name': 'H'}})
D2.HS['run'] = True; D2.hand_start(E3); time.sleep(3); assert D2.hand_view(E3)['st'] == 'stop' and os.path.exists(T2 + '/dance_h/sc_ab12.mp4'); D2.HS['run'] = False     # 舊的那條線還在算：等它
t0 = time.time()
while D2.hand_view(E3)['st'] != 'none' and time.time() - t0 < 40: time.sleep(.3)
assert D2.hand_view(E3)['st'] == 'none' and sorted(os.listdir(T2 + '/dance_h')) == ['別的.txt'] and not os.path.exists(T2 + '/dance/' + D.HAND) and not D2.frozen(E3), (D2.hand_view(E3), os.listdir(T2 + '/dance_h'))
assert not D2.px_clear(E3)['ok']; D2.helper_setup(E3, on=True); D2.kick(E3); time.sleep(.5); assert not D2.HS['run'] and D2.lite_state(E3)['hand']['st'] == 'none'
print('✔ 幫手那台：不再當幫手，先傳好沒算的暫存清掉')
# ---- 影片資料夾不在（硬碟沒接）：等，不出空的單子
T3 = T + '/n'; os.makedirs(T3); D2.HD.update(frz=False, ok_t=0, load=0); E4 = eng(T3, dance={'src': T3 + '/沒接上', 'out': T3 + '/o'}); D2.hand_start(E4); time.sleep(6.5); v = D2.hand_view(E4)
assert v['st'] == 'stop' and '硬碟沒接上' in v['msg'] and not os.path.exists(T3 + '/dance/' + D.HAND) and not D2.frozen(E4), v
os.makedirs(T3 + '/沒接上'); os.makedirs(T3 + '/dance', exist_ok=True); open(T3 + '/dance/' + 'a' * 20 + '.json', 'w').write('{}'); time.sleep(7); v = D2.hand_view(E4); assert v['st'] == 'stop' and '一支影片都沒有' in v['msg'] and not D2.frozen(E4), v
mk(T3 + '/沒接上/a.mp4', 10); t0 = time.time()
while D2.hand_view(E4)['st'] != 'done' and time.time() - t0 < 30: time.sleep(.3)
assert D2.hand_view(E4)['st'] == 'done' and json.load(open(T3 + '/dance/' + D.HAND))['items'][0]['st'] == 'none'
print('✔ 硬碟沒接上、資料夾是空的：等，不出空的交接單')
# ---- 更新的那一刻正在看兩支（舊版的線）：讓它看完、收下結果，不再接新的，然後才出交接單
T5 = T + '/u'; os.makedirs(T5 + '/s'); os.makedirs(T5 + '/o'); sys.modules.pop('vs_dance'); import vs_dance as M0; M0.TK = False                       # M0＝更新前那一份（還會自己看）
E5 = eng(T5, dance={'src': T5 + '/s', 'out': T5 + '/o', 'lpar': 2, 'auto': True}); E5.perf = types.SimpleNamespace(cpu=30, ram=40, gpu={}, gpus=[])
ex = str(M0.adir(E5)) + '/tlm_ai/tlm_ai'; os.makedirs(os.path.dirname(ex)); open(ex, 'w').write("""#!/usr/bin/env python3
import sys, json, time, os
a = sys.argv; g = lambda k: a[a.index(k) + 1]; p = 0
while p < 100:
    time.sleep(.1)
    try:
        c = json.load(open(g('--ctl')))
        if c.get('cancel'): sys.exit(1)
        if c.get('pause'): continue
    except Exception: pass
    p += 2.5; json.dump({'pct': min(100, p), 'stage': 't'}, open(g('--prog') + '.t', 'w')); os.replace(g('--prog') + '.t', g('--prog'))
json.dump({'v': 1, 'dur': 600, 'kf': {'np': [1] * 90, 'st': [.5] * 90}, 'dn': []}, open(g('--out'), 'w'))
"""); os.chmod(ex, 0o755)
for m in (M0,): m.move_bad = lambda *a: None; m.ensure_ff = lambda E_: True; m._salvage = lambda E_, p, J, R: R; m.sb_start = lambda E_: None; m.sys_now = lambda E_: {}; m.av_prewarm = lambda *a: None
for i in range(6): mk(f'{T5}/s/a{i}-20260101-{i}.mp4', 300 + i)
M0.HD.update(frz=False, ok_t=0); r = M0.start(E5); assert r['ok'], r; t0 = time.time()
while sum(1 for w in list((M0.S.get('jw') or {}).values()) if w.get('cur')) < 2 and time.time() - t0 < 20: time.sleep(.1)
cur = sorted(w['cur'] for w in M0.S['jw'].values() if w.get('cur')); assert len(cur) == 2, cur; time.sleep(1)
sys.modules.pop('vs_dance'); import vs_dance as D3; assert D3.TK and D3.S is M0.S and len(D3.oldies()) == 2 and not D3.S['job']['run']; D3.QUIET = 2; D3.HD['load'] = 0     # 熱更新：新的一份
D3.kick(E5); time.sleep(1.5); v = D3.hand_view(E5); assert v['st'] == 'stop' and '這台還有 2 支在看' in v['msg'], v
import vs_sched as SC2; E5.bg_running = lambda k: 0; E5.cut_q = []; E5.bg_pause = {}; E5.bg_auto = {}; E5.bg_sched_hold = lambda k: ''; E5.db = types.SimpleNamespace(one=lambda *a: (0,), q=lambda s, *a: [] if 'ORDER BY' in s or 'GROUP BY' in s else [(0, 0, 0)]); a5 = {a['id']: a for a in SC2.actions(E5)}; assert a5['dance'].get('q') == 0 and a5['dance'].get('note') == '看完就停', a5.get('dance')      # 手上那兩支還在看：照樣報（中央才會讓它看完），後面沒有在排的
t0 = time.time()
while D3.hand_view(E5)['st'] != 'done' and time.time() - t0 < 40: time.sleep(.3)
d = json.load(open(T5 + '/dance/' + D3.HAND)); ok = sorted(x['n'] for x in d['items'] if x['st'] == 'ok'); assert ok == cur and d['sum']['none'] == 4 and len(d['items']) == 6, (ok, cur, d['sum'], LG[-5:])
assert not D3.S['job']['run'] and not D3.oldies() and time.time() - t0 > 2; assert 'dance' not in [a['id'] for a in SC2.actions(E5)]; time.sleep(3); assert len([f for f in os.listdir(T5 + '/dance') if len(f) == 25]) == 2
print(f'✔ 更新時正在看的 2 支：讓它看完、收下，沒有再接新的；{time.time() - t0:.0f} 秒後出交接單', d['sum'])
assert not any(x.startswith('ERR') for x in LG), [x for x in LG if x.startswith('ERR')]
print('\n'.join('   ' + x for x in LG if '交給 TikLive' in x or '幫手' in x)); print('✔ thd 全過'); sys.stdout.flush(); os._exit(0)
