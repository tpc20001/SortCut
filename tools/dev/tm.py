import h, time, json, os, sys, sqlite3
from tb import run_job
M = '/tmp/b2t/media'
print('== M 模型：索引認定一個、換模型＝整個重做；1.0 收掉；舊資料算大小／刪掉')
B, E, D, Y = h.setup(); import vs_ai as A
E.cfg.set('b2_roots', [{'path': M + '/v', 'photo': False, 'video': True}, {'path': M + '/p', 'photo': True, 'video': False}]); B.job_start(E); run_job(B, E, 120, show=False)
print('   做完', h.cnt(), '｜索引的模型＝', repr(B.index_model(E)), '｜現在用＝', B.model_name(E)); assert B.index_model(E) == 'fake'
# 勾選順序亂掉也不會換模型
E.cfg.set('ai_models', ['XLM-Roberta-Base-ViT-B-32__laion5b_s13b_b90k', 'fake']); assert B.model_name(E) == 'fake'
r = B.search(E, 'red'); print('   搜尋', r.get('ok'), len(r.get('items') or []), r.get('message', '')); assert r.get('ok') and r['items']
# 假裝索引是用別的模型做的 → 建索引不准混
B.stop_all(); time.sleep(1); c = sqlite3.connect('/tmp/b2t/data/ai2/brain2.sqlite3'); c.execute("UPDATE meta SET v='old-model' WHERE k='model'"); c.execute("UPDATE files SET state=0 WHERE id IN (SELECT id FROM files WHERE kind='v' LIMIT 2)"); c.commit(); c.close()
B.G['ro'] = None; print('   索引模型', B.index_model(E), '｜model_name', repr(B.model_name(E)))
assert B.model_name(E) == ''                                                      # 檔案不見了：不會偷偷換
st = B.status(E); print('   ', st['diag']['head'][:80]); assert st['diag']['state'] == 'nomodel'
# 換模型（整個重做）
A.INFO['fake'] = ('fake', '假模型', 1, '-', '小', '測試'); r = B.model_switch(E, 'fake'); print('  ', r); assert r['ok'], r
run_job(B, E, 120, show=False); B.G['ro'] = None; print('   重做完', h.cnt(), B.index_model(E)); assert h.cnt() == {'p1': 30, 'p-1': 3, 'v1': 12} and B.index_model(E) == 'fake'
c = h.db(); nfr = c.execute('SELECT COUNT(*) FROM frames').fetchone()[0]; c.close(); print('   畫面特徵', nfr); assert nfr > 30
# /api/ai 的狀態
S = A.state(E); print('   state: installed', S['installed'], 'cur', S['cur'], 'models', len(S['models']), 'old', S['old'])
# 1.0 收掉
class W1:
    def __init__(s): s.stopped = False; s.p = None
    def stop(s): s.stopped = True
w1 = W1(); G = A._G(E); G['w'] = w1; G['retired'] = False; E.cfg.set('ai_auto', True)
assert A.retire(E) is True; time.sleep(0.5); print('   retire：ai_auto', E.cfg.get('ai_auto'), 'w', G.get('w'), '1.0 工人被叫停', w1.stopped, 'vstop', G.get('vstop')); assert w1.stopped and E.cfg.get('ai_auto') is False and G['w'] is None and A.retire(E) is False
# 1.0 舊資料
d = '/tmp/b2t/data/ai'; os.makedirs(d + '/vframes/abc', exist_ok=True); os.makedirs(d + '/models/buffalo_l', exist_ok=True); os.makedirs(d + '/models/keepme', exist_ok=True); os.makedirs(d + '/py', exist_ok=True)
for f, n in (('ai.sqlite3', 5000), ('ai_th.sqlite3', 3000), ('vids.ok', 2), ('vframes/abc/1.jpg', 700), ('vframes/abc/2.jpg', 800), ('models/buffalo_l/det.onnx', 900), ('models/keepme/model.onnx', 400), ('py/python.exe', 100)): open(f'{d}/{f}', 'wb').write(b'x' * n)
o = A.old_data(E, fresh=True); o = h.wait(lambda: (A.old_data(E) or {}).get('ready') and A.old_data(E), 10); print('   舊資料', o); assert o['files'] == 6 and o['bytes'] == 5000 + 3000 + 2 + 700 + 800 + 900
r = A.old_delete(E); print('  ', r); h.wait(lambda: not A._G(E)['old_del'].get('run'), 20); print('  ', A._G(E)['old_del'])
left = sorted(os.path.relpath(os.path.join(r_, f), d) for r_, _d, fs in os.walk(d) for f in fs); print('   還在的：', left)
assert left == ['models/keepme/model.onnx', 'py/python.exe'], left
assert os.path.exists('/tmp/b2t/data/ai2/brain2.sqlite3')
r = A.remove_model(E, 'fake'); print('  ', r); assert not r['ok']                 # 索引在用的模型不能刪
B.stop_all(); print('   ✔ M')
