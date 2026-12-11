"""🖼 JPG 圖片快速分類：電腦版畫面（V0.6.71）。資料、搬檔都在 fc_jpg（手機同一套）.

中間一張大圖、左右各兩張越來越小越淡（Cover Flow，滑動有動畫）；右邊分類按鈕（數字鍵 1～9、0）。
按分類只「記下來」→ 馬上跳下一張；← 回上一張（看得到剛剛選了哪一類，要改就再按別的分類）；→ 不改往前。
「▶ 開始移動」才一次搬。後面 20 張先在背景解碼好，按再快也不會等。
"""
import os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import Qt, QObject, Signal, QTimer, QRectF, QVariantAnimation, QEasingCurve, QSize, QEvent
from PySide6.QtGui import QPainter, QColor, QImage, QImageReader, QFont, QPainterPath, QPen
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox, QScrollArea, QFrame, QDialog, QListWidget, QListWidgetItem, QMenu,
                               QInputDialog, QMessageBox, QSizePolicy, QApplication, QSplitter, QGridLayout)


def fce(win):
    """整理（FileCompare）的引擎；還沒開就先開."""
    try:
        if getattr(win, 'fcp', None) is not None: win.fcp.ensure()
    except Exception: pass
    F = sys.modules.get('fc_app'); return getattr(F, 'ENG', None) if F else None


class _Bridge(QObject):
    done = Signal(object, object)                                              # (fid, QImage or None)
    call = Signal(object)


def fcore_lp(p):
    try:
        import fc_fcore
        return fc_fcore.lp(p)
    except Exception: return p


class Flow(QWidget):
    """Cover Flow：pos 是浮點數（動畫時在兩張之間），中間＝pos，左右各兩張."""
    clicked = Signal(int)
    zoom = Signal()                                                              # V0.7.07 中間那張點兩下＝全螢幕看

    def __init__(self, page):
        super().__init__(); self.page = page; self.pos = 0.0; self.setMinimumSize(300, 240); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.an = QVariantAnimation(self); self.an.setDuration(230); self.an.setEasingCurve(QEasingCurve.OutCubic); self.an.valueChanged.connect(self._set)
        self.setCursor(Qt.PointingHandCursor); self._sx = None

    def _set(self, v): self.pos = float(v); self.update()

    def go(self, i, anim=True):
        self.an.stop()
        if anim and abs(i - self.pos) <= 3: self.an.setStartValue(float(self.pos)); self.an.setEndValue(float(i)); self.an.start()
        else: self.pos = float(i); self.update()

    def _rect_for(self, o):
        W, H = self.width(), self.height(); cw = W * 0.58; ch = H * 0.92
        a = abs(o); s = 1.0 - 0.3 * min(a, 1) - 0.2 * max(0.0, min(a - 1, 1)) - 0.1 * max(0.0, a - 2)
        dx = (0.56 * min(a, 1) + 0.36 * max(0.0, min(a - 1, 1)) + 0.3 * max(0.0, a - 2)) * cw * (1 if o > 0 else -1)
        w, h = cw * s, ch * s; return QRectF(W / 2 + dx - w / 2, H / 2 - h / 2, w, h), max(0.0, 1.0 - 0.45 * min(a, 1) - 0.29 * max(0.0, min(a - 1, 1)) - 0.26 * max(0.0, a - 2))

    def paintEvent(self, e):
        p = QPainter(self); p.setRenderHint(QPainter.SmoothPixmapTransform); p.setRenderHint(QPainter.Antialiasing)
        bgp = QPainterPath(); bgp.addRoundedRect(QRectF(self.rect()), 14, 14); p.fillPath(bgp, QColor('#0b0e13'))
        P = self.page; ids = P.ids
        if not ids:
            p.setPen(QColor('#8a94a3')); f = p.font(); f.setPixelSize(15); p.setFont(f)
            p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap, P.empty_msg); p.end(); return
        c = int(round(self.pos)); order = sorted(range(c - 3, c + 4), key=lambda k: -abs(k - self.pos))   # 遠的先畫（壓在下面）
        for k in order:
            if not (0 <= k < len(ids)): continue
            o = k - self.pos
            if abs(o) > 2.9: continue
            r, op = self._rect_for(o)
            if op <= 0.01: continue
            img = P.img.get(ids[k]); p.setOpacity(op)
            if img is not None and not img.isNull():
                iw, ih = img.width(), img.height(); sc = min(r.width() / iw, r.height() / ih); w, h = iw * sc, ih * sc
                t = QRectF(r.center().x() - w / 2, r.center().y() - h / 2, w, h)
                if abs(o) > 0.5: p.fillRect(t.adjusted(4, 8, 4, 8), QColor(0, 0, 0, 120))
                p.drawImage(t, img)
                if abs(o) > 0.05: p.fillRect(t, QColor(0, 0, 0, int(min(1.0, abs(o)) * 60)))
            else:
                t = r.adjusted(r.width() * 0.2, r.height() * 0.2, -r.width() * 0.2, -r.height() * 0.2); p.fillRect(t, QColor('#1a2029'))
                p.setPen(QColor('#6c7685')); p.drawText(t, Qt.AlignCenter, '讀取中…' if img is None else '看不了這張')
            ct = P.cat_of(ids[k])
            if ct:
                n, col = ct; f = p.font(); f.setBold(True); f.setPixelSize(15 if abs(o) < 0.5 else 20); p.setFont(f)
                fm = p.fontMetrics(); tw = fm.horizontalAdvance(n) + 26; th = fm.height() + 10
                br = QRectF(r.center().x() - tw / 2, r.top() + 8, tw, th); pp = QPainterPath(); pp.addRoundedRect(br, th / 2, th / 2)
                p.fillPath(pp, QColor(col)); p.setPen(QColor('#ffffff')); p.drawText(br, Qt.AlignCenter, n)
        p.end()

    def mousePressEvent(self, e): self._sx = e.position().x()

    def mouseReleaseEvent(self, e):
        x = e.position().x(); sx = self._sx; self._sx = None
        if sx is not None and abs(x - sx) > 60: self.clicked.emit(1 if x < sx else -1); return
        W = self.width()
        if x < W * 0.25: self.clicked.emit(-1)
        elif x > W * 0.75: self.clicked.emit(1)

    def mouseDoubleClickEvent(self, e):
        W = self.width(); x = e.position().x()
        if W * 0.25 <= x <= W * 0.75: self.zoom.emit()

    def wheelEvent(self, e):
        d = e.angleDelta().y() or e.angleDelta().x()
        if d: self.clicked.emit(-1 if d > 0 else 1)


class JpgPage(QWidget):
    def __init__(self, win):
        super().__init__(); self.win = win; self.E = None; self.ids = []; self.i = 0; self.it = {}; self.img = {}; self.cats = []; self.gen = -1
        self.pend = 0; self.mv = {}; self.mv_was = False; self.empty_msg = '選好資料夾，按「▶ 開始篩選」'; self.loading = False
        self.pool = ThreadPoolExecutor(4); self.want = set(); self.br = _Bridge(); self.br.done.connect(self._got); self.br.call.connect(lambda f: f())
        self.setFocusPolicy(Qt.StrongFocus)
        v = QVBoxLayout(self); v.setContentsMargins(6, 4, 6, 4); v.setSpacing(0)            # V0.6.74 圖片上到下整個滿；右邊一欄放選單＋分類；中間可以拖
        self.sp = QSplitter(Qt.Horizontal); self.sp.setChildrenCollapsible(False); self.sp.setHandleWidth(10); v.addWidget(self.sp, 1)
        self.flow = Flow(self); self.sp.addWidget(self.flow)
        self.b_prev = QPushButton('◀', self.flow); self.b_next = QPushButton('▶', self.flow); self.info = QLabel('', self.flow); self.info.setAlignment(Qt.AlignCenter)
        for b in (self.b_prev, self.b_next):
            b.setFixedSize(58, 58); b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet('QPushButton{border-radius:29px;border:1px solid rgba(255,255,255,.28);background:rgba(10,12,16,.42);color:white;font-size:20px}QPushButton:hover{background:rgba(255,255,255,.22)}')
        self.info.setStyleSheet('QLabel{background:rgba(10,12,16,.5);color:white;border-radius:12px;padding:4px 12px;font-size:12.5px}'); self.info.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.flow.installEventFilter(self)
        side = QWidget(); sv = QVBoxLayout(side); sv.setContentsMargins(4, 0, 0, 0); sv.setSpacing(6); side.setMinimumWidth(180); self.sp.addWidget(side)
        self.b_dir = QPushButton('📁 選資料夾 ▾'); self.b_dir.setToolTip('一層一層往下選（包含所有子資料夾）')
        self.b_dir.setStyleSheet('QPushButton{text-align:left;padding:7px 12px;font-size:14px;font-weight:600}'); sv.addWidget(self.b_dir)
        top = QHBoxLayout(); sv.addLayout(top)
        self.flt = QComboBox(); [self.flt.addItem(a, b) for a, b in (('還沒分類的', 'todo'), ('全部', 'all'), ('分好、還沒搬的', 'wait'))]; top.addWidget(self.flt, 1)
        self.b_go = QPushButton('▶ 開始篩選'); self.b_go.setObjectName('pill'); top.addWidget(self.b_go)
        self.b_mv = QPushButton('▶ 開始移動'); self.b_mv.setToolTip('把分好的一次搬進各分類的資料夾（同一顆硬碟，瞬間完成；可以在隔離區復原）'); top.addWidget(self.b_mv)
        self.b_undo = QPushButton('↩ 復原這一批'); self.b_undo.setToolTip('把上一次「開始移動」那一批搬回原本的位置（變回分好、還沒搬）'); self.b_undo.hide(); top.addWidget(self.b_undo)   # V0.6.96
        self.b_st = QPushButton('📊'); self.b_st.setToolTip('這個資料夾：幾張、每類分了幾張、還剩幾張'); top.addWidget(self.b_st)
        self.b_undo.clicked.connect(self.undo_last); self.b_st.clicked.connect(self.stats)
        self.msg = QLabel(''); self.msg.setObjectName('muted'); sv.addWidget(self.msg)
        self.cw = QWidget(); self.cl = QGridLayout(self.cw); self.cl.setContentsMargins(0, 0, 0, 0); self.cl.setSpacing(6); sv.addWidget(self.cw, 1)
        self.cw.installEventFilter(self); self._ncol = 0
        ha = QHBoxLayout(); sv.addLayout(ha); self.b_add = QPushButton('＋ 新增分類'); self.b_mgr = QPushButton('⚙ 管理'); ha.addWidget(self.b_add); ha.addWidget(self.b_mgr)
        self.b_mgr.setToolTip('改名字、搬去哪、上下移、併到…、刪掉（也可以在分類上按右鍵；長按拖曳＝換順序）')
        self.lp = None; self.lp_t = QTimer(self); self.lp_t.setSingleShot(True); self.lp_t.setInterval(450); self.lp_t.timeout.connect(self._lp_go)
        self.sp.setStretchFactor(0, 1); self.sp.setStretchFactor(1, 0)
        QTimer.singleShot(0, lambda: self.sp.setSizes([max(300, self.width() - int(self._cfg().get('sw') or 300)), int(self._cfg().get('sw') or 300)]))
        self.sp.splitterMoved.connect(lambda *_a: (self._cfg(sw=int(self.sp.sizes()[1])), self._relayout()))
        self.b_dir.clicked.connect(self.pick); self.b_go.clicked.connect(self.start); self.b_mv.clicked.connect(self.move)
        self.b_prev.clicked.connect(lambda: self.step(-1)); self.b_next.clicked.connect(lambda: self.step(1)); self.b_add.clicked.connect(self.add_cat); self.b_mgr.clicked.connect(self._mgr_menu)
        self.flow.clicked.connect(self.step); self.flow.zoom.connect(self.zoom)
        self.tm = QTimer(self); self.tm.timeout.connect(self._tick); self.tm.start(1500)
        self.flt.currentIndexChanged.connect(lambda _i: self._cfg(fl=self.flt.currentData()))
        for w_ in self.findChildren(QPushButton) + [self.flt]: w_.setFocusPolicy(Qt.NoFocus)          # 數字鍵、方向鍵、空白鍵都給這頁（不要被按鈕吃掉）

    # ---- 設定（記在 SortCut 的設定：上次的資料夾、看到第幾張）
    def _c(self):
        try:
            import app as A_; return A_.ENG.cfg
        except Exception: return None

    def _cfg(self, **kw):
        c = self._c()
        if c is None: return {}
        d = dict(c.get('jpg_ui') or {})
        if kw: d.update(kw); c.set('jpg_ui', d)
        return d

    def _bg(self, fn, cb=None):
        def w():
            try: r = fn()
            except Exception as ex: r = ex
            if cb is not None: self.br.call.emit(lambda: cb(r) if not isinstance(r, Exception) else self.msg.setText(f'⚠ {r}'))
        threading.Thread(target=w, daemon=True).start()

    def refresh(self):
        """切到這頁."""
        self.E = fce(self.win)
        if self.E is None: self.msg.setText('🗂 整理還在準備，等幾秒…'); QTimer.singleShot(1500, self.refresh); return
        d = self._cfg(); self._dirt(d.get('folder') or '')
        i_ = self.flt.findData(d.get('fl') or 'todo'); self.flt.blockSignals(True); self.flt.setCurrentIndex(max(0, i_)); self.flt.blockSignals(False)
        self.load_cats(); self._pend()
        import fc_jpg as J
        s = J.state(self.E)
        if not self.ids and s['folder'] and s['folder'] == d.get('folder') and (s['count'] or s['run']):
            self.loading = s['run']
            if not s['run']: self.relist(keep=True)
        elif not self.ids and d.get('folder'): self.empty_msg = f'上次看到 {d["folder"]}\n按「▶ 開始篩選」接著看'; self.flow.update()
        self.setFocus()

    def _dirt(self, p):
        P = [x for x in str(p or '').replace('/', '\\').split('\\') if x]
        self.b_dir.setText(('📁 ' + '  ›  '.join(P) if P else '📁 選資料夾') + '   ▾'); self.b_dir.setToolTip(p or '選資料夾')

    def load_cats(self):
        if self.E is None: return
        self._bg(lambda: self.E.vc.cats(), self._cats)

    def _cats(self, C):
        self.cats = list(C or [])
        while self.cl.count():
            w = self.cl.takeAt(0).widget()
            if w: w.deleteLater()
        self._btn_l = []
        cur = (self.it.get(self.ids[self.i]) or {}).get('cat') if self.ids else 0
        for k, c in enumerate(self.cats):
            n = f"{(k + 1) % 10 if k < 10 else ' '}  {c['name']}" + (f"　{c.get('wait'):,}" if c.get('wait') else '')
            b = QPushButton(n); b.setCursor(Qt.PointingHandCursor); col = c.get('color') or '#888'
            on = c['id'] == cur
            b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding); b.setMinimumHeight(40)          # V0.6.74 按鈕撐滿右邊那欄（一類＝整欄一顆，兩類＝上下各一半…）
            b.setStyleSheet(f'QPushButton{{text-align:left;padding:8px 12px;font-size:17px;font-weight:700;border-radius:12px;border:1px solid rgba(127,140,160,.35);border-left:6px solid {col};'
                            f'background:{_rgba(col, .38) if on else "rgba(127,140,160,.08)"}}}QPushButton:hover{{background:{_rgba(col, .2)}}}')
            b.setFocusPolicy(Qt.NoFocus); b.clicked.connect(lambda _=False, cid=c['id']: self._click(cid)); b.setProperty('cid', c['id']); b.installEventFilter(self)
            b.setContextMenuPolicy(Qt.CustomContextMenu); b.customContextMenuRequested.connect(lambda _p, cid=c['id'], b=b: self._cat_menu(cid, b.mapToGlobal(_p))); self._btn_l.append(b)
        if not self.cats: l_ = QLabel('還沒有分類，按下面「＋ 新增分類」'); l_.setWordWrap(True); l_.setObjectName('muted'); self._btn_l.append(l_)
        self._ncol = 0; self._relayout()

    def _relayout(self):
        """右邊那欄：寬到放得下兩顆（每顆 ≥ 170）就變兩欄、三欄；高度平分."""
        L = getattr(self, '_btn_l', [])
        n = max(1, min(4, self.cw.width() // 170)) if len(L) > 1 else 1
        if n == self._ncol and self.cl.count() == len(L): return
        self._ncol = n
        for w in L: self.cl.removeWidget(w)
        for r in range(self.cl.rowCount()): self.cl.setRowStretch(r, 0)
        for k, w in enumerate(L): self.cl.addWidget(w, k // n, k % n)
        for r in range((len(L) + n - 1) // n): self.cl.setRowStretch(r, 1)
        for c in range(4): self.cl.setColumnStretch(c, 1 if c < n else 0)

    def _place(self):
        W, H = self.flow.width(), self.flow.height()
        self.b_prev.move(12, H - 70); self.b_next.move(W - 70, H - 70)
        self.info.setVisible(bool(self.info.text())); self.info.adjustSize(); self.info.setMaximumWidth(max(80, W - 180)); self.info.move((W - self.info.width()) // 2, H - 50); self.info.raise_(); self.b_prev.raise_(); self.b_next.raise_()

    # ---- V0.6.73 分類：長按拖曳換順序、右鍵／⚙ 管理（改名字、搬去哪、上下移、併到…、刪掉；跟 MP4 同一份）
    def _btns(self):
        return [w for w in getattr(self, '_btn_l', []) if isinstance(w, QPushButton)]

    def _click(self, cid):
        if self.lp is not None and self.lp.get('done'): return
        self.tag(cid)

    def eventFilter(self, o, e):
        try:
            t = e.type()
            if t == QEvent.Resize:
                if o is self.flow: self._place()
                elif o is self.cw: self._relayout()
                return False
            if t == QEvent.MouseButtonPress and e.button() == Qt.LeftButton and o.property('cid') is not None:
                self.lp = {'b': o, 'cid': int(o.property('cid')), 'drag': False, 'done': False, 'to': None, 'p0': e.globalPosition().toPoint()}; self.lp_t.start()
            elif t == QEvent.MouseMove and self.lp is not None and self.lp.get('b') is o:
                gp = e.globalPosition().toPoint()
                if not self.lp['drag']:
                    if (gp - self.lp['p0']).manhattanLength() > 10: self.lp_t.stop(); self.lp = None
                    return False
                w = QApplication.widgetAt(gp); to = None
                while w is not None and to is None:
                    if isinstance(w, QPushButton) and w.property('cid') is not None and w is not o: to = w
                    w = w.parentWidget()
                self.lp['to'] = to; self.win.msg(f"↕ 放開＝移到「{to.text().strip()}」的位置" if to is not None else '↕ 拖到想要的位置放開', 1500); return True
            elif t == QEvent.MouseButtonRelease and self.lp is not None and self.lp.get('b') is o:
                self.lp_t.stop()
                if self.lp['drag']:
                    self.lp['done'] = True; o.setDown(False); to = self.lp.get('to')
                    if to is not None: self._reorder(self.lp['cid'], int(to.property('cid')))
                    else: self.load_cats()
                    QTimer.singleShot(300, lambda: setattr(self, 'lp', None)); return True
                self.lp = None
        except Exception: pass
        return False

    def _lp_go(self):
        if self.lp is None: return
        self.lp['drag'] = True; b = self.lp['b']
        try: b.setStyleSheet(b.styleSheet() + 'QPushButton{border:2px dashed #ffffff}'); b.setCursor(Qt.ClosedHandCursor)
        except Exception: pass
        self.win.msg('↕ 拖到想要的位置放開（換分類順序）', 2000)

    def _reorder(self, cid, to):
        ids = [c['id'] for c in self.cats]
        if cid not in ids or to not in ids or cid == to: self.load_cats(); return
        ids.remove(cid); ids.insert([c['id'] for c in self.cats].index(to), cid)
        r = self.E.vc.cat_order(ids); self.win.msg(r.get('message', '✔ 順序改好了'), 2500); self.load_cats()

    def _mgr_menu(self):
        m = QMenu(self)
        for k, c in enumerate(self.cats):
            sm = m.addMenu(f"{(k + 1) % 10 if k < 10 else ' '}  {c['name']}"); self._fill_cat_menu(sm, c['id'])
        m.addSeparator(); m.addAction('＋ 新增分類', self.add_cat)
        m.exec(self.b_mgr.mapToGlobal(self.b_mgr.rect().topLeft()))

    def _cat_menu(self, cid, gp):
        m = QMenu(self); self._fill_cat_menu(m, cid); m.exec(gp)

    def _fill_cat_menu(self, m, cid):
        c = next((x for x in self.cats if x['id'] == cid), None)
        if c is None: return
        k = [x['id'] for x in self.cats].index(cid)
        m.addAction('✏ 改名字…', lambda: self._cat_do('ren', c)); m.addAction('🎨 換顏色…', lambda: self._cat_do('col', c)); m.addAction('📁 搬去哪…', lambda: self._cat_do('dest', c))
        a = m.addAction('↑ 上移', lambda: self._cat_do('up', c)); a.setEnabled(k > 0)
        a = m.addAction('↓ 下移', lambda: self._cat_do('dn', c)); a.setEnabled(k < len(self.cats) - 1)
        m.addAction('🔀 併到…', lambda: self._cat_do('merge', c)); m.addSeparator(); m.addAction('🗑 刪掉', lambda: self._cat_do('del', c))

    def _cat_do(self, a, c):
        V = self.E.vc; r = None
        if a == 'ren':
            n, ok = QInputDialog.getText(self, '✏ 改名字', '新的名字：', text=c['name'])
            if ok and str(n).strip(): r = V.cat_edit(c['id'], name=str(n).strip())
        elif a == 'dest':
            n, ok = QInputDialog.getText(self, '📁 搬去哪', '同一顆硬碟的資料夾（例如 G:\\照片\\風景）\n空的＝那顆硬碟的 \\FileCompare_分類\\分類名稱；填「不搬」＝只標記、留在原處：', text=c.get('dest') or '')
            if ok: r = V.cat_edit(c['id'], dest=str(n))
        elif a == 'col':                                                        # V0.6.75 🎨 換顏色
            from PySide6.QtWidgets import QColorDialog
            q = QColorDialog.getColor(QColor(c.get('color') or '#3b8eea'), self, f"🎨 「{c['name']}」的顏色")
            if q.isValid(): r = V.cat_edit(c['id'], color=q.name())
        elif a in ('up', 'dn'): r = V.cat_move(c['id'], -1 if a == 'up' else 1)
        elif a == 'merge':
            O = [x for x in self.cats if x['id'] != c['id']]
            if not O: return
            from PySide6.QtWidgets import QInputDialog as _QI
            n, ok = _QI.getItem(self, '🔀 併到…', f"把「{c['name']}」（還沒搬的 {c.get('wait') or 0:,} 個）併到：", [x['name'] for x in O], 0, False)
            if ok and n:
                t = next(x for x in O if x['name'] == n); r = V.cat_merge(c['id'], t['id'])
                for v in self.it.values():
                    if v.get('cat') == c['id'] and not v.get('moved'): v['cat'] = t['id']
        elif a == 'del':
            if QMessageBox.question(self, '🗑 刪掉分類', f"刪掉「{c['name']}」？還沒搬的 {c.get('wait') or 0:,} 個會變回沒分類。") != QMessageBox.Yes: return
            r = V.cat_del(c['id'])
            for v in self.it.values():
                if v.get('cat') == c['id'] and not v.get('moved'): v['cat'] = 0
        if r: self.win.msg(str(r.get('message') or ''), 3000)
        self.load_cats(); self.flow.update()

    def cat_of(self, fid):
        c = (self.it.get(fid) or {}).get('cat')
        if not c: return None
        for k, x in enumerate(self.cats):
            if x['id'] == c: return (f"{(k + 1) % 10 if k < 10 else ''} {x['name']}".strip(), x.get('color') or '#888')
        return None

    # ---- 選資料夾
    def pick(self):
        import fc_jpg as J
        d = QDialog(self); d.setWindowTitle('📁 選資料夾（一層一層往下選）'); d.resize(560, 620); v = QVBoxLayout(d)
        lab = QLabel(''); lab.setWordWrap(True); v.addWidget(lab); L = QListWidget(); v.addWidget(L, 1)
        h = QHBoxLayout(); v.addLayout(h); b_up = QPushButton('⬆ 上一層'); b_use = QPushButton('✔ 選這個資料夾'); b_use.setDefault(True); h.addWidget(b_up); h.addStretch(1); h.addWidget(b_use)
        st = {'p': '', 'up': ''}

        def show(p):
            r = J.dirs(p); L.clear()
            if not r.get('ok'): lab.setText('⚠ ' + str(r.get('message'))); r = J.dirs('')
            st['p'] = r['path']; st['up'] = r['up']; lab.setText(('📁 ' + r['path']) if r['path'] else '💽 選硬碟（雙擊打開）；🕘 最近用過的雙擊直接用')
            if not r['path']:                                                    # V0.6.96 🕘 最近用過的 10 個
                for rp in (self.E.cfg.get('jpg_recent') if self.E is not None else None) or []:
                    if os.path.isdir(rp): it = QListWidgetItem('🕘 ' + rp); it.setData(Qt.UserRole, rp); it.setData(Qt.UserRole + 1, 1); L.addItem(it)
            for d_ in r['dirs']:
                it = QListWidgetItem(('📁 ' if r['path'] else '💽 ') + d_['n']); it.setData(Qt.UserRole, d_['p']); L.addItem(it)
            b_up.setEnabled(bool(r['path'])); b_use.setEnabled(bool(r['path'])); b_use.setText(f'✔ 選這個（含 {len(r["dirs"])} 個子資料夾）' if r['path'] else '✔ 選這個資料夾')

        def dbl(it):
            if it.data(Qt.UserRole + 1): st['p'] = it.data(Qt.UserRole); d.accept()
            else: show(it.data(Qt.UserRole))
        L.itemDoubleClicked.connect(dbl); b_up.clicked.connect(lambda: show(st['up']))
        b_use.clicked.connect(d.accept)
        show(self._cfg().get('folder') or '')
        if d.exec() and st['p']:
            if self.E is not None:
                try: self.E.cfg.set('jpg_recent', [st['p']] + [x for x in (self.E.cfg.get('jpg_recent') or []) if x != st['p']][:9])
                except Exception: pass
            self._cfg(folder=st['p'], i=0); self._dirt(st['p']); self.start()

    def start(self):
        import fc_jpg as J
        f = self._cfg().get('folder') or ''
        if not f: return self.pick()
        if self.E is None: self.E = fce(self.win)
        if self.E is None: return
        r = J.load(self.E, f, self.flt.currentData() or 'todo')
        if not r.get('ok'): self.msg.setText('⚠ ' + str(r.get('message'))); return
        self._cfg(i=0); self.loading = True; self.ids = []; self.empty_msg = '讀圖片中…'; self.msg.setText('⏳ ' + r['message']); self.flow.update()

    def start_paths(self, paths, label='🧠 AI 找到的'):
        """V0.7.26 AI 找照片送來的幾張（不是整個資料夾）."""
        import fc_jpg as J
        if self.E is None: self.E = fce(self.win)
        if self.E is None: return {'ok': False, 'message': '整理（FileCompare）還沒準備好'}
        r = J.load_paths(self.E, paths, label)
        if r.get('ok'):
            f = J.state(self.E).get('folder') or ''                           # 「▶ 開始移動」看這個資料夾裡分好的（＝這幾張的共同上層）
            self._cfg(folder=f, i=0); self._dirt(f)
            self.loading = True; self.ids = []; self.empty_msg = '讀圖片中…'; self.msg.setText('⏳ ' + r['message']); self.flow.update()
        return r

    def relist(self, keep=False):
        import fc_jpg as J
        s = J.state(self.E, True); self.ids = list(s.get('ids') or []); self.gen = s['gen']; self.it = {}; self.img = {}; self.want = set()
        i0 = int(self._cfg().get('i') or 0) if keep else 0; self.i = i0 if 0 <= i0 < len(self.ids) else 0
        self.msg.setText(s.get('msg') or ''); self.empty_msg = '這個資料夾沒有圖片 🎉' if not self.ids else ''
        self.flow.go(self.i, False); self._need(); self._show()

    def _tick(self):
        if not self.isVisible() or self.E is None: return
        import fc_jpg as J
        if self.loading:
            s = J.state(self.E); self.msg.setText(('⏳ ' if s['run'] else '') + str(s['msg']))
            if not s['run']: self.loading = False; self.relist()
        t = getattr(self, '_pt', 0)
        if time.time() - t > (2 if self.mv.get('run') else 10): self._pt = time.time(); self._pend()

    def _pend(self):
        import fc_jpg as J
        f = self._cfg().get('folder') or ''
        self._bg(lambda: (len(J.pending(self.E, f)), {k: v for k, v in self.E.vc.mv.items() if k != 'err'}), self._pend_got)

    def zoom(self):
        """V0.7.07 全螢幕看原圖：滾輪放大縮小、拖著移動、雙擊回到整張、Esc／點右上 ✕ 關掉、← → 換張."""
        if not self.ids or self.E is None: return
        from PySide6.QtWidgets import QDialog, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
        from PySide6.QtGui import QImageReader, QPixmap, QPainter
        P = self

        class V(QGraphicsView):
            def __init__(s):
                super().__init__(); s.sc = QGraphicsScene(); s.setScene(s.sc); s.it = QGraphicsPixmapItem(); s.sc.addItem(s.it); s.it.setTransformationMode(Qt.SmoothTransformation)
                s.setDragMode(QGraphicsView.ScrollHandDrag); s.setRenderHint(QPainter.SmoothPixmapTransform); s.setStyleSheet('background:#000;border:0')
                s.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); s.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff); s.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)

            def load(s, fid):
                f = P.E.fc_file(int(fid)) or {}; r = QImageReader(fcore_lp(f.get('path') or '')); r.setAutoTransform(True); im = r.read()
                if im.isNull():
                    import fc_jpg as J
                    p_, _m = J.img_path(P.E, fid, 1600); r = QImageReader(p_ or ''); r.setAutoTransform(True); im = r.read()
                s.it.setPixmap(QPixmap.fromImage(im)); s.sc.setSceneRect(s.it.boundingRect()); s.fit(); d.setWindowTitle(f"🔍 {os.path.basename(f.get('path') or '')}（{im.width()}×{im.height()}）")

            def fit(s): s.resetTransform(); s.fitInView(s.it, Qt.KeepAspectRatio)
            def wheelEvent(s, e): f_ = 1.25 if e.angleDelta().y() > 0 else 0.8; s.scale(f_, f_)
            def mouseDoubleClickEvent(s, e): s.fit()
            def resizeEvent(s, e): super().resizeEvent(e); s.fit()

        d = QDialog(self); d.setWindowFlag(Qt.FramelessWindowHint, True); lay = QVBoxLayout(d); lay.setContentsMargins(0, 0, 0, 0); v = V(); lay.addWidget(v)
        x = QPushButton('✕', d); x.setStyleSheet('QPushButton{background:#000a;color:white;font-size:20px;border-radius:18px;min-width:36px;min-height:36px}'); x.clicked.connect(d.close)
        k = {'i': self.i}

        def kp(e):
            if e.key() == Qt.Key_Escape: return d.close()
            if e.key() in (Qt.Key_Left, Qt.Key_Right):
                k['i'] = max(0, min(len(P.ids) - 1, k['i'] + (1 if e.key() == Qt.Key_Right else -1))); v.load(P.ids[k['i']])
        d.keyPressEvent = kp; d.showFullScreen(); x.move(d.width() - 52, 14); x.raise_(); v.load(self.ids[self.i]); d.exec()
        if k['i'] != self.i: self.step(k['i'] - self.i)

    def undo_last(self):
        import fc_jpg as J
        if QMessageBox.question(self, '↩ 復原這一批', '把上一次「開始移動」那一批搬回原本的位置？（變回分好、還沒搬，可以重新分）') != QMessageBox.Yes: return
        r = J.undo_last(self.E); self.win.msg(r.get('message', ''), 6000); self.load_cats(); self.relist(keep=True); self._pt = 0

    def stats(self):
        import fc_jpg as J
        r = J.stats(self.E, self._cfg().get('folder') or ''); p = round(100 * r['done'] / r['tot']) if r['tot'] else 0
        t = [f"分好 {r['done']:,}／{r['tot']:,} 張（{p}%）・還剩 {r['left']:,} 張", '']
        t += [f"■ {c['name']}：{c['pend'] + c['moved']:,} 張" + (f"（還沒搬 {c['pend']:,}）" if c['pend'] else '') + (f"（已搬 {c['moved']:,}）" if c['moved'] else '') for c in r['cats']] or ['還沒分任何一張']
        QMessageBox.information(self, '📊 ' + (self._cfg().get('folder') or '全部'), '\n'.join(t))

    def _pend_got(self, r):
        n, mv = r; self.pend = n; self.mv = mv
        self.b_undo.setVisible(bool((self.E.cfg.get('jpg_last_move') or {}).get('ids')) and not mv.get('run'))
        if self.mv_was and not mv.get('run'): self.win.msg('🖼 ' + str(mv.get('msg') or '搬好了'), 6000); self.load_cats(); self.relist(keep=True)
        self.mv_was = bool(mv.get('run')); self._mvt()

    def _mvt(self):
        if self.mv.get('run'): self.b_mv.setText(f"🚚 搬檔中 {self.mv.get('ok', 0):,}／{self.mv.get('total', 0):,}"); return
        self.b_mv.setText('▶ 開始移動' + (f'（{self.pend:,}）' if self.pend else ''))
        self.b_mv.setStyleSheet('QPushButton{background:#2f9bff;color:white;font-weight:700;padding:6px 14px;border-radius:9px}' if self.pend else '')

    # ---- 圖片：後面 20 張先解碼
    def _need(self):
        if self.E is None or not self.ids: return
        lo, hi = max(0, self.i - 3), min(len(self.ids), self.i + 21)
        need = [x for x in self.ids[lo:hi + 40] if x not in self.it]
        if need: self._bg(lambda need=need[:200]: __import__('fc_jpg').items(self.E, need), self._items)
        for fid in self.ids[self.i:hi] + self.ids[lo:self.i]:
            if fid in self.img or fid in self.want: continue
            self.want.add(fid); self.pool.submit(self._load, fid, self.gen)
        if len(self.img) > 90:
            keep = set(self.ids[max(0, self.i - 6):self.i + 30])
            for k in [k for k in self.img if k not in keep]: self.img.pop(k, None)

    def _items(self, d):
        for k, v in (d or {}).items():
            o = self.it.get(int(k)) or {}; v = dict(v)
            if o.get('cat_local'): v['cat'] = o['cat']; v['cat_local'] = True
            self.it[int(k)] = v
        self.flow.update(); self._show()

    def _load(self, fid, gen):
        img = None
        try:
            import fc_jpg as J
            p, _ct = J.img_path(self.E, fid, 1600)
            if p:
                rd = QImageReader(p); rd.setAutoTransform(True); sz = rd.size()
                if sz.isValid() and (sz.width() > 2000 or sz.height() > 2000): rd.setScaledSize(sz.scaled(QSize(2000, 2000), Qt.KeepAspectRatio))
                im = rd.read(); img = im if not im.isNull() else QImage()
            else: img = QImage()
        except Exception: img = QImage()
        if gen == self.gen: self.br.done.emit(fid, img)

    def _got(self, fid, img):
        self.want.discard(fid); self.img[fid] = img
        if self.ids and fid in self.ids[max(0, self.i - 3):self.i + 4]: self.flow.update()

    # ---- 動作
    def _show(self):
        if not self.ids: self.info.setText(''); self._cats(self.cats); return
        it = self.it.get(self.ids[self.i]) or {}
        self.info.setText(f"<b>{self.i + 1:,}</b> / {len(self.ids):,}　{it.get('name', '')}　<span style='color:#8a94a3'>{_fb(it.get('size', 0))}{('・%d×%d' % (it['w'], it['h'])) if it.get('w') else ''}</span>")
        self._cats(self.cats); self._cfg(i=self.i); self._place()

    def step(self, d):
        if not self.ids: return
        n = max(0, min(len(self.ids) - 1, self.i + int(d)))
        if n == self.i:
            if d > 0: self.win.msg('🖼 最後一張了：按「▶ 開始移動」把分好的搬過去', 4000)
            return
        self.i = n; self.flow.go(n); self._need(); self._show()

    def tag(self, cid):
        if not self.ids or self.E is None: return
        fid = self.ids[self.i]; it = self.it.setdefault(fid, {'id': fid})
        if it.get('moved'): self.win.msg('這張已經搬過了（要改到隔離區復原）', 4000); return
        old = it.get('cat') or 0; it['cat'] = cid; it['cat_local'] = True
        for c in self.cats:
            if c['id'] == cid and old != cid: c['wait'] = (c.get('wait') or 0) + 1
            if c['id'] == old and old != cid: c['wait'] = max(0, (c.get('wait') or 0) - 1)
        if not old: self.pend += 1; self._mvt()
        if self.i < len(self.ids) - 1: self.i += 1; self.flow.go(self.i); self._need()
        else: self.flow.update()
        self._show()

        def done(r):
            if not (r or {}).get('ok'): it['cat'] = old; self.win.msg('⚠ ' + str((r or {}).get('message') or '記不起來'), 5000); self.flow.update(); self._show()
        self._bg(lambda: self.E.vc.tag(fid, cid), done)

    def add_cat(self):
        if self.E is None: return
        n, ok = QInputDialog.getText(self, '＋ 新增分類', '分類名字（例如：風景、家人、刪除）：')
        if not ok or not str(n).strip(): return
        r = self.E.vc.cat_add(str(n).strip()); self.win.msg(r.get('message', ''), 4000); self.load_cats()

    def move(self):
        import fc_jpg as J
        if self.E is None: return
        if self.mv.get('run'):
            if QMessageBox.question(self, '搬檔中', '正在搬，要停下來嗎？（已經搬好的不會退回）') == QMessageBox.Yes: self.E.vc.mv['cancel'] = True
            return
        if not self.pend: self.win.msg('還沒有分好的圖片', 3000); return
        try:
            P = J.preview(self.E, self._cfg().get('folder') or ''); pv = '\n'.join(f"・{x['cat']}：{x['n']:,} 張 → {x['dir']}" for x in P['to'][:12]) + (f"\n…還有 {len(P['to']) - 12} 個資料夾" if len(P['to']) > 12 else '')
        except Exception: pv = ''
        if QMessageBox.question(self, '▶ 開始移動', f'把 {self.pend:,} 張分好的圖片搬進各分類的資料夾？\n\n{pv}\n\n同一顆硬碟裡搬（瞬間完成）；搬完可以按「↩ 復原這一批」。') != QMessageBox.Yes: return
        r = J.move(self.E, self._cfg().get('folder') or ''); self.win.msg(r.get('message', ''), 5000)
        if r.get('ok'): self.mv_was = True; self.mv = {'run': True, 'ok': 0, 'total': r.get('n', 0)}; self._mvt(); self._pt = 0

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key_Left: return self.step(-1)
        if k in (Qt.Key_Right, Qt.Key_Space): return self.step(1)
        t = e.text()
        if t and t in '0123456789':
            j = 9 if t == '0' else int(t) - 1
            if j < len(self.cats): return self.tag(self.cats[j]['id'])
        if k == Qt.Key_Delete:                                                  # V0.6.96 ⌨ Delete＝分到「刪除」那一類
            c = next((c for c in self.cats if str(c['name']).strip().lower() in ('delete', 'del', '刪除', '删除', '要刪的', '垃圾')), None)
            if c: return self.tag(c['id'])
            return self.win.msg('沒有叫「刪除」的分類（先在分類 ⚙ 新增一個）', 4000)
        if k == Qt.Key_Backspace and self.ids:                                  # 取消這張的分類
            fid = self.ids[self.i]
            if (self.it.get(fid) or {}).get('cat'):
                self.E.vc.tag(fid, 0); self.it[fid]['cat'] = 0; self.win.msg('取消這張的分類', 2500)
                try: self._show()
                except Exception: self.update()
            return
        if k == Qt.Key_Home and self.ids: return self.step(-self.i)
        if k == Qt.Key_End and self.ids: return self.step(len(self.ids) - 1 - self.i)
        if t == '?' or k == Qt.Key_F1:
            return QMessageBox.information(self, '⌨ 快捷鍵', '1～9、0：分到第 1～10 類（記下、跳下一張）\n← →：上一張／下一張（空白鍵＝下一張）\nDelete：分到「刪除」那一類\nBackspace：取消這張的分類\nHome／End：第一張／最後一張\n? 或 F1：這個說明')
        super().keyPressEvent(e)

    def showEvent(self, e):
        super().showEvent(e); QTimer.singleShot(0, self.setFocus)


def _fb(b):
    b = float(b or 0)
    return f'{b / 1e9:.2f} GB' if b >= 1e9 else f'{b / 1e6:.1f} MB' if b >= 1e6 else f'{b / 1e3:.0f} KB'


def _rgba(c, a):
    """#rrggbb → rgba()（Qt 的 8 碼是 #AARRGGBB，直接在後面加透明度會變成別的顏色）."""
    q = QColor(str(c or '#888888')); return f'rgba({q.red()},{q.green()},{q.blue()},{a})'
