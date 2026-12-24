"""資料庫：有人佔著很久時，手機／背景的查詢不能等；檢查、備份不鎖；設定、健康狀態對."""
import os, sys, time, types, threading, shutil, sqlite3
os.environ['VIDEOSIFT_SELFTEST'] = '1'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import core; from pathlib import Path
T = Path('/tmp/b2t/tlk'); shutil.rmtree(T, ignore_errors=True)
for d in ('Data', 'LOG', 'UPDATE'): (T / d).mkdir(parents=True)
E = core.Engine(T, version='0', start=False); D = E.db
D.xm('INSERT INTO files(path,root,folder,name,ext,size,mtime) VALUES(?,?,?,?,?,?,?)', [(f'/a/{i}.mp4', '/a', '/a', f'{i}.mp4', '.mp4', i, 0) for i in range(200000)])
def th(f):
    r = []; x = threading.Thread(target=lambda: r.append((time.time(), f(), time.time()))); x.start(); return x, r
D.con.create_function('slp', 1, lambda s: time.sleep(s) or 1)
h, _ = th(lambda: D.one('SELECT slp(6)')); time.sleep(.3)
L = [th(lambda: D.one('SELECT COUNT(*) FROM files')[0]) for _ in range(20)]
for x, r in L: x.join(); assert r[0][1] == 200000 and r[0][2] - r[0][0] < 3, r
print('有人佔著 6 秒：20 個手機查詢最慢', round(max(r[0][2] - r[0][0] for _x, r in L), 2), '秒')
t = time.time(); I = [th(E.info) for _ in range(30)]; [x.join() for x, _r in I]; assert I[0][1][0][1]['files'] == 200000; print('info 30 條', round(time.time() - t, 2)); h.join()
t = time.time(); assert E.db_check() is True and E.db_health['ok'] is True; print('檢查', round(time.time() - t, 2))
o = E.db_backup('測試'); assert o and sqlite3.connect(o).execute('SELECT COUNT(*) FROM files').fetchone()[0] == 200000
D.x('UPDATE files SET size=7 WHERE id=1'); x, r = th(lambda: D.one('SELECT size FROM files WHERE id=1')[0]); x.join(); assert r[0][1] == 7
import fc_core; F = fc_core.Store(T / 'fc.sqlite3'); F.backup_to(T / 'fcb.sqlite3'); assert (T / 'fcb.sqlite3').stat().st_size > 1000; print('✔ tlk')
