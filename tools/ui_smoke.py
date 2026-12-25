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


def thr_cpu():
    """{執行緒編號: 用掉幾秒 CPU}（Windows 問系統；Linux 看 /proc）."""
    import threading; o = {}
    if os.name != 'nt':
        for t in os.listdir('/proc/self/task'): x = open(f'/proc/self/task/{t}/stat').read().rsplit(')', 1)[1].split(); o[int(t)] = (int(x[11]) + int(x[12])) / 100
        return o
    import ctypes as c; from ctypes import wintypes as wt; k = c.WinDLL('kernel32'); k.OpenThread.restype = wt.HANDLE; k.CreateToolhelp32Snapshot.restype = wt.HANDLE
    class TE(c.Structure): _fields_ = [('sz', wt.DWORD), ('u', wt.DWORD), ('tid', wt.DWORD), ('pid', wt.DWORD), ('a', wt.LONG), ('b', wt.LONG), ('f', wt.DWORD)]
    h = wt.HANDLE(k.CreateToolhelp32Snapshot(4, 0)); e = TE(); e.sz = c.sizeof(TE); r = k.Thread32First(h, c.byref(e)); me = os.getpid()
    while r:
        if e.pid == me:
            t = k.OpenThread(0x40, False, e.tid)
            if t:
                F = [wt.FILETIME() for _ in range(4)]
                if k.GetThreadTimes(wt.HANDLE(t), *[c.byref(x) for x in F]): o[int(e.tid)] = sum((x.dwHighDateTime << 32 | x.dwLowDateTime) for x in F[2:]) / 1e7
                k.CloseHandle(wt.HANDLE(t))
        r = k.Thread32Next(h, c.byref(e))
    k.CloseHandle(h); return o


def step(name, fn):
    print('  ▶', name, flush=True)
    try: fn(); pump(0.3); print('  ✔', name, flush=True)
    except Exception: ERR.append(f'{name}\n{traceback.format_exc()}'); print('  ✖', name, flush=True)


def main():
    import faulthandler
    faulthandler.dump_traceback_later(420, exit=True)                           # 卡住 7 分鐘：印出卡在哪一行再結束（看 LOG 就知道）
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
    def yd():
        assert not hasattr(A, 'YieldDlg') and not hasattr(w, 'lv') and w.dsp.isVisibleTo(w)      # V0.9.15 舊的 Lv 拿掉了，原本的位置是 🚦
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
    def ai():                                                                   # V0.8.98 🧠 AI 大腦 2.0 的電腦版入口（1.0 拿掉了）：打得開、狀態讀得到、沒裝元件也不會壞；進階功能有這一格
        w._page(78); pump(0.4)
        if 79 not in w.advp.tiles: raise RuntimeError('進階功能沒有 🧠 AI 大腦 2.0')
        w._page(79); pump(0.8)
        if w.stack.currentIndex() != 25 or not hasattr(w.aip, 'refresh'): raise RuntimeError(f'AI 大腦 2.0 頁沒打開：{w.stack.currentIndex()}')
        w.aip.refresh(True)
        for _ in range(60):
            pump(0.25)
            if w.aip.l_head.text() not in ('', '讀取中…'): break
        shot(w, 'ai'); print(f'  🧠 {w.aip.l_head.text()}｜{w.aip.l_cnt.text()}', flush=True)
        if w.aip.l_head.text() in ('', '讀取中…', '讀不到狀態'): raise RuntimeError(f'AI 大腦 2.0 狀態沒出來：{w.aip.l_head.text()}｜{w.aip.l_msg.text()}')
        if w.aip.b_stop.isEnabled(): raise RuntimeError('沒在建索引，「停」卻可以按')
        import vs_ai                                                           # 手機頁「⚙ AI 元件和模型」用的那一份狀態
        S = vs_ai.state(A.ENG)
        if len(S.get('models') or []) < 5 or S.get('installed'): raise RuntimeError(f"AI 元件狀態不對：{len(S.get('models') or [])} 個模型、installed={S.get('installed')}")
        if vs_ai.retire(A.ENG) not in (True, False): raise RuntimeError('收掉 1.0 的那一步有問題')
    step('🧠 AI 大腦 2.0（電腦版入口）', ai)
    def who():                                                                  # V0.8.97 📟 誰在用 CPU／GPU：在真的 Windows 上量得起來（雲端這台沒有顯示卡，顯示卡那幾格會是 0）
        import vs_who
        r = vs_who.view(A.ENG)
        for _ in range(60):
            pump(0.25); r = vs_who.view(A.ENG)
            if r.get('ready') and len(r['cards'][0]['hist']['cpu']) >= 2: break
        print('  📟', {c['k']: (c['cpu'], c['gpu'], c['n']) for c in r['cards']}, r.get('tot'), r.get('err'), flush=True)
        if not r.get('ready') or r.get('err'): raise RuntimeError(f"誰在用 CPU／GPU 量不起來：{r.get('err')}")
        K = {c['k']: c for c in r['cards']}
        if K['main']['n'] < 1: raise RuntimeError('主程式自己沒有被算到')
        if not all(isinstance(c['cpu'], (int, float)) and 0 <= c['cpu'] <= 100 for c in r['cards']): raise RuntimeError('CPU 的數字不對')
    step('📟 誰在用 CPU／GPU', who)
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
        w._page(0); pump(2.0); T0 = thr_cpu(); W_ = {}; go = [True]
        def smp():                                                              # V0.9.07 每 50 毫秒看每條背景執行緒停在哪一行：抓「沒事卻一直在忙」的
            while go[0]:
                for k, f in list(sys._current_frames().items()): q = W_.setdefault(k, {}); x = f'{os.path.basename(f.f_code.co_filename)}:{f.f_lineno} {f.f_code.co_name}'; x += f' < {os.path.basename(f.f_back.f_code.co_filename)}:{f.f_back.f_lineno} {f.f_back.f_code.co_name}' if f.f_back else ''; q[x] = q.get(x, 0) + 1
                time.sleep(0.05)
        import threading; threading.Thread(target=smp, name='Smp', daemon=True).start()
        c0 = time.process_time(); pump(10.0); go[0] = False; T1 = thr_cpu(); nm = {t.native_id: (t.name, t.ident) for t in threading.enumerate()}
        print(f'  💤 閒著 10 秒 CPU {time.process_time() - c0:.2f} 秒；每條執行緒：', flush=True)
        for tid, c in sorted(((k, v - T0.get(k, 0)) for k, v in T1.items()), key=lambda x: -x[1])[:6]: n_ = nm.get(tid, ('（不是 Python 的）', 0)); print(f'     {c:.2f} 秒 {n_[0]}', sorted(W_.get(n_[1], {}).items(), key=lambda x: -x[1])[:3], flush=True)
        pr = cProfile.Profile(); c0 = time.process_time(); pr.enable(); pump(10.0); pr.disable()
        print(f'  💤 閒著 10 秒 CPU {time.process_time() - c0:.2f} 秒', flush=True)
        so = io.StringIO(); pstats.Stats(pr, stream=so).sort_stats('tottime').print_stats(12); print(so.getvalue()[-3500:], flush=True)
    step('閒著的 CPU', idle)
    def pfl():                                                                  # V0.9.07 效能浮窗：九格
        f = A.PerfFloat(); f.show(); pump(9.0); print('  📟 浮窗', f.height(), f.who, flush=True); shot(f, 'perf_float')
        if not f.who: raise RuntimeError('效能浮窗沒有「誰在用」')
        h1 = f.height(); f.tm.stop(); A.ENG.perf.gpus = [{'id': 'a', 'short': '3060', 'util': 42.0, 'enc': 20.0, 'dec': 8.0, 'mem': 6000.0, 'mem_t': 12288.0, 'temp': 61.0, 'disp': True}, {'id': 'b', 'short': '1080 Ti', 'util': 97.0, 'enc': 0.0, 'dec': 30.0, 'mem': 9000.0, 'mem_t': 11264.0, 'temp': 84.0, 'disp': False}]
        f.who = [(k, 5, 40, '3060＋1080 Ti' if i < 2 else '') for i, k in enumerate(f.WHO_N)][:9]; f._wb = True; f._tick(); shot(f, 'perf_float2'); print('  📟 兩張卡時高度', h1, '→', f.height(), flush=True); A.ENG.perf.gpus = []   # V0.9.12
        f.close()
    step('效能浮窗', pfl)
    def hot():                                                                  # V0.9.07 真的熱更新 3 次：不能當掉、舊的要收掉
        import zipfile, json, faulthandler as fh; fh.dump_traceback_later(400, exit=True)
        nonlocal w; H = {'w': w, 'A': A}; w = None
        for n in range(3):
            M = H['A']; z = M.upd_cloud_dir() / f'SC_V9.9.{n:02d}.zip'
            with zipfile.ZipFile(z, 'w') as zf:
                for p in (KIT / 'app').iterdir():
                    if p.is_file(): zf.writestr('app/' + p.name, p.read_bytes())
                zf.writestr('manifest.json', json.dumps({'version': f'9.9.{n:02d}', 'requires_launcher': 1}))
            import cProfile, pstats, io; pr = cProfile.Profile()
            t = time.time(); pk = M.load_pkg(z); t1 = time.time(); pr.enable(); r = M.hot_update(H['w'], pk); pr.disable(); print(f'  ⚡ 熱更新 {n + 1}：{r}　檢查 {t1 - t:.1f} 秒、換 {time.time() - t1:.1f} 秒', flush=True)
            so = io.StringIO(); q_ = pstats.Stats(pr, stream=so); q_.sort_stats('cumulative').print_stats(32); q_.sort_stats('tottime').print_stats(14); print(so.getvalue()[-7500:] if n != 1 else '', flush=True)
            if time.time() - t1 > 8: raise RuntimeError(f'熱更新花了 {time.time() - t1:.1f} 秒（超過 8 秒不發版）')
            if not r: raise RuntimeError('熱更新沒成功：' + (root / 'LOG' / 'update_log.txt').read_text(encoding='utf-8')[-1500:])
            if list((root / 'UPDATE').glob('*.zip')): raise RuntimeError('更新包留在 UPDATE 最外層：下次開機外殼會跳視窗')
            H['w'] = qa._vs_main; H['A'] = sys.modules[type(H['w']).__module__]; w_ = None; pump(6.0)
            from PySide6.QtCore import QCoreApplication, QEvent; t_ = time.time(); QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete); pump(0.5); print(f'     收舊畫面 {time.time() - t_ - 0.5:.1f} 秒', flush=True)   # processEvents 不會做 deleteLater（真的程式的事件迴圈會）
            import gc; from collections import Counter; aw = qa.allWidgets(); tl = [x for x in qa.topLevelWidgets()]
            print(f'  🧹 第 {n + 1} 次後：畫面元件 {len(aw)} 個、最外層 {len(tl)} 個', Counter(type(x).__module__ + '.' + type(x).__name__ for x in tl).most_common(12), flush=True)
            old = [x for x in gc.get_objects() if type(x).__name__ == 'Main' and x is not H['w']]
            for x in old[:2]:
                rs = [r for r in gc.get_referrers(x) if r is not old and type(r).__name__ not in ('frame', 'list_iterator')]
                print('     舊的主視窗還在：被', Counter((type(r).__name__ + ':' + (getattr(r, '__qualname__', '') or (str(sorted(k for k in r if isinstance(k, str))[:6]) if isinstance(r, dict) else ''))[:80]) for r in rs).most_common(14), flush=True)
        def roots(x, dep=9):                                                     # V0.9.11 舊的主視窗是誰還抓著：一層一層往上找，找到模組、執行緒、活著的東西為止
            import gc, types
            seen = {id(x)}; layer = [x]; par = {}; out = []; me_ = sys._getframe(); nowm = {id(m.__dict__): n for n, m in list(sys.modules.items()) if isinstance(m, types.ModuleType)}
            def nm(o):
                if isinstance(o, dict): return 'dict{' + ','.join(str(k)[:18] for k in list(o)[:4]) + '}'
                return type(o).__name__ + ':' + str(getattr(o, '__qualname__', '') or getattr(o, 'name', '') or '')[:50]
            for _ in range(dep):
                nxt = []; ids = {id(o) for o in layer}
                for r in gc.get_referrers(*layer):
                    if id(r) in seen or r is layer or r is nxt or r is par or r is seen or isinstance(r, types.FrameType) and r.f_code.co_filename.endswith('ui_smoke.py'): continue
                    seen.add(id(r)); kid = next((o for o in gc.get_referents(r) if id(o) in ids), None); par[id(r)] = (r, kid)
                    if id(r) in nowm or isinstance(r, types.FrameType) or type(r).__name__ in ('QApplication', 'Thread'):
                        p = []; c = r
                        while c is not None and len(p) < 12: p.append(('模組 ' + nowm[id(c)]) if id(c) in nowm else (f'執行中 {c.f_code.co_name}' if isinstance(c, types.FrameType) else nm(c))); c = (par.get(id(c)) or (0, None))[1]
                        out.append(' → '.join(p)); continue
                    nxt.append(r)
                if not nxt or len(nxt) > 60000: break
                layer = nxt
            return out
        pump(16.0)
        import gc; gc.collect(); old = [x for x in gc.get_objects() if type(x).__name__ == 'Main' and x is not H['w']]; print('  🧷 每一個還抓著幾樣東西', [len(x.__dict__) for x in old], '；全部 Python 物件', len(gc.get_objects()), flush=True); print(f'  🧷 舊的主視窗還在 {len(old)} 個', flush=True)
        for x in old[:1]:
            for ln in roots(x)[:25]: print('     ', ln[:300], flush=True)
        print((root / 'LOG' / 'update_log.txt').read_text(encoding='utf-8')[-3500:], flush=True); A.ENG = H['A'].ENG; w = H['w']
    def mem():                                                                  # V0.9.12 記憶體比上一版多 20% 就不發（基準在 tools/mem_base.json；確定是合理的才改基準）
        import vs_brain2, json; mb = vs_brain2.main_mb(); f = Path(__file__).with_name('mem_base.json'); b = json.loads(f.read_text())['mb'] if f.exists() else 0; print(f'  🧮 主程式 {mb} MB（基準 {b} MB）', flush=True)
        if os.name == 'nt' and not mb: raise RuntimeError('量不到主程式的記憶體')
        if b and mb > b * 1.2: raise RuntimeError(f'記憶體 {mb} MB，比基準 {b} MB 多 20% 以上')
    step('記憶體', mem)
    step('⚡ 熱更新 3 次', hot)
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
