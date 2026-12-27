"""🔁 轉檔的來源：硬碟拔掉的不列、不能加、不算在排隊；檔案不在的自己拿掉（真的引擎和資料庫、真的資料夾）."""
import os, sys, time, tempfile, shutil
A = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'); sys.path.insert(0, A); os.environ['VIDEOSIFT_SELFTEST'] = '1'
from pathlib import Path
import core, vs_cvq as Q, vs_spd as P, vs_sched as C
R = Path(tempfile.mkdtemp()); [(R / d).mkdir() for d in ('Data', 'LOG', 'UPDATE')]; ERR = []
E = core.Engine(R, start=False, version='0'); E.log.err = lambda *a: ERR.append(str(a) + __import__('traceback').format_exc())
H = R / 'H'; K = R / 'K'; O = R / 'O'                                             # H 會拔掉；K 留著；O 不在影片庫設定裡（以前留下的）
for d in (H, K, O):
    (d / 'a').mkdir(parents=True); (d / 'b').mkdir()
    for i in range(6): (d / 'ab'[i % 2] / f'{d.name}{i}.ts').write_bytes(b'x' * 100)
E.cfg.set('roots', [str(H), str(K)])
for d in (H, K, O): E.db.xm('INSERT INTO files(path,root,folder,name,ext,size,dur,probed,has_v) VALUES(?,?,?,?,?,100,60,1,1)', [(str(p), str(d), str(p.parent), p.name, '.ts') for p in d.rglob('*.ts')])
I = lambda s: [r[0] for r in E.db.q(f"SELECT id FROM files WHERE name LIKE '{s}%'")]; S = lambda s: sorted(tuple(r) for r in E.db.q(f"SELECT cv_state, missing FROM files WHERE name LIKE '{s}%'"))
def again(): Q._st(E).update(roots=(0, []), ex={}, fd={}, t=0, tv=0); E._off_chk = {}
assert E.conv_candidates()['n'] == 18 and E.conv_add(I('H')) == 6 and E.conv_add(I('O')) == 6 and E.cv_add_note == '' and len(E.conv_queue()) == 12
# 拔掉兩顆
os.rename(H, R / 'H_'); os.rename(O, R / 'O_'); again(); assert set(Q.away(E)) == {str(H), str(O)}
c = E.conv_candidates(); assert c['n'] == 6 and len(c['away']) == 2 and not E.conv_queue() and not E.conv_eta()['n'] and Q.view(E)['n'] == 12, (c['n'], Q.view(E))
assert P._q_conv(E)['n'] == 0 and C._left(E, 'conv') == 0 and E.info()['cv_wait'] == 0
E.db.x('UPDATE files SET cv_state=0 WHERE name="H1.ts"'); assert E.conv_add(I('H1')) == 0 and '沒接上' in E.cv_add_note and S('H1') == [(0, 0)], (E.cv_add_note, S('H1'))      # 沒接上：不能加，也不能當成不見
assert '沒接上' in E.conv_candidates(folders=[str(H / 'a')])['why'] and E.conv_plan()['n_all'] == 6
Q.tidy(E); assert S('H').count((1, 0)) == 5 and len(E.cfg.get('cv_away')) == 2                                                                                                        # 一天內不拿掉
os.rename(R / 'H_', H); again(); assert len(E.conv_queue()) == 5 and Q.view(E)['n'] == 6; Q.tidy(E); assert len(E.cfg.get('cv_away')) == 1                                         # 接回來：接著排
os.rename(H, R / 'H_'); again(); Q.tidy(E); E.cfg.set('cv_away', {k: time.time() - 90000 for k in E.cfg.get('cv_away')}); again(); Q.tidy(E); assert Q.view(E)['n'] == 0 and S('O') == [(5, 0)] * 6 and not E.cfg.get('cv_away')
# 隔離的（拔掉超過 10 分鐘、路徑沒有代號）
E.db.x("INSERT INTO files(path,root,folder,name,ext,size,missing,cv_state) VALUES('|AB12|\\z.ts','|AB12|\\','|AB12|','z.ts','.ts',50,1,1)"); E.cfg.set('parked', {'AB12': {'root': 'G:\\', 'label': '舊硬碟'}}); again()
assert Q.view(E) == {'n': 1, 'bytes': 50, 'drives': [['G 槽（舊硬碟）', 1, 50]]}, Q.view(E); Q.tidy(E); assert S('z') == [(1, 1)]; assert Q.drop(E) == 1 and S('z') == [(5, 1)]
# 硬碟在，檔案被刪、整個資料夾被刪
E.conv_add(I('K')); (K / 'a' / 'K0.ts').unlink(); again(); Q.tidy(E); assert S('K0') == [(0, 1)] and len(E.conv_queue()) == 5
E.conv_cancel(); shutil.rmtree(K / 'b'); again(); c = E.conv_candidates(); assert c['n'] == 2 and S('K1') == [(5, 1)], (c['n'], S('K'))
(K / 'a' / 'K2.ts').unlink(); assert E.conv_add(I('K')) == 1 and '不在了' in E.cv_add_note, E.cv_add_note
# 重轉的拿掉：回到「轉好了」，不是取消
E.db.x("UPDATE files SET cv_state=1, cv_redo=1 WHERE name='H2.ts'"); again(); assert Q.drop(E) == 1 and S('H2') == [(3, 0)]
# 真的要轉的時候才發現不在：拿掉，不算失敗
E.db.x("UPDATE files SET cv_state=2 WHERE name='K4.ts'"); (K / 'a' / 'K4.ts').unlink(); r = dict(E.db.one("SELECT * FROM files WHERE name='K4.ts'")); E.cv_active[r['id']] = {'id': r['id'], 'proc': None}; E._conv_job(r); assert S('K4') == [(0, 1)], S('K4')
assert not ERR, ERR; print('✔ 硬碟拔掉的不列、不能加、不算排隊；檔案不在的拿掉；接回來接著排'); sys.stdout.flush(); os._exit(0)
