"""雲端打包前的電腦版畫面測試（GitHub Actions 的 Windows 上跑，QT_QPA_PLATFORM=offscreen）.

真的把 SortCut 主視窗開起來：每一頁都切一次、打開讓路視窗、轉檔工作區各分頁，跑幾秒讓計時器動一動。
任何一個地方丟出錯誤（包含按鈕／計時器裡的錯誤）→ 測試失敗 → 這版不會發出去（不會把壞掉的版本推給使用者）。
"""
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
os.environ['VIDEOSIFT_SELFTEST'] = '1'
KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'app'))
ERR = []
_old = sys.excepthook
sys.excepthook = lambda t, v, tb: ERR.append(''.join(traceback.format_exception(t, v, tb)))


def pump(sec):
    from PySide6.QtWidgets import QApplication
    t = time.time() + sec
    while time.time() < t: QApplication.processEvents(); time.sleep(0.02)


def no_modal():
    """雲端沒有人按：所有會「等人按」的視窗直接回預設值，不然測試會卡住到逾時."""
    from PySide6.QtWidgets import QMessageBox, QDialog, QMenu, QFileDialog, QInputDialog
    for nm in ('question', 'information', 'warning', 'critical', 'about'):
        setattr(QMessageBox, nm, staticmethod(lambda *a, **k: QMessageBox.No))
    QMessageBox.exec = lambda self, *a, **k: 0
    QDialog.exec = lambda self, *a, **k: (self.show(), 0)[1]
    QMenu.exec = lambda self, *a, **k: None
    QFileDialog.getExistingDirectory = staticmethod(lambda *a, **k: '')
    QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: ('', ''))
    QFileDialog.getOpenFileNames = staticmethod(lambda *a, **k: ([], ''))
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: ('', ''))
    QInputDialog.getText = staticmethod(lambda *a, **k: ('', False))
    QInputDialog.getInt = staticmethod(lambda *a, **k: (0, False))
    QInputDialog.getItem = staticmethod(lambda *a, **k: ('', False))


def shot(w, name):
    """V0.6.44 每一頁存一張圖（雲端 Actions 的 ui-shots 可以下載來看畫面）."""
    try:
        d = KIT / 'ui_shots'; d.mkdir(exist_ok=True); w.grab().save(str(d / f'{name}.png'))
    except Exception as ex: print('  (截圖失敗)', name, ex, flush=True)


def step(name, fn):
    print('  ▶', name, flush=True)
    try: fn(); pump(0.3); print('  ✔', name, flush=True)
    except Exception: ERR.append(f'{name}\n{traceback.format_exc()}'); print('  ✖', name, flush=True)


def main():
    import faulthandler
    faulthandler.dump_traceback_later(300, exit=True)                           # 卡住 5 分鐘：印出卡在哪一行再結束（看 LOG 就知道）
    if os.name == 'nt' and not os.environ.get('QT_QPA_FONTDIR'): os.environ['QT_QPA_FONTDIR'] = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts')   # 截圖要有中文字
    from PySide6.QtWidgets import QApplication
    no_modal()
    import app as A
    import core
    qa = QApplication.instance() or QApplication(sys.argv)
    root = Path(tempfile.mkdtemp()); (root / 'Data').mkdir(); (root / 'LOG').mkdir(); (root / 'UPDATE').mkdir()
    A.ROOT = root
    A.BUS = A.Bus(); A.LOADER = A.ImgLoader(); A.ENG = core.Engine(root, version=A.APP_VERSION); qa._vs_eng = A.ENG
    try:                                                                        # V0.6.44 放一些假的影片紀錄，截圖才看得到畫面長怎樣
        import random, time as _t
        rnd = random.Random(1); rows = []
        for i in range(300):
            f = f'H:\\A0{i % 5}\\sub{i % 7}'
            rows.append((f + f'\\v{i}.mp4', 'H:\\', f, f'v{i}.mp4', '.mp4', rnd.randint(10 ** 8, 5 * 10 ** 9), _t.time() - rnd.randint(0, 30000000),
                         rnd.choice(['h264', 'hevc']), rnd.choice(['', '', 'S', 'A', 'E', 'F']), rnd.randint(30, 4000)))
        A.ENG.db.con.executemany("INSERT INTO files(path,root,folder,name,ext,size,mtime,vcodec,grade,probed,has_v,dur) VALUES(?,?,?,?,?,?,?,?,?,1,1,?)", rows); A.ENG.db.con.commit()
    except Exception as ex: print('  (假資料失敗)', ex, flush=True)
    import cProfile, pstats, io, time as _tt
    pr = cProfile.Profile(); t0_ = _tt.time(); pr.enable()
    w = A.Main()
    pr.disable(); print(f'  ⏱ 開主視窗 {(_tt.time() - t0_) * 1000:.0f} ms', flush=True)
    if os.environ.get('VS_PROFILE'):
        so = io.StringIO(); pstats.Stats(pr, stream=so).sort_stats('cumulative').print_stats(25); print(so.getvalue()[-6000:], flush=True)
    w.resize(1600, 1000); w.show(); qa._vs_main = w; pump(2.0)
    w.outer.setCurrentIndex(1)
    for pg in list(A.NavList.NAMES):
        step(f'頁面 {pg} {A.NavList.NAMES[pg][1]}', lambda pg=pg: (w._page(pg), pump(0.6), shot(w, f'p{pg:02d}')))
    step('封存頁（Ctrl+Shift+R）', w.open_archive)
    def yd():
        d = A.YieldDlg(w); d.show(); pump(1.0); d.load(); pump(0.5); shot(d, 'yield'); d.close()
    step('讓路視窗', yd)
    if hasattr(w, 'conv') and hasattr(w.conv, 'tabs'):
        step('切到轉檔', lambda: (w.nav.setCurrentRow(1), pump(0.5)))
        for i in range(w.conv.tabs.count()): step(f'轉檔分頁 {i}', lambda i=i: (w.conv.tabs.setCurrentIndex(i), pump(0.4), shot(w, f'conv{i}')))
    for nm in ('explore',):
        if hasattr(w, nm): step(f'{nm}', lambda nm=nm: getattr(w, nm).refresh() if hasattr(getattr(w, nm), 'refresh') else None)
    def wh():
        from PySide6.QtWidgets import QAbstractScrollArea
        pump(1.8); n = sum(1 for a in w.findChildren(QAbstractScrollArea) if a.viewport() is not None and a.viewport().property('_vsw'))
        print(f'  🖱 滾輪裝到 {n} 個捲動框', flush=True)
        if not n: raise RuntimeError('滾輪沒有裝到任何捲動框')
    step('滾輪加速', wh)
    def jpg():                                                                  # V0.6.71 🖼 JPG 圖片快速分類：讀資料夾、分類、上一張
        from PySide6.QtGui import QImage, QColor
        d = Path(tempfile.mkdtemp()) / 'pics'; (d / 'sub').mkdir(parents=True)
        for i in range(8):
            im = QImage(640, 480, QImage.Format_RGB32); im.fill(QColor.fromHsv(i * 40, 200, 200)); im.save(str((d / 'sub' if i % 2 else d) / f'p{i}.jpg'))
        w._page(75); pump(1.0); P = w.jpgp
        if P.E is None: pump(3.0); P.refresh()
        if P.E is None: raise RuntimeError('JPG：整理的引擎沒開')
        if not P.E.vc.cats(): P.E.vc.cat_add('風景')
        P._cfg(folder=str(d), i=0); P.start()
        for _ in range(100):
            pump(0.2)
            if P.ids: break
        print(f'  🖼 JPG 讀到 {len(P.ids)} 張', flush=True)
        if len(P.ids) != 8: raise RuntimeError(f'JPG 應該 8 張，讀到 {len(P.ids)}')
        P.load_cats(); pump(1.0); P.tag(P.cats[0]['id']); pump(0.8); P.step(-1); pump(0.8); shot(w, 'jpg')
        if P.i != 0 or (P.it.get(P.ids[0]) or {}).get('cat') != P.cats[0]['id']: raise RuntimeError('JPG：分類後回上一張，看不到剛剛選的')
        P.E.vc.cat_add('家人'); P.load_cats(); pump(1.0); a0, a1 = P.cats[0]['id'], P.cats[-1]['id']        # V0.6.73 長按拖曳換順序、右鍵選單
        P._reorder(a1, a0); pump(1.0)
        if P.cats[0]['id'] != a1: raise RuntimeError('JPG：分類換順序沒成功')
        from PySide6.QtWidgets import QMenu
        m_ = QMenu(); P._fill_cat_menu(m_, a0)
        if len(m_.actions()) < 6: raise RuntimeError('JPG：分類右鍵選單不完整')
        r_ = P.E.vc.cat_edit(a0, color='#ff7a00'); P.load_cats(); pump(1.0)                  # V0.6.75 🎨 換顏色
        if not r_.get('ok') or next(c for c in P.cats if c['id'] == a0)['color'] != '#ff7a00': raise RuntimeError('JPG：換顏色沒成功')
        print(f"  🖼 分類順序：{[c['name'] for c in P.cats]}", flush=True)
        import fc_jpg as J                                                                                          # V0.6.96 📊 統計、搬前預覽、復原這一批
        st = J.stats(P.E, str(d)); pv = J.preview(P.E, str(d)); print(f"  📊 {st['done']}/{st['tot']}；搬到 {pv['to']}", flush=True)
        if st['tot'] != 8 or st['done'] != 1 or pv['n'] != 1: raise RuntimeError(f'JPG：統計／預覽不對 {st} {pv}')
        src0 = (P.E.fc_file(P.ids[0]) or {}).get('path'); r_ = J.move(P.E, str(d))
        for _ in range(50):
            pump(0.2)
            if not P.E.vc.mv.get('run'): break
        moved = not os.path.exists(src0); print(f"  🚚 搬了：{moved}（{P.E.vc.mv.get('msg')}）", flush=True)
        if moved:
            r_ = J.undo_last(P.E); print(f'  ↩ {r_}', flush=True)
            if not os.path.exists(src0): raise RuntimeError(f'JPG：復原這一批沒有搬回來 {r_}')
        from PySide6.QtGui import QKeyEvent                                                                         # V0.6.96 ⌨ Backspace＝取消分類
        from PySide6.QtCore import QEvent, Qt as Qt_
        P.relist(keep=True) if hasattr(P, 'relist') else None; pump(1.0); P.step(-P.i); pump(0.5); f0 = P.ids[P.i]
        if (P.it.get(f0) or {}).get('cat'):
            P.keyPressEvent(QKeyEvent(QEvent.KeyPress, Qt_.Key_Backspace, Qt_.NoModifier)); pump(0.3)
            if (P.it.get(f0) or {}).get('cat'): raise RuntimeError('JPG：Backspace 沒有取消分類')
    step('🖼 JPG 圖片快速分類', jpg)
    def bdc():                                                                  # V0.6.77 🔁 兩邊比對
        import vs_bdcmp as BD
        d = Path(tempfile.mkdtemp()); (d / 'L' / 'a').mkdir(parents=True); (d / 'R' / 'x').mkdir(parents=True)
        for i in range(10):
            (d / 'L' / 'a' / f'f{i}.mp4').write_bytes(os.urandom(1000 + i))
            if i < 7: (d / 'R' / 'x' / f'f{i}.mp4').write_bytes((d / 'L' / 'a' / f'f{i}.mp4').read_bytes())
        A.ENG.cfg.set('bdcmp_ui', {'left': str(d / 'L'), 'right': str(d / 'R')}); w._page(76); pump(0.5); w.bdp._go()
        for _ in range(50):
            pump(0.2)
            if not BD._job(A.ENG)['run']: break
        w.bdp.refresh(True); pump(0.5); shot(w, 'bdcmp'); j = BD.view(A.ENG)
        print(f"  🔁 兩邊比對：{j.get('pct_n')}%", flush=True)
        if j.get('pct_n') != 70.0: raise RuntimeError(f"兩邊比對應該 70%，得到 {j.get('pct_n')}")
        P = w.bdp
        if P.tr.topLevelItemCount() < 1: raise RuntimeError('兩邊比對：樹狀圖是空的')
        it = P.tr.topLevelItem(0); it.setExpanded(True); pump(0.5)
        if it.childCount() != 10: raise RuntimeError(f'兩邊比對：展開資料夾應該 10 個檔，得到 {it.childCount()}')
        P.ck['same'].setChecked(False); pump(0.5); it = P.tr.topLevelItem(0); it.setExpanded(True); pump(0.5)
        if it.childCount() != 3: raise RuntimeError(f'兩邊比對：只看 ❓ 應該 3 個，得到 {it.childCount()}')
        shot(w, 'bdcmp_tree')
        (d / 'R' / 'x' / 'f7.mp4').write_bytes((d / 'L' / 'a' / 'f7.mp4').read_bytes()); time.sleep(1.1); w.bdp._go()          # V0.6.92 第二次比：留報告、比上次多幾 %
        for _ in range(50):
            pump(0.2)
            if not BD._job(A.ENG)['run']: break
        j = BD.view(A.ENG); R = BD.reports(A.ENG)
        print(f"  📚 報告 {len(R)} 份；比上次 {j.get('pct_n')} vs {(j.get('prev') or {}).get('pct_n')}", flush=True)
        if len(R) < 2 or not j.get('prev') or j['prev'].get('pct_n') != 70.0 or j.get('pct_n') != 80.0: raise RuntimeError('兩邊比對：報告／比上次不對')
        r = BD.open_report(A.ENG, R[-1]['id']); w.bdp.refresh(True); pump(0.3)
        if not r.get('ok') or BD.view(A.ENG).get('pct_n') != 70.0: raise RuntimeError(f'兩邊比對：打開舊報告不對 {r}')
        (d / 'R' / 'x' / 'f0.mp4').write_bytes(bytes(1000)); w.bdp._verify()                                                       # V0.6.93 🔬 抽查內容
        for _ in range(50):
            pump(0.2)
            if not BD._job(A.ENG)['run']: break
        vf = BD.view(A.ENG).get('vf') or {}; w.bdp.refresh(True); pump(0.3); shot(w, 'bdcmp_verify')
        print(f'  🔬 抽查：{vf}', flush=True)
        if vf.get('ok') != 6 or vf.get('bad') != 1: raise RuntimeError(f'兩邊比對：抽查內容應該 6 一樣 1 不一樣，得到 {vf}')
        import vs_xfer as XF                                                                                                       # V0.6.94「只有左邊有」→ 穩定搬檔
        r = BD.to_xfer(A.ENG, ['only'])
        if not r.get('ok'): raise RuntimeError(f'兩邊比對 → 穩定搬檔：{r}')
        for _ in range(60):
            pump(0.2)
            if all(j['state'] == 'done' for j in XF.view(A.ENG)['jobs']): break
        if not (d / 'R' / 'a' / 'f9.mp4').exists(): raise RuntimeError('兩邊比對 → 穩定搬檔：右邊沒有 a/f9.mp4')
        XF.ctl(A.ENG, 0, 'clear_done')
    step('🔁 兩邊比對', bdc)
    def xfer():                                                                 # V0.6.83 🚛 穩定搬檔：兩筆排隊、搬移後來源清掉
        import vs_xfer as XF
        d = Path(tempfile.mkdtemp()); (d / 'A' / 's').mkdir(parents=True); (d / 'B').mkdir(); (d / 'O1').mkdir(); (d / 'O2').mkdir()
        for i in range(300): (d / 'A' / 's' / f'p{i}.jpg').write_bytes(os.urandom(3000))
        (d / 'B' / 'big.mp4').write_bytes(os.urandom(40_000_000))
        w._page(77); pump(0.5); P = w.xfp
        P._add([str(d / 'A')]); P._set_dst([str(d / 'O1')]); P._go(); pump(0.3)
        P._add([str(d / 'B')]); P._set_dst([str(d / 'O2')]); P._setup(mode='move'); P._go(); pump(0.3)
        P._add([str(d / 'A')]); pump(1.0); P.refresh(); shot(w, 'xfer_run')
        for _ in range(100):
            pump(0.2)
            if all(j['state'] == 'done' for j in XF.view(A.ENG)['jobs']): break
        P.refresh(); pump(0.5); shot(w, 'xfer_done'); J = XF.view(A.ENG)['jobs']
        print(f"  🚛 穩定搬檔：{[(j['id'], j['state'], j['msg']) for j in J]}", flush=True)
        if len(J) != 2 or any(j['state'] != 'done' for j in J): raise RuntimeError('穩定搬檔：兩筆沒有都做完')
        if len(list((d / 'O1' / 'A' / 's').iterdir())) != 300: raise RuntimeError('穩定搬檔：複製的檔數不對')
        if (d / 'B').exists() or not (d / 'O2' / 'B' / 'big.mp4').exists(): raise RuntimeError('穩定搬檔：搬移後來源還在／目標沒有')
        if len(P.cards) != 2: raise RuntimeError('穩定搬檔：清單畫面不是 2 筆')
        if len(P.dks) != len(XF.view(A.ENG)['disks']): raise RuntimeError(f"穩定搬檔：硬碟卡片 {len(P.dks)} 張，應該 {len(XF.view(A.ENG)['disks'])} 張")   # V0.7.14
        if not all(j.get('csv') for j in J): raise RuntimeError('穩定搬檔：做完沒有明細 CSV')                                  # V0.6.88
        XF.reorder(A.ENG, [J[1]['id'], J[0]['id']]); P.refresh(); pump(0.3)                                           # V0.6.87 拖曳排順序
        if [j['id'] for j in XF.view(A.ENG)['jobs']] != [J[1]['id'], J[0]['id']] or P._order != [J[1]['id'], J[0]['id']]: raise RuntimeError('穩定搬檔：排順序沒變')
        XF.ctl(A.ENG, 0, 'clear_done'); XF.setup(A.ENG, src=[])
        (d / 'O3').mkdir(); (d / 'A' / 'big.bin').write_bytes(os.urandom(20_000_000)); XF.setup(A.ENG, add=[str(d / 'A')], dst=str(d / 'O3'), cap=1, mode='copy'); XF.enqueue(A.ENG); jid = XF.view(A.ENG)['jobs'][-1]['id']   # V0.6.84 🌳 樹狀圖、紅色＝已排過
        P._add([str(d)]); pump(1.5); P._tsig = None; P.refresh(); pump(0.3)
        top = P.src.topLevelItem(0); top.setExpanded(True); pump(0.5)
        names = {top.child(i).text(0): top.child(i).text(3) for i in range(top.childCount())}
        print(f'  🌳 樹狀圖：{names}', flush=True)
        if not any('A' in k and '已排在' in v for k, v in names.items()): raise RuntimeError(f'穩定搬檔：樹狀圖沒有標出已排過的 A：{names}')
        shot(w, 'xfer_tree'); P._dedup(); pump(0.5)
        if 'A' not in ((XF._draft(A.ENG).get('ex') or {}).get(str(d)) or []): raise RuntimeError('穩定搬檔：取消紅色沒有把 A 取消勾選')
        XF.only(A.ENG, str(d), 'A'); P._tsig = None; P.refresh(); pump(0.3)                                        # V0.6.85 右鍵「只勾這個」
        if 'O1' not in ((XF._draft(A.ENG).get('ex') or {}).get(str(d)) or []): raise RuntimeError('穩定搬檔：只勾這個沒有把同一層其他的取消')
        P._act(XF.check_all(A.ENG, str(d))); pump(0.3)
        if (XF._draft(A.ENG).get('ex') or {}).get(str(d)): raise RuntimeError('穩定搬檔：全部勾回來沒清掉')
        XF.ctl(A.ENG, jid, 'stop'); pump(2.0); XF.ctl(A.ENG, jid, 'remove'); XF.setup(A.ENG, src=[], cap=0)
    step('🚛 穩定搬檔', xfer)
    def xfer2():                                                                # V0.6.97 不開畫面的穩定搬檔測試（熱更新接手、讓別的搬檔…）
        sys.path.insert(0, str(Path(__file__).resolve().parent)); import t_xfer
        print('  ' + t_xfer.main(), flush=True)
    step('🚛 穩定搬檔（假引擎）', xfer2)
    def ai():                                                                   # V0.7.18 🧠 AI 找照片：畫面打得開、沒裝也不會壞；進階功能有這一格
        w._page(78); pump(0.4)
        if 79 not in w.advp.tiles: raise RuntimeError('進階功能沒有 🧠 AI 找照片')
        w._page(79); pump(0.8)
        if w.stack.currentIndex() != 25 or not hasattr(w.aip, 'refresh'): raise RuntimeError(f'AI 找照片頁沒打開：{w.stack.currentIndex()}')
        w.aip.refresh(True); pump(0.3); shot(w, 'ai')
        if w.aip.tb.rowCount() < 5: raise RuntimeError('模型清單是空的')
        P = w.aip; P._done('froots', {'ok': True, 'dirs': [{'path': 'X:/照片', 'name': 'X:/照片', 'n': 900, 'b': 3e9, 't0': 1.6e9, 't1': 1.7e9}]})   # V0.7.29 資料夾樹
        it = P.ftree.topLevelItem(1)
        if not it or '900' not in it.text(1): raise RuntimeError('資料夾樹沒有列出來')
        P._done('fkids', (it, {'ok': True, 'dirs': [{'path': 'X:/照片/家人', 'name': '家人', 'n': 800, 'b': 2e9}], 'here': 100, 'here_b': 1e9}))
        if it.childCount() != 1 or '800' not in it.child(0).text(1): raise RuntimeError('資料夾樹展開不對')
        P._fpick(it.child(0)); pump(0.2)
        if P.scope != 'X:/照片/家人' or P._kw().get('folder') != 'X:/照片/家人': raise RuntimeError('點資料夾沒有變成只找那裡')
        P._done('list', {'ok': True, 'rows': [{'id': 1, 'p': 'X:/照片/家人/a.jpg', 's': 0.0, 'w': 1, 'h': 1}], 'n': 500, 'off': 0}); pump(0.2)
        if P.grid.count() != 1 or not P.b_more.isVisibleTo(P): raise RuntimeError('列出全部／再多列不對')
        shot(w, 'ai_tree')
    step('🧠 AI 找照片', ai)
    def ig():                                                                   # V0.7.40 📥 IG 整理：認檔名、掃描、整理、復原、小卡
        import vs_ig as IG
        if IG.new_name(IG.parse('fantasy800818 DgAGYvKGuX8 06.jpg'))[:10] != '2026-11-21': raise RuntimeError('YTDown 檔名認錯')
        if IG.parse('___cxyhm_20260504_p_3889613886043974592_2_3889613869300263436.jpg')['u'] != '___cxyhm': raise RuntimeError('RPOSTY 檔名認錯')
        d = Path(tempfile.mkdtemp()); (d / 'src').mkdir(); (d / 'src' / 'fantasy800818 DgAGYvKGuX8 06.jpg').write_bytes(b'x' * 10); (d / 'src' / 'a.jpg').write_bytes(b'y')
        IG.setup(A.ENG, str(d / 'dest'), [str(d / 'src')]); IG.scan(A.ENG); t0 = time.time()
        while IG.JOB['run'] and time.time() - t0 < 20: pump(0.1)
        IG.run(A.ENG); t0 = time.time()
        while IG.JOB['run'] and time.time() - t0 < 20: pump(0.1)
        if not (d / 'dest' / 'fantasy800818' / '2026').is_dir() or not (d / 'src' / 'a.jpg').exists(): raise RuntimeError('整理結果不對')
        w._page(80); pump(0.8)
        if w.stack.currentWidget() is not w.igp: raise RuntimeError('IG 整理頁沒打開')
        w.igp._load(True); pump(0.3); shot(w, 'ig')
        if w.igp.lst.count() != 1: raise RuntimeError('小卡數量不對')
        IG.undo(A.ENG); t0 = time.time()
        while IG.JOB['run'] and time.time() - t0 < 20: pump(0.1)
        if not (d / 'src' / 'fantasy800818 DgAGYvKGuX8 06.jpg').exists(): raise RuntimeError('復原沒搬回去')
    step('📥 IG 整理', ig)
    def portal():                                                               # V0.7.42 📱 其他手機入口：開一個、PIN 登入、只看得到那個資料夾
        import vs_portal as PT, json as _j, urllib.request as _u
        d = Path(tempfile.mkdtemp()); (d / '2026-05 實測').mkdir(); (d / '2026-05 實測' / 'a.txt').write_text('x'); (d / 'b.stl').write_text('x')
        A.ENG.cfg.set('web_on', True)
        r = PT.add(A.ENG, '工作', str(d), '5678')
        if not r.get('ok'): raise RuntimeError('入口開不起來：' + str(r))
        P = PT.view(A.ENG)['rows'][0]; port = P['port']; pump(0.5)
        def call(path, body=None, tok=''):
            rq = _u.Request(f'http://127.0.0.1:{port}{path}', data=_j.dumps(body).encode() if body is not None else None, headers={'Content-Type': 'application/json', 'X-PT-Token': tok})
            try: return _j.loads(_u.urlopen(rq, timeout=5).read())
            except Exception as ex: return _j.loads(ex.read()) if hasattr(ex, 'read') else {'err': str(ex)}
        if call('/api/list').get('login') is not True: raise RuntimeError('沒登入也看得到')
        if call('/api/login', {'pin': '0000'}).get('ok'): raise RuntimeError('PIN 錯也能登入')
        t = call('/api/login', {'pin': '5678'}).get('token')
        L = call('/api/list', tok=t)
        if len(L.get('rows') or []) != 2: raise RuntimeError(f'入口的檔案數不對：{L}')
        if call('/api/ai', tok=t).get('ok') is not False: raise RuntimeError('入口碰得到 SortCut 其他功能')
        w._page(81); pump(0.5)
        if w.stack.currentWidget() is not w.ptp: raise RuntimeError('其他手機入口頁沒打開')
        shot(w, 'portal'); PT.remove(A.ENG, P['id']); PT.stop_all()
    step('📱 其他手機入口', portal)
    def lite():                                                                 # V0.7.51 🤝 幫手小視窗
        import vs_dance as DN
        DN.helper_setup(A.ENG, on=True, master='http://127.0.0.1:1', key='x', lite=True); pump(0.3)
        w._tray_click(); pump(0.5)
        if getattr(w, 'lite', None) is None or not w.lite.isVisible(): raise RuntimeError('幫手小視窗沒打開')
        shot(w.lite, 'lite'); DN.helper_setup(A.ENG, on=False, lite=False); w.lite.hide(); pump(0.3)
    step('🤝 幫手小視窗', lite)
    def ubar():                                                                 # V0.7.32 更新說明很長也不能把主視窗撐寬
        w0 = w.width(); w.ubar_l.setText('☁ 雲端有新版：V0.7.31 → <b>V0.7.32</b>　' + '很長的更新說明；' * 120); w.ubar.show(); pump(0.4)
        if w.width() > w0 + 4: raise RuntimeError(f'更新列把視窗撐寬了：{w0} → {w.width()}')
        if w.ubar_l.height() > 60: raise RuntimeError(f'更新列太高：{w.ubar_l.height()}')
        shot(w, 'ubar'); w.ubar.hide(); pump(0.2)
    step('☁ 更新列不撐寬視窗', ubar)
    def idle():                                                                 # V0.6.69 閒著 10 秒用多少 CPU（畫面那邊），印出最花時間的
        import cProfile, pstats, io
        w._page(0); pump(2.0); pr = cProfile.Profile(); c0 = time.process_time(); pr.enable(); pump(10.0); pr.disable()
        print(f'  💤 閒著 10 秒 CPU {time.process_time() - c0:.2f} 秒', flush=True)
        so = io.StringIO(); pstats.Stats(pr, stream=so).sort_stats('tottime').print_stats(12); print(so.getvalue()[-3500:], flush=True)
    step('閒著的 CPU', idle)
    pump(3.0)
    try:
        w.quitting = True; w.close(); pump(0.5); A.ENG.shutdown() if hasattr(A.ENG, 'shutdown') else None
    except Exception: pass
    res = KIT / 'smoke_result.txt'                                              # Windows 上結束碼有時被別的執行緒蓋掉：結果另外寫檔，雲端看這個檔
    res.write_text('FAIL' if ERR else 'UI SMOKE OK', encoding='utf-8')
    if ERR:
        print('\n========== 畫面測試失敗 ==========\n' + '\n----------\n'.join(ERR[:20]), flush=True); os._exit(1)
    print('UI SMOKE OK', flush=True); os._exit(0)


if __name__ == '__main__':
    main()
