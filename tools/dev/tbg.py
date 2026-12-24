"""升級和大資料：舊設定不會跳回預設；資料庫 50 萬筆時開引擎要幾秒（超過就不發版）."""
import os, sys, time, json, tempfile, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app')); os.environ['VIDEOSIFT_SELFTEST'] = '1'
from pathlib import Path
import core
R = Path(tempfile.mkdtemp()); [(R / d).mkdir() for d in ('Data', 'LOG', 'UPDATE')]
old = {'cv_after': 'backup', 'cv_v2': True, 'drag_v2': True, 'drag_max': 333, 'cv_cap_t': 1, 'web_on': False, 'yield_on': True, 'yield_max': 7, 'nvenc_limit': 5, 'th_on': False, 'th_prio': 'below', 'dance': {'cap': 73, 'pxcap': 20, 'src': '', 'out': '', 'lpar': 4, 'short1': False}, 'b2_job': {'on': False}, 'b2_ex': ['F:/x'], 'thermal_cpu': 51, 'gpu2': {'on': False, 'k': {'conv': 'zz'}}, 'sched_url': 'https://a:9060/', 'sched_secret': 'q' * 40, '沒看過的': 5}
(R / 'Data' / 'settings.json').write_text(json.dumps(old, ensure_ascii=False), encoding='utf-8')
E = core.Engine(R, start=False, version='0.0.0'); import vs_dance as D, vs_dual as U, vs_sched as S; D._cfg(E); U.cfg(E); S.view(E); new = {k: E.cfg.get(k) for k in old}
assert {k: v for k, v in new.items() if k != 'dance'} == {k: v for k, v in old.items() if k != 'dance'}, [(k, old[k], new[k]) for k in old if old[k] != new[k]]; assert all(D._cfg(E)[k] == v for k, v in old['dance'].items()); print('✔ 舊設定全部照舊')
assert 'sched_secret' in E.PACK_EXCL and 'sched_url' in E.PACK_EXCL
c = E.db.con; cols = [r[1] for r in c.execute('PRAGMA table_info(files)')]; print('欄位', len(cols)); N = int(sys.argv[1]) if len(sys.argv) > 1 else 500000; t = time.time()
c.executemany('INSERT INTO files(path,folder,root,name,size,mtime) VALUES(?,?,?,?,?,?)' if {'root', 'name'} <= set(cols) else 'INSERT INTO files(path,folder,size,mtime) VALUES(?,?,?,?)', ((f'F:\\v\\{i % 900}\\{i}.mp4', f'F:\\v\\{i % 900}') + (('F:\\', f'{i}.mp4') if {'root', 'name'} <= set(cols) else ()) + (1000000 + i, 1.7e9 + i) for i in range(N))); c.commit(); print('放好', N, round(time.time() - t, 1), '秒')
E.shutdown(); time.sleep(.5); t = time.time(); E = core.Engine(R, start=False, version='0.0.0'); a = time.time() - t; t = time.time(); n = E.db.one('SELECT COUNT(*) FROM files')[0]; print(f'✔ {n:,} 筆：開引擎 {a:.2f} 秒、第一次數 {time.time() - t:.2f} 秒'); assert n == N and a < 6, a; shutil.rmtree(R, ignore_errors=True); os._exit(0)
