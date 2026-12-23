"""🧪 AI 大腦分析：整套跑一次（假模型、兩種抽法）：評分、補考、👍👎、停、跑的時候建索引會等、不碰正式索引."""
import h, time, os, sys, subprocess, json
R = '/tmp/b2t/lab'
MK = f'''
import os, subprocess
from PIL import Image
for n, c in (("紅色", (200, 30, 30)), ("藍色", (30, 30, 200)), ("2024-05", (30, 200, 30))):
    d = "{R}/" + n; os.makedirs(d, exist_ok=True)
    for i in range(8): Image.new("RGB", (320, 240), tuple(min(255, x + i * 3) for x in c)).save(f"{{d}}/p{{i}}.jpg")
    for i in range(3): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=0x%02x%02x%02x:s=320x180:r=10:d=%d" % (*c, 20 + i), "-g", "20", "-pix_fmt", "yuv420p", f"{{d}}/v{{i}}.mp4"], check=True)
open("{R}/紅色/bad.jpg", "w").write("x")
'''
subprocess.run(['python3', '-c', MK], check=True)
B, E, D, Y = h.setup(); D._brain = 0; D.S = {'job': {}}; D.HS = {}; D.PXJ = {}; D.SBS = {}; D.brain_first = lambda m=30: D.TURN.update(who='ai', until=time.time() + m * 60)
sys.modules.pop('vs_lab2', None); import vs_lab2 as L
def post(**d): r = L.post(E, d); print('   ', d, '→', r); return r
def fin(sec=120): h.wait(lambda: not L.state(E)['run'], sec, what='分析跑完')
W0 = L.workflows(E); f = next(w for w in W0 if w['id'] == 'fake'); assert len(W0) == 9
assert not post(a='start')['ok']
assert post(a='dir', p=R)['ok']; S = L.state(E); print('    考題', S['qs'], S['cnt']); assert [q['q'] for q in S['qs']] == ['紅色', '藍色']          # 日期資料夾不當考題
post(a='q', add='綠色、白')
L.workflows = lambda E: [dict(f, id='a1', name='標準'), dict(f, id='a2', name='關鍵畫面', wf={'kf': True})]
# 正式的建索引同時在跑：分析時要停在旁邊等
E.ff = '/tmp/b2t/ffslow.sh'; os.environ['FFSLOW'] = '1'
E.cfg.set('b2_roots', [{'path': '/tmp/b2t/media/v', 'photo': False, 'video': True}]); B.job_start(E); h.wait(lambda: (B.G['ev'].get('videos') or {}).get('done', 0) >= 1, 60)
r = post(a='start'); assert r['ok']; h.wait(B.lab_run, 60); assert not post(a='start')['ok']; time.sleep(2); print('    2.0 狀態：', B.status(E)['diag']['head']); assert B.status(E)['diag']['state'] == 'yield'
h.wait(lambda: (B.G['ev'].get('lab') or {}).get('k', 0) >= 1, 60); d0 = B.G['ev']['videos']['done']; time.sleep(3); assert B.G['ev']['videos']['done'] == d0, '建索引沒有停'
fin(); x = L.result(E, r['id']); print('    ', x['end'], x['why'], x['best'])
for w in x['wfs']: print('    ', w['name'], w['st'], w['wall'], 'np', w['np'], 'nv', w['nv'], 'nfr', w['nfr'], 'bad', w['bad'], w['sc'])
for q in x['qs']: print('    ', q)
assert x['end'] == 'done' and all(w['st'] == 'done' and w['np'] == 24 and w['nv'] == 9 and w['bad'] == 1 for w in x['wfs']); Q = {q['q']: q for q in x['qs']}
assert Q['紅色']['src'] == 'dir' and Q['紅色']['n'] == 11 and Q['紅色']['hit']['a1'] > .9 and Q['綠色']['src'] == 'most'
h.wait(lambda: not B.job_get(E).get('on'), 90, what='建索引自己接著做完'); assert h.cnt() == {'v1': 12}, h.cnt()               # 正式索引只有它自己的 12 支
i = x['tops']['a1']['綠色'][0][0]; post(a='mark', id=r['id'], q='綠色', i=i, v=-1); y = L.result(E, r['id']); q = [q for q in y['qs'] if q['q'] == '綠色'][0]; assert q['src'] == 'you' and q['n'] == Q['綠色']['n'] - 1 and y['marks']['綠色'][i] == -1
post(a='mark', id=r['id'], q='綠色', i=i, v=0); assert L.result(E, r['id'])['qs'][2]['src'] == 'most'
post(a='q', add='blue'); assert post(a='start', id=r['id'])['ok']; time.sleep(.5); fin(); z = L.result(E, r['id']); assert any(q['q'] == 'blue' for q in z['qs']) and z['wfs'][0]['wall'] == x['wfs'][0]['wall']      # 補考不重跑
r2 = post(a='start'); h.wait(lambda: (B.G['ev'].get('lab') or {}).get('i', 0) >= 1 and B.lab_run(), 60); post(a='stop'); fin(30); print('    停', L.result(E, r2['id'])['end']); assert L.result(E, r2['id'])['end'] == 'stopped' and len(L.state(E)['runs']) == 2, L.state(E)['runs']
# 比加速：7 種抽法、像不像標準、跟上一次比、鎖定
L.base_model = lambda E: 'fake'; W7 = L.speed_wfs(E); assert len(W7) == 7
a1 = post(a='start', kind='s'); time.sleep(.5); fin(); a2 = post(a='start', kind='s'); time.sleep(.5); fin(); v = L.result(E, a2['id'])
for w in v['wfs']: print('    ', w['id'], w['name'], w['st'], w['wall'], 'nfr', w['nfr'], 'fb', w['fb'], 'sim', w.get('sim'), w['sc'], 'prev', w['prev'])
print('    建議', v['best']); assert v['kind'] == 's' and v['np'] == 0 and all(w['st'] == 'done' and w['nv'] == 9 and w['prev'] for w in v['wfs']); K = {w['id']: w for w in v['wfs']}
assert K['s1']['sim'] == 1.0 and K['s2']['fb'] == 9
r = post(a='lock', id=a2['id'], w='s1'); assert r['ok'] and E.cfg.get('b2_wf')['wf'] == {'kf': 1} and L.state(E)['lock']['id'] == 's1'
E.cfg.set('b2_roots', [{'path': R, 'photo': False, 'video': True}]); B.job_start(E); time.sleep(1); h.wait(lambda: not B.job_get(E).get('on'), 60); c = h.cnt(); print('    用 ⚡1 建索引', c); assert c['v1'] == 21; post(a='lock', w=''); assert not E.cfg.get('b2_wf')
json.dump({'st': L.state(E), 'run': v}, open('/tmp/b2t/lab_s.json', 'w'), ensure_ascii=False)
json.dump({'st': L.state(E), 'run': x}, open('/tmp/b2t/lab.json', 'w'), ensure_ascii=False)
B.stop_all(); print('✔ 分析')
