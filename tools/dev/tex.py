"""排除資料夾：正在看的不看、做好的找不到、拿掉排除就回來（不用重做）、壞檔資料夾清單."""
import h, os, shutil, time
from tb import run_job
B, E, D, Y = h.setup(); M = '/tmp/b2t/mex'; shutil.rmtree(M, ignore_errors=True); os.makedirs(M + '/照片'); os.makedirs(M + '/程式/icons/a')
src = [os.path.join(d, f) for d, _x, fs in os.walk('/tmp/b2t/media') for f in fs if f.lower().endswith(('.jpg', '.png'))][:3]
for i, s in enumerate(src): shutil.copy(s, f'{M}/照片/{i}.jpg'); shutil.copy(s, f'{M}/程式/icons/a/{i}.jpg')
for i in range(4): open(f'{M}/程式/icons/bad{i}.png', 'wb').write(b'nope')
E.cfg.set('b2_roots', [{'path': M, 'photo': True, 'video': True}]); B.job_start(E); run_job(B, E, 90, show=False); print(h.cnt()); assert h.cnt() == {'p1': 6, 'p-1': 4}
r = B.bad_dirs(E); print(r['rows']); assert r['rows'][0]['p'] == M + '/程式/icons' and r['rows'][0]['bad'] == 4
n = lambda: B.listing(E, '', '', 0, 100)['total']; s = lambda: len(B.search(E, '紅色', '', None, 100)['items']) if 'items' in B.search(E, '紅色', '', None, 100) else len(B.search(E, '紅色', '', None, 100)['files'])
a, b = n(), s(); r = B.ex_add(E, [M + '/程式']); print(r); assert r['ok'] and r['off'] == 7
assert n() == 3 and h.cnt() == {'p1': 3, 'p3': 7}; b2 = s(); print('搜尋', b, '→', b2); assert b2 < b
assert B.ex_add(E, [M])['ok'] is False
shutil.copy(src[0], M + '/程式/new.jpg'); B.job_start(E); run_job(B, E, 60, show=False); assert h.cnt() == {'p1': 3, 'p3': 7}, h.cnt()
st = B.status(E); assert st['ex'] == [M + '/程式'] and st['info']['files'] == 3, st['info']
r = B.ex_del(E, M + '/程式'); print(r); assert r['on'] == 7 and h.cnt() == {'p1': 6, 'p0': 4}; assert s() == b
B.job_start(E); run_job(B, E, 60, show=False); print(h.cnt()); assert h.cnt() == {'p1': 7, 'p-1': 4}; B.stop_all(); print('✔ tex')
