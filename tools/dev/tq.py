"""2.0 搜尋：好幾樣、以圖找圖、日期、壞檔／不見了清單、每天自動."""
import h, time, os, base64, shutil
from tb import run_job
B, E, D, Y = h.setup(); M = '/tmp/b2t/q'; shutil.rmtree(M, ignore_errors=True); shutil.copytree('/tmp/b2t/lab', M)
os.utime(M + '/紅色/p0.jpg', (1.6e9, 1.6e9)); open(M + '/壞的.mp4', 'wb').write(b'x' * 99)
E.cfg.set('b2_roots', [{'path': M, 'photo': True, 'video': True}]); B.job_start(E); run_job(B, E, 120, show=False); print(h.cnt())
nm = lambda r, n=4: [x['path'].replace(M, '') for x in r['items'][:n]]
r = B.search(E, '紅'); print('紅', nm(r), r['terms']); assert '紅色' in r['items'][0]['path']
r = B.search(E, '紅 藍'); print('紅 藍', nm(r), r['terms'], r['items'][0]['z']); assert r['ok'] and r['terms'] == ['紅', '藍']
assert not B.search(E, 'red car')['terms'] and B.search(E, 'red car、dog')['terms'] == ['red car', 'dog']
i = next(x['id'] for x in B.listing(E, kind='p')['items'] if '藍色' in x['path']); r = B.search(E, '', like=i); print('像', nm(r)); assert all('藍色' in p for p in nm(r))
r = B.search(E, '', img=base64.b64encode(open(M + '/2024-05/p3.jpg', 'rb').read()).decode()); print('傳圖', nm(r)); assert '2024-05' in nm(r)[0]
r = B.search(E, '紅', t0=1.5e9, t1=1.7e9); print('日期', nm(r)); assert len(r['items']) == 1; assert B.listing(E, t0=1.5e9, t1=1.7e9)['total'] == 1
r = B.listing(E, st=-1); print('壞', [(x['path'], x['why']) for x in r['items']]); assert r['total'] == 2 and all(x['why'] for x in r['items'])
os.remove(M + '/紅色/p1.jpg'); B.job_start(E); time.sleep(1); run_job(B, E, 60, show=False); r = B.listing(E, st=2); assert r['total'] == 1; n0 = B.listing(E)['total']; print(B.gone_clear(E)); assert B.listing(E, st=2)['total'] == 0 and B.listing(E)['total'] == n0 and B.search(E, '紅')['ok']
assert not B.auto_due(E); E.cfg.set('b2_auto', True); a = B.auto_due(E); print('自動', a, time.localtime().tm_hour); assert a == (time.localtime().tm_hour >= 4) and not B.auto_due(E)
B.stop_all(); print('✔ 搜尋')
