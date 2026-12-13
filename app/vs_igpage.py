"""📥 IG 整理：電腦版畫面（V0.7.40）. 做事都在 vs_ig（手機同一套）."""
import os
import threading

from PySide6.QtCore import Qt, QTimer, QSize, Signal, QUrl
from PySide6.QtGui import QPixmap, QIcon, QImage, QDesktopServices, QColor, QPainter, QFont
from PySide6.QtWidgets import (QDialog, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QLineEdit, QListWidget, QListWidgetItem, QCheckBox, QMenu,
                               QFrame, QListView, QMessageBox, QInputDialog, QProgressBar, QComboBox, QAbstractItemView)

import vs_ig as IG


def _fb(b):
    b = float(b or 0)
    for u in ('B', 'KB', 'MB', 'GB', 'TB'):
        if b < 1024 or u == 'TB': return (f'{b:.0f} {u}' if u == 'B' else f'{b:.1f} {u}')
        b /= 1024


class IgPage(QWidget):
    thumb = Signal(str, object)
    accs = Signal(object)
    drvs = Signal(object)

    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng; self._sig = None; self._asig = None; self.rows = []; self.pix = {}; self._cur = None
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        t = QLabel('📥 IG 整理'); t.setStyleSheet('font-size:20px;font-weight:700;color:#ff7eb6'); v.addWidget(t)
        n = QLabel('把各顆硬碟裡 IG 下載的照片、影片（YTDown、RPOSTY 的檔名）收進同一個資料夾：每個帳號一個資料夾、裡面再分年份；'
                   '檔名改成「2026-11-21 19.15.07 帳號 代碼 06.jpg」。直接移動，每一筆都有紀錄、可以一鍵復原；一模一樣的重複檔放進「_重複」，不會刪。')
        n.setWordWrap(True); v.addWidget(n)
        self.setf = QFrame(); self.setf.setObjectName('igset'); self.setf.setStyleSheet('QFrame#igset{border:1px solid rgba(127,127,127,.35);border-radius:10px}'); v.addWidget(self.setf)
        sv = QVBoxLayout(self.setf); sv.setContentsMargins(10, 8, 10, 8)
        r = QHBoxLayout(); r.addWidget(QLabel('① 收到哪：')); self.dest = QLineEdit(); self.dest.setPlaceholderText('例如 N:\\IG'); r.addWidget(self.dest, 1)
        b = QPushButton('選…'); b.clicked.connect(self._pick); r.addWidget(b)
        b = QPushButton('存'); b.clicked.connect(self._save); r.addWidget(b); sv.addLayout(r)
        self.drv = QHBoxLayout(); self.drv.addWidget(QLabel('② 要掃哪幾顆：')); self.cbs = []; sv.addLayout(self.drv)
        r = QHBoxLayout(); r.addWidget(QLabel('③ 要找什麼：')); self.kcb = {}
        for k, t in (('ig', '📥 IG 下載'), ('rec', '📱 螢幕錄影'), ('shot', '📸 螢幕截圖')):
            c = QCheckBox(t); c.setChecked(k in (IG.state(self.E).get('kinds') or [])); r.addWidget(c); self.kcb[k] = c
        self.c_skip = QCheckBox('排除已分類'); self.c_skip.setToolTip('目的地裡已經整理好的不再掃；取消＝再掃一次、重新提出來'); self.c_skip.setChecked(IG.state(self.E).get('skip_done', True) is not False); r.insertWidget(r.count() - 0, self.c_skip)
        c.setToolTip('螢幕錄影＝檔名有 screen record、recorder、RPReplay、錄屏…的影片；螢幕截圖＝檔名有 screenshot、截圖…的圖片'); r.addStretch(1); sv.addLayout(r)
        r = QHBoxLayout(); self.b_scan = QPushButton('🔍 ④ 掃描（先看會怎麼搬，還不會動）'); self.b_scan.clicked.connect(self._scan); r.addWidget(self.b_scan)
        self.b_run = QPushButton('📥 開始整理（直接移動）'); self.b_run.clicked.connect(self._run); self.b_run.setEnabled(False); r.addWidget(self.b_run)
        self.b_dup = QPushButton('🔍 看重複的（左右對比）'); self.b_dup.clicked.connect(self._dups); self.b_dup.setEnabled(False); r.addWidget(self.b_dup)
        self.b_undo = QPushButton('↩ 復原上一次'); self.b_undo.clicked.connect(self._undo); r.addWidget(self.b_undo)
        self.b_stop = QPushButton('⏹ 停'); self.b_stop.clicked.connect(lambda: IG.stop(self.E)); r.addWidget(self.b_stop); r.addStretch(1); sv.addLayout(r)
        self.pg = QProgressBar(); self.pg.setVisible(False); sv.addWidget(self.pg)
        self.msg = QLabel(''); self.msg.setWordWrap(True); self.msg.setTextInteractionFlags(Qt.TextSelectableByMouse); sv.addWidget(self.msg)
        # 小卡
        r = QHBoxLayout(); r.addWidget(QLabel('等級：')); self.lvf = QComboBox(); self.lvf.currentIndexChanged.connect(self._draw); r.addWidget(self.lvf)
        self.q = QLineEdit(); self.q.setPlaceholderText('🔍 找帳號'); self.q.textChanged.connect(self._draw); r.addWidget(self.q, 1)
        self.c_img = QCheckBox('🖼 圖片'); self.c_img.setChecked(True); self.c_vid = QCheckBox('🎞 影片'); self.c_vid.setChecked(True)
        for c in (self.c_img, self.c_vid): c.toggled.connect(self._draw); r.addWidget(c)
        b = QPushButton('🔄'); b.setToolTip('重新讀目的地'); b.clicked.connect(lambda: self._load(True)); r.addWidget(b); v.addLayout(r)
        self.info = QLabel(''); self.info.setStyleSheet('color:#8a96a8'); v.addWidget(self.info)
        self.lst = QListWidget(); self.lst.setViewMode(QListView.IconMode); self.lst.setResizeMode(QListView.Adjust); self.lst.setMovement(QListView.Static)
        self.lst.setIconSize(QSize(150, 200)); self.lst.setGridSize(QSize(170, 270)); self.lst.setWordWrap(True); self.lst.setSpacing(6); self.lst.setSelectionMode(QAbstractItemView.SingleSelection)
        self.lst.setContextMenuPolicy(Qt.CustomContextMenu); self.lst.customContextMenuRequested.connect(self._menu); self.lst.itemDoubleClicked.connect(self._open)
        self.lst.setToolTip('雙擊：打開這個帳號的資料夾；右鍵：分級（S、A…）'); v.addWidget(self.lst, 1)
        self.thumb.connect(self._got); self.accs.connect(self._load_got); self.drvs.connect(self._drives_got)
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1200)
        self._drives(); self.refresh(True)

    # ---------------------------------------------------------------- 設定
    def _drives(self):
        """V0.7.51 讀硬碟清單在背景做（睡著的硬碟、網路磁碟會卡）."""
        S = IG.state(self.E); self.dest.setText(S['dest'] or '')
        threading.Thread(target=lambda: self.drvs.emit(IG.drives(self.E)), daemon=True).start()

    def _drives_got(self, L):
        on = set(IG.state(self.E)['roots'])
        for c in self.cbs: c.setParent(None)
        self.cbs = []
        for d in L:
            c = QCheckBox(d['p'] + (' ' + d['label'] if d['label'] else '')); c.setProperty('p', d['p']); c.setChecked(d['p'] in on)
            if d['note']: c.setToolTip(d['note'])
            self.drv.addWidget(c); self.cbs.append(c)
        self.drv.addStretch(1)

    def _pick(self):
        p = QFileDialog.getExistingDirectory(self, '收到哪個資料夾', self.dest.text() or '')
        if p: self.dest.setText(os.path.normpath(p)); self._save()

    def _save(self):
        r = IG.setup(self.E, self.dest.text(), [c.property('p') for c in self.cbs if c.isChecked()], [k for k, c in self.kcb.items() if c.isChecked()], self.c_skip.isChecked())
        if not r.get('ok'): QMessageBox.warning(self, 'IG 整理', r.get('message', ''))
        else: self._load(True)
        return r.get('ok')

    def _scan(self):
        if not self._save(): return
        r = IG.scan(self.E)
        if not r.get('ok'): QMessageBox.information(self, 'IG 整理', r.get('message', ''))

    def _run(self):
        if QMessageBox.question(self, 'IG 整理', '開始整理：把掃到的檔直接移動到目的地（每個帳號一個資料夾、分年份、改檔名）。\n每一筆都有紀錄，可以按「↩ 復原上一次」全部搬回去。\n\n要開始嗎？') != QMessageBox.Yes: return
        r = IG.run(self.E)
        if not r.get('ok'): QMessageBox.information(self, 'IG 整理', r.get('message', ''))

    def _undo(self):
        if QMessageBox.question(self, 'IG 整理', '把上一次整理的檔全部搬回原本的位置？') != QMessageBox.Yes: return
        r = IG.undo(self.E)
        if not r.get('ok'): QMessageBox.information(self, 'IG 整理', r.get('message', ''))

    def _dups(self):
        """V0.7.44 左＝留下、右＝放進 _重複；看路徑就知道是不是自己複製的備份."""
        n = IG.dup_list(self.E, 0, 1).get('n', 0)
        if not n: return QMessageBox.information(self, 'IG 整理', '沒有重複的')
        d = QDialog(self); d.setWindowTitle('重複的：左邊留下、右邊放進 _重複'); d.resize(1200, 760); v = QVBoxLayout(d)
        t = QLabel(); t.setStyleSheet('font-weight:700'); v.addWidget(t); h = QHBoxLayout(); v.addLayout(h, 1); P = []
        for lab, col in (('✔ 留下（搬進帳號資料夾）', '#45d483'), ('↪ 放進 _重複', '#ffc94d')):
            w = QVBoxLayout(); a = QLabel(lab); a.setStyleSheet(f'background:{col};color:#111;font-weight:700;padding:4px 8px'); w.addWidget(a)
            im = QLabel(); im.setAlignment(Qt.AlignCenter); im.setMinimumSize(300, 300); im.setStyleSheet('background:#07090d'); w.addWidget(im, 1)
            pt = QLabel(); pt.setWordWrap(True); pt.setTextInteractionFlags(Qt.TextSelectableByMouse); w.addWidget(pt); h.addLayout(w, 1); P.append((im, pt))
        v.addWidget(QLabel('搬之前還會再比一次內容，真的不一樣就兩個都留。'))
        r = QHBoxLayout(); r.addStretch(1); st = {'k': 0}
        def show():
            x = (IG.dup_list(self.E, st['k'], 1).get('rows') or [None])[0]
            if not x: return
            da, db = os.path.dirname(x['keep'] or ''), os.path.dirname(x['dup'])
            t.setText(f"重複 {st['k'] + 1:,}／{n:,}　{'同一個資料夾' if da == db else '不同資料夾'}・{'大小一樣' if x['z'] == x['kz'] else '大小不同'}")
            for (im, pt), f, z in ((P[0], x['keep'], x['kz']), (P[1], x['dup'], x['z'])):
                pm = QPixmap(f) if f and not x['v'] else QPixmap()
                im.setPixmap(pm.scaled(im.width(), im.height(), Qt.KeepAspectRatio, Qt.SmoothTransformation) if not pm.isNull() else QPixmap()); im.setText('' if not pm.isNull() else ('🎞 影片' if x['v'] else '（看不到）'))
                pt.setText(f"{f or '（找不到）'}\n{_fb(z)}")
        for txt, dn in (('⏪', -10), ('◀ 上一組', -1), ('下一組 ▶', 1), ('⏩', 10)):
            b = QPushButton(txt); b.clicked.connect(lambda _=False, dn=dn: (st.__setitem__('k', max(0, min(n - 1, st['k'] + dn))), show())); r.addWidget(b)
        r.addStretch(1); v.addLayout(r); d.show(); QTimer.singleShot(50, show)

    # ---------------------------------------------------------------- 狀態
    def refresh(self, force=False):
        if not self.isVisible() and not force: return
        S = IG.state(self.E); J = S['job']
        sig = str((J['run'], J['stage'], J['msg'], J['done'], J['found'], S['has_plan'], J['can_undo']))
        if sig == self._sig and not force: return
        was = self._sig; self._sig = sig
        self.b_scan.setEnabled(not J['run']); self.b_stop.setVisible(J['run']); self.b_undo.setEnabled(J['can_undo'] and not J['run'])
        self.pg.setVisible(J['run'] and J['stage'] != 'scan')
        if J['run'] and J['total']: self.pg.setMaximum(J['total']); self.pg.setValue(J['done'])
        if J['run']:
            self.msg.setText(f"🔍 掃描中：看過 {J['done']:,} 個檔、找到 {J['found']:,} 個要整理的檔　{J['cur']}" if J['stage'] == 'scan' else f"{'↩ 復原中' if J['stage'] == 'undo' else '📥 整理中'} {J['done']:,}／{J['total']:,}　{J['cur']}")
        elif S['has_plan']:
            p = IG.plan_view(self.E)['plan']
            self.msg.setText(f"🔍 掃完了：{p['n_acc']:,} 個帳號・要整理 {p['n_mv']:,} 個檔（{_fb(p['b_mv'])}）・重複 {p['n_dup']:,} 個（同一篇同一張、大小一樣；放進 _重複，不刪）・已經放好 {p['stay']:,} 個\n"
                             + '從哪裡來：' + '・'.join(f'{k} {v:,} 個' for k, v in p['srcd'].items()) + '\n'
                             + '\n'.join(f'{a}\n　→ {b}' for a, b in p['sample'][:3]))
        else:
            self.msg.setText(J['msg'] + ('\n' + '\n'.join(J['res']['errs'][:5]) if J.get('res') and J['res'].get('errs') else ''))
        self.b_run.setEnabled(S['has_plan'] and not J['run']); self.b_dup.setEnabled(S['has_plan'] and not J['run'])
        if was is not None and not J['run'] and J['stage'] == 'done': self._load(True)
        elif force: self._load(False)

    # ---------------------------------------------------------------- 小卡
    def _load(self, force):
        """V0.7.51 讀帳號（要掃整個目的地資料夾）在背景做，不卡畫面."""
        if getattr(self, '_ld', False): return
        self._ld = True
        def job():
            try: R = IG.accounts(self.E, force)
            except Exception: R = None
            self.accs.emit(R)
        threading.Thread(target=job, daemon=True).start()

    def _load_got(self, R):
        self._ld = False
        if not R: return
        self.rows = R['rows']; self.lv = R['levels']
        cur = self.lvf.currentData(); self.lvf.blockSignals(True); self.lvf.clear(); self.lvf.addItem('全部', 'all')
        for x in self.lv: self.lvf.addItem(f"{x['k']} {x['name']}", x['k'])
        self.lvf.addItem('未分級', 'none'); i = self.lvf.findData(cur); self.lvf.setCurrentIndex(max(0, i)); self.lvf.blockSignals(False)
        self._draw()

    def _draw(self):
        f = self.lvf.currentData() or 'all'; q = self.q.text().strip().lower(); im, vd = self.c_img.isChecked(), self.c_vid.isChecked()
        order = [x['k'] for x in getattr(self, 'lv', [])]
        L = [a for a in self.rows if (f == 'all' or (a['g'] or 'none') == f) and (not q or q in a['u'].lower()) and ((im and a['img']) or (vd and a['vid']))]
        L.sort(key=lambda a: (order.index(a['g']) if a['g'] in order else 99, -(a['img'] + a['vid'])))
        self.lst.clear(); col = {x['k']: x['color'] for x in getattr(self, 'lv', [])}; self._items = {}
        for a in L:
            y = sorted(a['years']); yr = (y[0] if y[0] == y[-1] else f'{y[0]}–{y[-1]}') if y else ''
            it = QListWidgetItem(f"{('［' + a['g'] + '］') if a['g'] else ''}{a['u']}\n🖼 {a['img']:,}" + (f" · 🎞 {a['vid']:,}" if a['vid'] else '') + f" · {_fb(a['b'])}\n{yr}")
            it.setData(Qt.UserRole, a['u']); it.setTextAlignment(Qt.AlignHCenter | Qt.AlignTop)
            if a['g'] in col: it.setForeground(QColor(col[a['g']]))
            pm = self.pix.get(a['cover'])
            it.setIcon(QIcon(pm) if pm else self._ph(a['u'], col.get(a['g'])))
            if a['cover']: self._items.setdefault(a['cover'], []).append(it)
            if a['cover'] and a['cover'] not in self.pix: self._want(a['cover'])
            self.lst.addItem(it)
        t = [sum(a[k] for a in self.rows) for k in ('img', 'vid', 'b')]
        self.info.setText(f"{len(self.rows):,} 個帳號・🖼 {t[0]:,}・🎞 {t[1]:,}・{_fb(t[2])}　（顯示 {len(L):,} 個）")

    def _ph(self, u, c):
        k = ((u.lstrip('_.') or '?')[:1].upper(), c); C = self.__dict__.setdefault('_phc', {})
        if k not in C: C[k] = self._ph0(u, c)
        return C[k]

    def _ph0(self, u, c):
        pm = QPixmap(150, 200); pm.fill(QColor('#1d2430')); p = QPainter(pm); p.setPen(QColor(c or '#5a6475')); f = QFont(); f.setPointSize(40); f.setBold(True); p.setFont(f)
        p.drawText(pm.rect(), Qt.AlignCenter, (u.lstrip('_.') or '?')[:1].upper()); p.end(); return QIcon(pm)

    def _want(self, rel):
        """V0.7.53 封面縮圖：排隊、最多 2 條線做（原本一張一條線，上千個帳號會把電腦塞爆）；只解小尺寸."""
        self.pix[rel] = None
        q = self.__dict__.setdefault('_tq', [])
        q.append(rel)
        if self.__dict__.get('_tw', 0) >= 2: return
        self._tw = self.__dict__.get('_tw', 0) + 1
        def worker():
            from PySide6.QtGui import QImageReader
            from PySide6.QtCore import QSize
            try:
                while True:
                    try: r = q.pop(0)
                    except IndexError: return
                    p = IG.file_path(self.E, r); img = QImage()
                    if p:
                        rd = QImageReader(p); rd.setAutoTransform(True); sz = rd.size()
                        if sz.isValid() and sz.width() > 0:
                            k = max(150 / sz.width(), 200 / sz.height()); rd.setScaledSize(QSize(max(1, int(sz.width() * k)), max(1, int(sz.height() * k))))
                        img = rd.read()
                    if not img.isNull():
                        x, y = max(0, (img.width() - 150) // 2), max(0, (img.height() - 200) // 2); img = img.copy(x, y, 150, 200)
                    self.thumb.emit(r, img)
            finally:
                self._tw -= 1
        threading.Thread(target=worker, daemon=True).start()

    def _got(self, rel, img):
        if img is None or img.isNull(): return
        pm = QPixmap.fromImage(img); self.pix[rel] = pm
        for it in self.__dict__.get('_items', {}).get(rel, []):                 # V0.7.53 直接找到那張卡（原本每張縮圖都把全部卡片掃一遍，上千個帳號會卡死）
            try: it.setIcon(QIcon(pm))
            except RuntimeError: pass

    def _open(self, it): IG.open_folder(self.E, it.data(Qt.UserRole))

    def _menu(self, pos):
        it = self.lst.itemAt(pos)
        if not it: return
        u = it.data(Qt.UserRole); m = QMenu(self)
        for x in self.lv: m.addAction(f"{x['k']}　{x['name']}", lambda k=x['k']: (IG.set_level(self.E, u, k), self._load(False)))
        m.addAction('－　未分級', lambda: (IG.set_level(self.E, u, ''), self._load(False))); m.addSeparator()
        m.addAction('✏ 改等級名稱…', self._rename); m.addAction('📂 打開資料夾', lambda: IG.open_folder(self.E, u))
        m.exec(self.lst.viewport().mapToGlobal(pos))

    def _rename(self):
        for x in self.lv:
            t, ok = QInputDialog.getText(self, '等級名稱', f"{x['k']} 級叫什麼？（例如 S＝家人朋友）", text=x['name'])
            if not ok: break
            if t.strip(): IG.set_level_name(self.E, x['k'], t.strip())
        self._load(False)
