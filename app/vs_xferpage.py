"""🚛 穩定搬檔：電腦版畫面（V0.6.83）。排程、傳送、調速都在 vs_xfer（手機同一套）.

左邊直接從檔案總管拖檔案／資料夾進來（只記路徑），右邊拖一個資料夾進來或選路徑；按「▶ 開始傳送」排進下面的清單、上面清空，可以一直再拉。
"""
import os, time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QBrush
from PySide6.QtWidgets import (QCheckBox, QStyledItemDelegate, QMenu, QStyle, QTreeWidget, QTreeWidgetItem, QHeaderView, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QPushButton, QLabel, QFileDialog, QListWidget, QListWidgetItem, QFrame,
                               QProgressBar, QComboBox, QScrollArea, QInputDialog, QMessageBox, QSizePolicy, QSlider)


def _fb(b):
    b = float(b or 0)
    return f'{b / 1e12:.2f} TB' if b >= 1e12 else f'{b / 1e9:.1f} GB' if b >= 1e9 else f'{b / 1e6:.1f} MB' if b >= 1e6 else f'{b / 1e3:.0f} KB' if b >= 1e3 else f'{b:.0f} B'


def _sec(s):
    s = int(s or 0)
    return f'{s} 秒' if s < 60 else f'{s // 60} 分 {s % 60} 秒' if s < 3600 else f'{s // 3600} 小時 {s % 3600 // 60} 分'


def _fin(s): return time.strftime('%H:%M', time.localtime(time.time() + (s or 0)))


def _hot(v): return '#9aa4b2' if v is None else '#ff5252' if v >= 90 else '#f0ad4e' if v >= 70 else '#4dc9ff'


def _short(p):
    a = [x for x in str(p).replace('/', '\\').split('\\') if x]
    return (a[0] + '\\…\\' + '\\'.join(a[-2:])) if len(a) > 3 else str(p)


class DropList(QListWidget):
    """從檔案總管拖進來：只記路徑."""

    def __init__(self, cb, hint):
        super().__init__(); self.cb = cb; self.hint = hint; self.setAcceptDrops(True); self.setDragDropMode(QListWidget.DropOnly)
        self.setStyleSheet('QListWidget{border:2px dashed #55657a;border-radius:10px;padding:4px;font-size:13px}QListWidget::item{padding:4px}')
        self.setMinimumHeight(96)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls(): e.acceptProposedAction(); self.setStyleSheet(self.styleSheet().replace('#55657a', '#4dd68a'))
        else: e.ignore()

    def dragMoveEvent(self, e):
        if e.mimeData().hasUrls(): e.acceptProposedAction()

    def dragLeaveEvent(self, e): self.setStyleSheet(self.styleSheet().replace('#4dd68a', '#55657a'))

    def dropEvent(self, e):
        self.dragLeaveEvent(e); P = [os.path.normpath(u.toLocalFile()) for u in e.mimeData().urls() if u.toLocalFile()]
        if P: e.acceptProposedAction(); self.cb(P)

    def paintEvent(self, ev):
        super().paintEvent(ev)
        if self.count() == 0:
            from PySide6.QtGui import QPainter, QColor
            p = QPainter(self.viewport()); p.setPen(QColor('#8a96a8')); p.drawText(self.viewport().rect(), Qt.AlignCenter | Qt.TextWordWrap, self.hint); p.end()


FR = Qt.UserRole + 1                                                             # 佔這一層的比例（0～1）
MORE = Qt.UserRole + 2                                                           # 「…還有 N 個」：下一批從第幾個開始


class BarDelegate(QStyledItemDelegate):
    """V0.6.85 大小那欄底下畫佔比長條（像 TreeSize）."""

    def paint(self, p, opt, idx):
        f = idx.data(FR)
        if f is not None:
            r = opt.rect.adjusted(3, opt.rect.height() - 7, -3, -3); p.save(); p.setPen(Qt.NoPen)
            p.setBrush(QColor(127, 127, 127, 50)); p.drawRoundedRect(r, 2, 2)
            w = int(r.width() * max(0.0, min(1.0, float(f))))
            if w > 0:
                r.setWidth(w); p.setBrush(QColor(idx.data(Qt.UserRole + 3) or '#2f9bff')); p.drawRoundedRect(r, 2, 2)
            p.restore()
        super().paint(p, opt, idx)


class DropTree(QTreeWidget):
    """V0.6.84 要搬的：從檔案總管拖進來；拖進來就開始算，展開看樹狀圖（大的在上面，像 TreeSize），紅色＝下面已經排過."""

    def __init__(self, cb, hint):
        super().__init__(); self.cb = cb; self.hint = hint; self.setAcceptDrops(True); self.setDragDropMode(QTreeWidget.DropOnly)
        self.setHeaderLabels(['名稱', '大小', '個數', '']); self.setMinimumHeight(140); self.setSelectionMode(QTreeWidget.ExtendedSelection)
        H = self.header(); H.setSectionResizeMode(0, QHeaderView.Stretch)
        for i, w in ((1, 90), (2, 110), (3, 150)): H.setSectionResizeMode(i, QHeaderView.Interactive); self.setColumnWidth(i, w)
        H.setStretchLastSection(False)
        self.setStyleSheet('QTreeWidget{border:2px dashed #55657a;border-radius:10px;font-size:13px}')
        self.setItemDelegateForColumn(1, BarDelegate(self)); self.setContextMenuPolicy(Qt.CustomContextMenu)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls(): e.acceptProposedAction(); self.setStyleSheet(self.styleSheet().replace('#55657a', '#4dd68a'))
        else: e.ignore()

    def dragMoveEvent(self, e):
        if e.mimeData().hasUrls(): e.acceptProposedAction()

    def dragLeaveEvent(self, e): self.setStyleSheet(self.styleSheet().replace('#4dd68a', '#55657a'))

    def dropEvent(self, e):
        self.dragLeaveEvent(e); P = [os.path.normpath(u.toLocalFile()) for u in e.mimeData().urls() if u.toLocalFile()]
        if P: e.acceptProposedAction(); self.cb(P)

    def paintEvent(self, ev):
        super().paintEvent(ev)
        if self.topLevelItemCount() == 0:
            from PySide6.QtGui import QPainter
            p = QPainter(self.viewport()); p.setPen(QColor('#8a96a8')); p.drawText(self.viewport().rect(), Qt.AlignCenter | Qt.TextWordWrap, self.hint); p.end()


class DiskCard(QFrame):
    def __init__(self):
        super().__init__(); self.setObjectName('xfdk'); self.setStyleSheet('#xfdk{border:1px solid #3a4656;border-top:3px solid #2f9bff;border-radius:10px}')
        g = QGridLayout(self); g.setContentsMargins(10, 6, 10, 8); g.setVerticalSpacing(2)
        self.nm = QLabel(); self.nm.setStyleSheet('font-size:16px;font-weight:700'); self.st = QLabel(); self.bz = QLabel(); self.bz.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.send = QLabel(); self.recv = QLabel(); self.io = QLabel(); self.use = QProgressBar(); self.use.setRange(0, 100); self.use.setTextVisible(False); self.use.setMaximumHeight(8)
        self.ul = QLabel(); self.ul.setStyleSheet('font-size:12px')
        for w in (self.send, self.recv): w.setTextFormat(Qt.RichText); w.setStyleSheet('background:rgba(0,0,0,.18);border-radius:6px;padding:4px 8px')
        g.addWidget(self.nm, 0, 0); g.addWidget(self.st, 0, 1); g.addWidget(self.bz, 0, 2)
        g.addWidget(self.send, 1, 0, 1, 2); g.addWidget(self.recv, 1, 2); g.addWidget(self.io, 2, 0, 1, 3); g.addWidget(self.use, 3, 0, 1, 3); g.addWidget(self.ul, 4, 0, 1, 3)

    def set(self, D):
        self.nm.setText('💽 ' + str(D.get('name') or D['X']) + (f"  <small style='color:#9aa4b2;font-weight:400'>{D['label']}</small>" if D.get('label') else ''))
        self.st.setText('▶ 傳送中' if D.get('run') else '等著' if D.get('n_job') else ''); self.st.setStyleSheet('color:#4dd68a;font-weight:700' if D.get('run') else 'color:#9aa4b2')
        b = D.get('busy'); self.bz.setText(f"<span style='font-size:24px;font-weight:800;color:{_hot(b)}'>{b if b is not None else '—'}</span><small>{'%' if b is not None else ''}</small>")
        self.bz.setToolTip('這台量不到 Windows 的硬碟忙碌 %（只顯示這裡傳的速度）' if D.get('own') else '忙碌 %（工作管理員的「使用中時間」）')
        self.send.setText(f"<small style='color:#9aa4b2'>⬆ 待傳（從這顆讀走）</small><br><b style='font-size:15px'>{_fb(D['send']) if D.get('send') else '—'}</b>")
        self.recv.setText(f"<small style='color:#9aa4b2'>⬇ 待收（寫進這顆）</small><br><b style='font-size:15px'>{_fb(D['recv']) if D.get('recv') else '—'}</b>")
        self.io.setText(f"⚡ 讀 {D['rd']}・寫 {D['wr']} MB/s" if D.get('rd') is not None else (f"⚡ 傳 {(D.get('r_rate') or D.get('w_rate') or 0):.1f} MB/s" if D.get('run') else '⚡ 閒著'))
        u = D.get('used_pct')
        if u is not None:
            self.use.setValue(int(u)); self.use.setStyleSheet(f'QProgressBar{{background:#2a3340;border-radius:4px}}QProgressBar::chunk{{background:{_hot(u) if u >= 70 else "#4dd68a"};border-radius:4px}}')
            self.ul.setText(f"已用 <b style='color:{_hot(u) if u >= 70 else 'inherit'}'>{u}%</b>・剩 {_fb(D.get('free'))}／{_fb(D.get('size'))}" + ("・<b style='color:#ff5252'>⚠ 待收比剩的多，放不下</b>" if D.get('short') else ''))
        self.use.setVisible(u is not None)


ST = {'run': ('▶ 傳送中', '#1e7d4a'), 'pause': ('⏸ 暫停', '#8a6d1f'), 'wait': ('⏳ 排隊', '#455a75'), 'done': ('✔ 好了', '#2f9bff'), 'stop': ('⏹ 停了', '#666'), 'fail': ('⚠ 有失敗', '#c62828')}


class SpdChart(QWidget):
    """V0.7.04 📈 這一筆的速度曲線（紅點＝硬碟塞住降速）."""

    def __init__(self):
        super().__init__(); self.S = []; self.setFixedHeight(34); self.hide()

    def set(self, S):
        self.S = S or []; self.setVisible(len(self.S) > 2)
        if self.S: M = max(x[1] for x in self.S) or 1; self.setToolTip(f"速度：最高 {M} MB/s・平均 {sum(x[1] for x in self.S) / len(self.S):.0f} MB/s" + (f"・塞住降速 {sum(1 for x in self.S if x[3])} 次" if any(x[3] for x in self.S) else ''))
        self.update()

    def paintEvent(self, ev):
        from PySide6.QtGui import QPainter, QPen
        from PySide6.QtCore import QPointF
        if len(self.S) < 3: return
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); W = self.width(); H = self.height(); M = max(x[1] for x in self.S) or 1
        p.setPen(Qt.NoPen); p.setBrush(QColor(0, 0, 0, 40)); p.drawRoundedRect(self.rect(), 6, 6)
        pts = [QPointF(i * (W - 4) / (len(self.S) - 1) + 2, H - 3 - (H - 6) * x[1] / M) for i, x in enumerate(self.S)]
        p.setPen(QPen(QColor('#4dd68a'), 1.6))
        for a, b in zip(pts, pts[1:]): p.drawLine(a, b)
        p.setPen(Qt.NoPen); p.setBrush(QColor('#ff5252'))
        for pt, x in zip(pts, self.S):
            if x[3]: p.drawEllipse(pt, 2.2, 2.2)
        p.setPen(QColor('#9aa4b2')); p.drawText(self.rect().adjusted(6, 1, -6, 0), Qt.AlignTop | Qt.AlignRight, f'最高 {M} MB/s'); p.end()


class JobCard(QFrame):
    def __init__(self, page, jid):
        super().__init__(); self.page = page; self.jid = jid; self.setObjectName('xfj')
        v = QVBoxLayout(self); v.setContentsMargins(10, 6, 10, 8); v.setSpacing(3)
        h = QHBoxLayout(); v.addLayout(h)
        self.n = QLabel(f'⠿ #{jid}'); self.n.setStyleSheet('font-weight:800;color:#8a96a8'); self.n.setCursor(Qt.OpenHandCursor); self.n.setToolTip('按住拖曳排順序'); self._p0 = None; self.st = QLabel(); self.rt = QLabel(); self.rt.setTextFormat(Qt.RichText)
        self.rt.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred); self.pc = QLabel(); self.pc.setStyleSheet('font-size:22px;font-weight:800')
        h.addWidget(self.n); h.addWidget(self.st); h.addWidget(self.rt, 1); h.addWidget(self.pc)
        self.bar = QProgressBar(); self.bar.setRange(0, 1000); self.bar.setTextVisible(False); self.bar.setMaximumHeight(12); v.addWidget(self.bar)
        self.chart = SpdChart(); v.addWidget(self.chart)
        self.l1 = QLabel(); self.l2 = QLabel(); self.l3 = QLabel()
        for w in (self.l1, self.l2, self.l3): w.setTextFormat(Qt.RichText); w.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred); v.addWidget(w)
        self.l2.setStyleSheet('font-size:12px;color:#9aa4b2'); self.l3.setStyleSheet('font-size:12px;color:#9aa4b2')
        b = QHBoxLayout(); v.addLayout(b); self.bt = {}
        for k, t in (('pause', '⏸ 暫停'), ('resume', '▶ 繼續'), ('stop', '⏹ 停止'), ('top', '⏫ 最前面'), ('up', '⬆ 往前'), ('down', '⬇ 往後'), ('remove', '✕ 拿掉'), ('fails', '📋 明細'), ('retry', '🔁 只重試失敗的'), ('csv', '⬇ 明細 CSV')):
            x = QPushButton(t); x.clicked.connect(lambda _c=False, k=k: self.page.ctl(self.jid, k)); b.addWidget(x); self.bt[k] = x
        b.addStretch(1); self.fail = []

    def mousePressEvent(self, e):                                               # V0.6.87 拖曳排順序
        if e.button() == Qt.LeftButton: self._p0 = e.position().toPoint()
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self._p0 is not None and (e.position().toPoint() - self._p0).manhattanLength() > 12:
            from PySide6.QtGui import QDrag
            from PySide6.QtCore import QMimeData
            self._p0 = None; md = QMimeData(); md.setData('application/x-sortcut-xfer', str(self.jid).encode())
            dr = QDrag(self); dr.setMimeData(md); dr.setPixmap(self.grab().scaledToWidth(min(420, self.width()))); dr.exec(Qt.MoveAction)
            return
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self._p0 = None; super().mouseReleaseEvent(e)

    def set(self, j, first, last=False):
        s = ST.get(j['state'], (j['state'], '#555')); act = j['state'] in ('run', 'pause')
        self.setStyleSheet(f"#xfj{{border:1px solid #3a4656;border-left:5px solid {s[1] if j['state'] != 'wait' else '#455a75'};border-radius:10px}}")
        self.st.setText(s[0]); self.st.setStyleSheet(f'background:{s[1]};color:white;font-weight:700;padding:2px 9px;border-radius:9px')
        ns = j.get('nsrc') or len(j['src']); src = _short(j['src'][0]) + (f" 等 {ns:,} 項" if ns > 1 else '')
        self.rt.setText(f"{'🧹 清空來源' if j.get('clear') else '✂ 搬移' if j['mode'] == 'move' else '📄 複製'}　{src}　<span style='color:#8a96a8'>→</span>　{_short(j['dst'])}"); self.rt.setToolTip('\n'.join(j['src']) + '\n→ ' + j['dst'])
        pc = j.get('pct') or 0; self.pc.setText(f"{pc:.1f}<small>%</small>" if pc < 100 else '100<small>%</small>'); self.bar.setValue(int(pc * 10))
        self.bar.setStyleSheet('QProgressBar{background:#2a3340;border-radius:5px}QProgressBar::chunk{border-radius:5px;background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #2f9bff,stop:1 #4dd68a)}')
        t = f"{_fb(j.get('done_b'))}／{_fb(j.get('total_b'))}{'＋（還在算）' if j.get('est_scan') else ''}　{j.get('done_n') or 0:,}／{j.get('total_n') or 0:,} 個" + (f"・跳過 {j['skip']:,}" if j.get('skip') else '')
        if j['state'] == 'run': t += f"　⚡ <b>{j['rate'] if j.get('rate') is not None else '—'} MB/s</b>　⏱ " + (f"還要 {_sec(j['eta'])}・{_fin(j['eta'])} 好" if j.get('eta') is not None else '算時間中…')
        elif j.get('el'): t += f'　花了 {_sec(j["el"])}'
        self.l1.setText(t); self.chart.set(j.get('spd'))
        self.l2.setText((f"💽 寫進硬碟 {j['lat'] if j.get('lat') is not None else '—'} ms・" + (f"限速 {j['lim']} MB/s" if j.get('lim') else '不限速') + (f"（上限 {j['cap']}）" if j.get('cap') else '')
                         + (f"・<b style='color:#f0ad4e'>{j['note']}</b>" if j.get('note') else '') + (f"　📄 {os.path.basename(j['cur'])}" if j.get('cur') else '')) if act else '')
        self.l2.setVisible(act); self.l3.setText(str(j.get('msg') or ''))
        vis = {'pause': j['state'] == 'run', 'resume': j['state'] in ('pause', 'stop', 'fail') or (j['state'] == 'wait' and bool(j.get('aft'))), 'stop': j['state'] in ('run', 'pause', 'wait'), 'up': j['state'] == 'wait' and not first, 'top': j['state'] == 'wait' and not first, 'down': j['state'] == 'wait' and not last,
               'remove': not act or (j['state'] == 'pause' and not j.get('run')), 'fails': not act and bool(j.get('nfail') or j.get('skip') or j.get('nren')), 'retry': not act and bool(j.get('nfail')), 'csv': not act and bool(j.get('csv'))}
        for k, x in self.bt.items(): x.setVisible(vis[k])
        self.bt['fails'].setText('📋 明細' + (f"（⚠ 失敗 {j['nfail']}）" if j.get('nfail') else '')); self.fail = j.get('fail') or []; self.j = j


class JobArea(QWidget):
    """傳送清單：卡片拖到另一張上面＝排到它前面."""

    def __init__(self, page):
        super().__init__(); self.page = page; self.setAcceptDrops(True)

    def dragEnterEvent(self, e):
        if e.mimeData().hasFormat('application/x-sortcut-xfer'): e.acceptProposedAction()

    def dragMoveEvent(self, e):
        if e.mimeData().hasFormat('application/x-sortcut-xfer'): e.acceptProposedAction()

    def dropEvent(self, e):
        try: jid = int(bytes(e.mimeData().data('application/x-sortcut-xfer')).decode())
        except Exception: return
        y = e.position().toPoint().y(); ids = list(getattr(self.page, '_order', None) or []); tgt = None
        for k in ids:
            c = self.page.cards.get(k)
            if c is not None and c.isVisible() and y < c.geometry().center().y(): tgt = k; break
        if jid not in ids: return
        ids.remove(jid); ids.insert(ids.index(tgt) if tgt in ids else len(ids), jid)
        e.acceptProposedAction(); r = self.page.XF.reorder(self.page.E, ids); self.page.win.msg(r.get('message', ''), 2000); self.page.refresh()


class XferPage(QWidget):
    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng; self.cards = {}; self.dks = {}
        import vs_xfer as XF; self.XF = XF
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        t = QLabel('🚛 穩定搬檔（排隊、不卡硬碟）'); t.setStyleSheet('font-size:20px;font-weight:700;color:#4dc9ff'); v.addWidget(t)
        hn = QLabel('🧭 四個搬檔怎麼選：🚛 <b>這裡</b>＝任意檔案／資料夾一筆一筆排隊搬・📦 整顆搬＝整顆硬碟搬到另一顆（預覽圖、紀錄跟著走）・🚚 多步搬硬碟＝D⇄H 兩顆互換分配・📤 複製到上傳＝分好級的影片放到上傳資料夾')
        hn.setWordWrap(True); hn.setTextFormat(Qt.RichText); hn.setStyleSheet('color:#9aa4b2;font-size:12px'); v.addWidget(hn)   # V0.6.97
        hero = QFrame(); hero.setObjectName('xfh'); hero.setStyleSheet('#xfh{border:1px solid #3a4656;border-radius:12px;background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 rgba(47,155,255,40),stop:1 rgba(77,214,138,20))}')
        hl = QHBoxLayout(hero); self.h = []
        for nm in ('還要傳', '總速度', '全部預計'):
            L = QLabel(); L.setTextFormat(Qt.RichText); hl.addWidget(L, 1); self.h.append((nm, L))
        v.addWidget(hero)
        self.dkw = QWidget(); self.dkl = QHBoxLayout(self.dkw); self.dkl.setContentsMargins(0, 0, 0, 0); self.dkl.addStretch(1); v.addWidget(self.dkw)
        dr = QFrame(); dr.setObjectName('xfd'); dr.setStyleSheet('#xfd{border:1px solid #3a4656;border-radius:12px}'); dv = QVBoxLayout(dr); v.addWidget(dr)
        dv.addWidget(QLabel('<b>📥 這一筆</b>　<small style="color:#9aa4b2">從檔案總管直接拖進來（只記路徑、不會先複製）</small>'))
        row = QHBoxLayout(); dv.addLayout(row)
        lc = QVBoxLayout(); row.addLayout(lc, 3); self.srcl = QLabel('<b>⬅ 要搬的</b>'); lc.addWidget(self.srcl)
        self.src = DropTree(self._add, '把要搬的檔案、資料夾\n從檔案總管拖到這裡\n（拖進來就開始算幾個檔、多大；▸ 展開看樹狀圖，紅色＝下面已經排過）'); lc.addWidget(self.src)
        self.src.itemExpanded.connect(self._expand); self.src.itemChanged.connect(self._chk); self.src.itemDoubleClicked.connect(self._dbl)
        self.src.customContextMenuRequested.connect(self._menu); self._busy = False; self._tsig = None; self._tt = 0
        self.sum = QLabel(''); self.sum.setTextFormat(Qt.RichText); self.sum.setWordWrap(True); lc.addWidget(self.sum)
        self.dedup = QPushButton('🚫 取消紅色（下面已經排過的不要再傳）'); self.dedup.setStyleSheet('QPushButton{background:#c62828;color:white;font-weight:700;border-radius:8px;padding:5px 12px}')
        self.dedup.clicked.connect(self._dedup); self.dedup.hide(); lc.addWidget(self.dedup)
        lb = QHBoxLayout(); lc.addLayout(lb)
        for txt, fn in (('＋ 資料夾', self._add_dir), ('＋ 檔案', self._add_files), ('📋 貼路徑', self._paste), ('✕ 拿掉選的', self._rm), ('清空', self._clr)):
            b = QPushButton(txt); b.clicked.connect(fn); lb.addWidget(b)
        lb.addStretch(1)
        mc = QVBoxLayout(); row.addLayout(mc)                                     # V0.8.37 中間：拉速度（不把硬碟吃滿）
        mc.addWidget(QLabel('<b>⚡ 速度</b>'), 0, Qt.AlignHCenter)
        self.spd = QSlider(Qt.Vertical); self.spd.setRange(0, 20); self.spd.setMinimumHeight(110); self.spd.setToolTip('最下面＝🧠 自動（塞住就降）；往上每格 +25 MB/s，最高 500 MB/s；正在傳的也會馬上照新的速度')
        self.spd_l = QLabel('🧠 自動'); self.spd_l.setAlignment(Qt.AlignHCenter); mc.addWidget(self.spd, 0, Qt.AlignHCenter); mc.addWidget(self.spd_l); mc.addStretch(1)
        self.spd.valueChanged.connect(lambda v: self.spd_l.setText('🧠 自動' if not v else f'{v * 25} MB/s'))
        self.spd.sliderReleased.connect(lambda: self._setup(cap=self.spd.value() * 25))
        ar = QLabel('➜'); ar.setStyleSheet('font-size:26px;color:#8a96a8'); mc.addWidget(ar, 0, Qt.AlignHCenter)
        rc = QVBoxLayout(); row.addLayout(rc, 2); rc.addWidget(QLabel('<b>➡ 目標資料夾</b>'))
        self.dst = DropList(self._set_dst, '把目標資料夾拖到這裡'); self.dst.setMaximumHeight(96); rc.addWidget(self.dst)
        rb = QHBoxLayout(); rc.addLayout(rb)
        for txt, fn in (('📂 選目標…', self._pick_dst), ('📋 貼路徑', self._paste_dst)):
            b = QPushButton(txt); b.clicked.connect(fn); rb.addWidget(b)
        rb.addStretch(1); rc.addStretch(1)
        o = QHBoxLayout(); dv.addLayout(o)
        o.addWidget(QLabel('方式：')); self.mode = QComboBox(); self.mode.addItem('📄 複製（原本的留著）', 'copy'); self.mode.addItem('✂ 搬移（確認好才刪原本的）', 'move'); self.mode.addItem('🧹 清空來源（目標已經有一樣的就刪，沒有的才搬）', 'clear'); o.addWidget(self.mode)
        self.aft = QComboBox()
        for k_, n_ in (('', '全部做完後：不動'), ('sleep', '全部做完後：😴 睡眠'), ('off', '全部做完後：⏻ 關機（60 秒後）')): self.aft.addItem(n_, k_)
        self.aft.activated.connect(lambda _i: self.win.msg(self.XF.set_after(self.E, self.aft.currentData()).get('message', ''), 3000))
        o.addStretch(1); o = QHBoxLayout(); dv.addLayout(o); o.addWidget(self.aft)   # V0.7.13 選項分兩排（一排塞不下）
        self.sch = QComboBox()                                                  # V0.7.03 🕑 時段
        for k_, n_ in (('', '🕑 全天'), ('22-8', '🕑 只在晚上 22～8'), ('0-7', '🕑 只在半夜 0～7'), ('9-18', '🕑 只在白天 9～18')): self.sch.addItem(n_, k_)
        self.sch.activated.connect(lambda _i: self.win.msg(self.XF.set_sched(self.E, self.sch.currentData()).get('message', ''), 3000)); o.addWidget(self.sch)
        self.b_rt = QPushButton('⭐ 常用路線'); self.b_rt.clicked.connect(self._routes); o.addWidget(self.b_rt)     # V0.7.03
        self.b_wt = QPushButton('👀 資料夾監看'); self.b_wt.clicked.connect(self._watch); o.addWidget(self.b_wt)     # V0.7.11
        self.junk = QCheckBox('🧹 跳過系統雜檔'); self.junk.setToolTip('Thumbs.db、desktop.ini、.DS_Store、~$ 開頭（Office 暫存）、.tmp 不傳'); o.addWidget(self.junk)   # V0.7.02
        self.junk.toggled.connect(lambda on: self._setup(junk=bool(on)))
        self.vfy = QCheckBox('✔ 複製完再抽查一次'); self.vfy.setToolTip('每個檔讀頭中尾各 64 KB 跟來源比（比較慢；搬移本來就會查）'); o.addWidget(self.vfy)   # V0.7.05
        self.vfy.toggled.connect(lambda on: self._setup(verify=bool(on)))
        self.cfl = QComboBox(); self.cfl.addItem('同名不同大小：另存 (2)', 'rename'); self.cfl.addItem('同名不同大小：比較新的蓋過去', 'newer'); o.addWidget(self.cfl)   # V0.7.12

        def cf_(_i):
            if self.cfl.currentData() == 'newer' and QMessageBox.question(self, '比較新的蓋過去', '同名不同大小時，來源比較新就直接蓋掉目標那個（蓋掉的找不回來）。確定？') != QMessageBox.Yes:
                self.cfl.setCurrentIndex(0); return
            self._setup(conflict=self.cfl.currentData())
        self.cfl.activated.connect(cf_); o.addStretch(1)
        self.mode.activated.connect(lambda _i: self._setup(mode=self.mode.currentData()))
        self.go = QPushButton('▶ 開始傳送（排進下面的清單）'); self.go.setMinimumHeight(46)
        self.go.setStyleSheet('QPushButton{font-size:16px;font-weight:700;color:white;border:0;border-radius:10px;background:qlineargradient(x1:0,y1:0,x2:1,y2:0,stop:0 #1e7d4a,stop:1 #2f9bff)}QPushButton:disabled{background:#3a4656;color:#8a96a8}')
        self.go.clicked.connect(self._go); dv.addWidget(self.go)
        jh = QHBoxLayout(); v.addLayout(jh); jh.addWidget(QLabel('<b>📋 傳送清單</b>　<small style="color:#9aa4b2">同一顆硬碟一筆一筆來、不同硬碟同時傳；硬碟塞住自動降速</small>')); jh.addStretch(1)
        self.pa = QPushButton('⏸ 全部暫停'); self.pa.clicked.connect(lambda: self.ctl(0, 'pause_all')); jh.addWidget(self.pa)        # V0.7.02
        self.ra = QPushButton('▶ 全部繼續'); self.ra.clicked.connect(lambda: self.ctl(0, 'resume_all')); jh.addWidget(self.ra)
        self.clr = QPushButton('🧹 清掉做完的'); self.clr.clicked.connect(lambda: self.ctl(0, 'clear_done')); jh.addWidget(self.clr)
        sc = QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.NoFrame); self.jw = JobArea(self); self.jl = QVBoxLayout(self.jw); self.jl.setContentsMargins(0, 0, 0, 0)
        self.empty = QLabel('還沒有。上面拉好一筆按「開始傳送」就會出現在這裡；正在傳的時候也可以一直加。'); self.empty.setStyleSheet('color:#8a96a8;padding:16px'); self.empty.setAlignment(Qt.AlignCenter)
        self.jl.addWidget(self.empty); self.jl.addStretch(1); sc.setWidget(self.jw); v.addWidget(sc, 1)
        self.tm = QTimer(self); self.tm.timeout.connect(lambda: self.refresh(0)); self.tm.start(1500); self._dsig = None

    # ---- 上面這一筆
    def _setup(self, **k):
        try: self.XF.setup(self.E, ret=False, **k)
        except Exception as ex: self.win.msg(f'沒成功：{ex}', 4000)
        self.refresh()

    def _add(self, P): self._setup(add=P)

    def _add_dir(self):
        d = QFileDialog.getExistingDirectory(self, '⬅ 要搬的資料夾', self.E.cfg.get('xfer_last_dir') or '')
        if d: self.E.cfg.set('xfer_last_dir', os.path.dirname(d)); self._add([os.path.normpath(d)])

    def _add_files(self):
        F, _ = QFileDialog.getOpenFileNames(self, '⬅ 要搬的檔案', self.E.cfg.get('xfer_last_dir') or '')
        if F: self.E.cfg.set('xfer_last_dir', os.path.dirname(F[0])); self._add([os.path.normpath(f) for f in F])

    def _paste(self):
        t, ok = QInputDialog.getMultiLineText(self, '📋 貼路徑', '一行一個（檔案或資料夾）：')
        if ok and t.strip(): self._add([x.strip().strip('"') for x in t.splitlines() if x.strip()])

    def _watch(self):
        m = QMenu(self); D = self.XF._draft(self.E)
        a = m.addAction('👀 監看左邊這個資料夾（新放進去的自動排）'); a.setEnabled(len(D.get('src') or []) == 1 and os.path.isdir((D.get('src') or [''])[0]) and bool(D.get('dst')))

        def add():
            if QMessageBox.question(self, '👀 資料夾監看', f"監看 {D['src'][0]}？\n之後新放進去的（下載完、2 分鐘沒再變）會自動用「{'搬移' if D.get('mode') == 'move' else '複製'}」搬到\n{D['dst']}\n\n現在裡面已經有的不算。") == QMessageBox.Yes:
                self._act(self.XF.watch_set(self.E, 'add', D['src'][0], D['dst'], D.get('mode', 'copy'), D.get('junk')))
        a.triggered.connect(add)
        W = self.XF.watches(self.E)
        if W: m.addSeparator()
        for i, w in enumerate(W):
            sm = m.addMenu(f"{'👀' if w.get('on') else '⏸'} {w['src']} → {w['dst']}（自動排過 {w.get('n', 0)} 項）")
            sm.addAction('⏸ 暫停' if w.get('on') else '▶ 繼續監看', lambda i=i: self._act(self.XF.watch_set(self.E, 'toggle', i=i)))
            sm.addAction('✕ 不監看了', lambda i=i: self._act(self.XF.watch_set(self.E, 'del', i=i)))
        m.exec(self.b_wt.mapToGlobal(self.b_wt.rect().bottomLeft()))

    def _routes(self):
        m = QMenu(self); D = self.XF._draft(self.E)
        a = m.addAction('⭐ 把上面這一筆存成常用路線…'); a.setEnabled(bool(D.get('src') and D.get('dst')))
        a.triggered.connect(lambda: (lambda t: self._act(self.XF.route(self.E, 'save', t[0])) if t[1] else None)(QInputDialog.getText(self, '⭐ 常用路線', '名字（空白＝自動取名）：')))
        R = self.XF.routes(self.E)
        if R: m.addSeparator()
        for i, r in enumerate(R):
            sm = m.addMenu(f"⭐ {r['name']}　（{len(r['src'])} 項 → {r['dst']}）")
            sm.addAction('▶ 直接排進清單', lambda i=i: self._act(self.XF.route(self.E, 'go', i=i)))
            sm.addAction('✎ 放回上面（可以再改）', lambda i=i: self._act(self.XF.route(self.E, 'load', i=i)))
            sm.addAction('✕ 刪掉', lambda i=i: self._act(self.XF.route(self.E, 'del', i=i)))
        m.exec(self.b_rt.mapToGlobal(self.b_rt.rect().bottomLeft()))

    def _rm(self):
        P = [it.data(0, Qt.UserRole) for it in self.src.selectedItems() if it.parent() is None]
        if P: self._setup(rm=P)

    # ---- 🌳 樹狀圖
    def _fill(self, it, t, src, pOff, append=False):
        self._busy = True
        try:
            if not append:
                while it.childCount(): it.removeChild(it.child(0))
            M = t.get('max') or max([x['b'] for x in t.get('dirs', [])] + [x['b'] for x in t.get('files', [])] + [1])
            for x in t.get('dirs', []) + t.get('files', []):
                d = 'cnt' in x; off = x['off'] or pOff
                c = QTreeWidgetItem([('📁 ' if d else '📄 ') + x['n'], _fb(x['b']), f"{x['cnt']:,} 檔" if d else '', ''])
                c.setData(0, Qt.UserRole, src); c.setData(1, Qt.UserRole, x['rel'])
                f_ = c.flags() | Qt.ItemIsUserCheckable
                if pOff: f_ = f_ & ~Qt.ItemIsEnabled
                c.setFlags(f_)
                c.setCheckState(0, Qt.Unchecked if off else Qt.Checked)
                for k in (1, 2): c.setTextAlignment(k, Qt.AlignRight | Qt.AlignVCenter)
                c.setToolTip(1, f"佔這一層的 {100 * x['b'] / M:.0f}%"); c.setData(1, FR, x['b'] / M)
                du = x.get('dup')
                if du and not du.get('part') and not off: c.setData(1, Qt.UserRole + 3, '#e5484d')
                elif off: c.setData(1, Qt.UserRole + 3, '#6b7686')
                if off: c.setForeground(0, QBrush(QColor('#6b7686')))
                elif du and not du.get('part'):
                    for k in range(4): c.setBackground(k, QBrush(QColor(229, 72, 77, 60)))
                    c.setForeground(0, QBrush(QColor('#ff8a8a'))); c.setText(3, f"已排在 #{du['job']}" + ('・傳送中' if du['st'] == 'run' else ''))
                elif du: c.setText(3, f"部分已排（#{du['job']}）"); c.setForeground(3, QBrush(QColor('#f0ad4e')))
                if d: c.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
                it.addChild(c)
            if t.get('more'):
                m = QTreeWidgetItem([f"…還有 {t['more']:,} 個小檔（點兩下看下一批）", '', '', '']); m.setData(0, Qt.UserRole, src)
                m.setData(1, Qt.UserRole, t.get('rel') or ''); m.setData(0, MORE, t.get('fo') or 400); m.setForeground(0, QBrush(QColor('#4dc9ff'))); it.addChild(m)
        finally: self._busy = False

    def _expand(self, it):
        if self._busy: return
        src = it.data(0, Qt.UserRole); rel = it.data(1, Qt.UserRole) or ''
        if not src: return
        t = self.XF.tree(self.E, src, rel)
        if t.get('ok'): self._fill(it, t, src, it.parent() is not None and it.checkState(0) == Qt.Unchecked)

    def _chk(self, it, col):
        if self._busy or col != 0 or it.parent() is None or it.data(0, MORE): return
        on = it.checkState(0) == Qt.Checked
        r = self.XF.toggle(self.E, it.data(0, Qt.UserRole), it.data(1, Qt.UserRole), on)
        if not r.get('ok'):
            self.win.msg(r.get('message', ''), 3000); self._busy = True; it.setCheckState(0, Qt.Unchecked if on else Qt.Checked); self._busy = False; return
        self._mark(it, on); QTimer.singleShot(0, self.refresh)                   # V0.6.85 只改這一列和底下的，不整棵重畫

    def _mark(self, it, on):
        """勾／取消：這一列變灰或恢復，底下的跟著鎖住."""
        self._busy = True
        try:
            it.setForeground(0, QBrush(QColor('#6b7686')) if not on else QBrush()); it.setData(1, Qt.UserRole + 3, None if on else '#6b7686')

            def sub(c, dis):
                for i in range(c.childCount()):
                    k = c.child(i)
                    if k.data(0, MORE): continue
                    f_ = k.flags()
                    k.setFlags((f_ & ~Qt.ItemIsEnabled) if dis else (f_ | Qt.ItemIsEnabled))
                    if dis: k.setCheckState(0, Qt.Unchecked)
                    sub(k, dis)
            sub(it, not on)
        finally: self._busy = False

    def _dbl(self, it, col):
        """「…還有 N 個」點兩下：接著載下一批."""
        fo = it.data(0, MORE)
        if not fo: return
        par = it.parent(); src = it.data(0, Qt.UserRole); rel = it.data(1, Qt.UserRole) or ''
        t = self.XF.tree(self.E, src, rel, fo)
        if t.get('ok'):
            par.removeChild(it); self._fill(par, t, src, par.parent() is not None and par.checkState(0) == Qt.Unchecked, append=True)

    def _menu(self, pos):
        it = self.src.itemAt(pos)
        if it is None or it.data(0, MORE): return
        src = it.data(0, Qt.UserRole); rel = it.data(1, Qt.UserRole) or ''; top = it.parent() is None; full = os.path.join(src, rel) if rel else src
        m = QMenu(self)
        if not top:
            m.addAction('☑ 只勾這個（同一層其他都不傳）', lambda: self._act(self.XF.only(self.E, src, rel)))
        m.addAction('✅ 全部勾回來', lambda: self._act(self.XF.check_all(self.E, src)))
        m.addSeparator(); m.addAction('📂 在檔案總管打開', lambda: self._reveal(full))
        if top: m.addAction('✕ 從要搬的拿掉', lambda: self._setup(rm=[src]))
        m.exec(self.src.viewport().mapToGlobal(pos))

    def _act(self, r):
        self.win.msg(r.get('message', ''), 3000); self._tsig = None; self._dsig = None; self.refresh()

    def _reveal(self, p):
        try:
            if os.name == 'nt':
                import subprocess
                subprocess.Popen(['explorer', '/select,', os.path.normpath(p)] if os.path.isfile(p) else ['explorer', os.path.normpath(p)])
        except Exception as ex: self.win.msg(f'打不開：{ex}', 3000)

    def _dedup(self):
        r = self.XF.dedup(self.E); self.win.msg(r.get('message', ''), 4000); self._tsig = None; self._dsig = None; self.refresh()

    def _rebuild_tree(self, D):
        """重畫要搬的（展開過的照樣展開、捲到的位置不變）."""
        op = set(); sel = set()

        def walk(it):
            if it.isExpanded(): op.add((it.data(0, Qt.UserRole), it.data(1, Qt.UserRole) or ''))
            for i in range(it.childCount()): walk(it.child(i))
        for i in range(self.src.topLevelItemCount()): walk(self.src.topLevelItem(i))
        sv = self.src.verticalScrollBar().value(); self._busy = True
        try:
            self.src.clear()
            for I in D.get('items') or [{'p': p} for p in D['src']]:
                p = I['p']; du = I.get('dup')
                txt = (f"{I.get('d', 0):,} 資料夾・" if I.get('isdir') else '') + f"{I.get('n', 0):,} 檔" + ('・讀取中…' if I.get('scan') else '')
                it = QTreeWidgetItem([('📁 ' if I.get('isdir', True) else '📄 ') + p, _fb(I.get('b')), txt, ''])
                it.setData(0, Qt.UserRole, p); it.setToolTip(0, p)
                tot = max([i_.get('b') or 0 for i_ in D.get('items') or []] + [1]); it.setData(1, FR, (I.get('b') or 0) / tot)
                for k in (1, 2): it.setTextAlignment(k, Qt.AlignRight | Qt.AlignVCenter)
                if I.get('scan'): it.setForeground(2, QBrush(QColor('#f0ad4e')))
                if not I.get('ok', True): it.setText(3, '⚠ 找不到')
                elif du and not du.get('part'):
                    for k in range(4): it.setBackground(k, QBrush(QColor(229, 72, 77, 60)))
                    it.setText(3, f"已排在 #{du['job']}")
                elif du: it.setText(3, f"部分已排（#{du['job']}）"); it.setForeground(3, QBrush(QColor('#f0ad4e')))
                if I.get('nex'): it.setText(3, (it.text(3) + '・' if it.text(3) else '') + f"取消 {I['off_n']:,} 檔 {_fb(I['off_b'])}")
                if I.get('isdir', True): it.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
                self.src.addTopLevelItem(it)
        finally: self._busy = False

        def reopen(it):
            if (it.data(0, Qt.UserRole), it.data(1, Qt.UserRole) or '') in op:
                it.setExpanded(True)
                for i in range(it.childCount()): reopen(it.child(i))
        for i in range(self.src.topLevelItemCount()): reopen(self.src.topLevelItem(i))
        self.src.verticalScrollBar().setValue(sv)

    def _upd_top(self, D):
        """只更新最上層每一項的數字（勾勾改了、還在算的時候）."""
        I_ = {i['p']: i for i in D.get('items') or []}; tot = max([i_.get('b') or 0 for i_ in I_.values()] + [1]); self._busy = True
        try:
            for k in range(self.src.topLevelItemCount()):
                it = self.src.topLevelItem(k); I = I_.get(it.data(0, Qt.UserRole))
                if not I: continue
                it.setText(1, _fb(I.get('b'))); it.setData(1, FR, (I.get('b') or 0) / tot)
                it.setText(2, (f"{I.get('d', 0):,} 資料夾・" if I.get('isdir') else '') + f"{I.get('n', 0):,} 檔" + ('・讀取中…' if I.get('scan') else ''))
                t3 = it.text(3).split('・取消')[0] if '取消' in it.text(3) else it.text(3)
                if t3.startswith('取消'): t3 = ''
                it.setText(3, (t3 + '・' if t3 else '') + f"取消 {I['off_n']:,} 檔 {_fb(I['off_b'])}" if I.get('nex') else t3)
        finally: self._busy = False

    def _clr(self): self._setup(src=[])

    def _set_dst(self, P):
        p = P[0]
        if os.path.isfile(p): p = os.path.dirname(p)
        self._setup(dst=p)

    def _pick_dst(self):
        d = QFileDialog.getExistingDirectory(self, '➡ 目標資料夾', self.XF._draft(self.E).get('dst') or '')
        if d: self._setup(dst=os.path.normpath(d))

    def _paste_dst(self):
        t, ok = QInputDialog.getText(self, '📋 貼路徑', '目標資料夾：')
        if ok and t.strip(): self._setup(dst=t.strip().strip('"'))

    def _go(self):
        D = self.XF._draft(self.E)
        if D.get('clear') and D.get('mode') == 'move' and D.get('src') and D.get('dst'):      # V0.9.16 🧹 會真的刪檔：先問
            if QMessageBox.question(self, '🧹 清空來源', '來源：\n' + '\n'.join(D['src'][:6]) + f"\n\n目標：\n{D['dst']}\n\n目標（含子資料夾）已經有一模一樣的：直接刪掉來源那個，不能復原。\n目標沒有的：搬過去，確認好才刪來源。\n同名但內容不同的：兩個都留，搬過去的叫「名字 (2)」。\n\n開始？") != QMessageBox.Yes: return
        r = self.XF.enqueue(self.E); self.win.msg(r.get('message', ''), 4000)
        if not r.get('ok'): QMessageBox.information(self, '🚛 穩定搬檔', r.get('message', ''))
        self.refresh()

    def ctl(self, jid, a):
        if a == 'fails':                                                           # V0.6.88 明細
            c = self.cards.get(jid); j = getattr(c, 'j', {}) if c else {}
            t = [f"傳好 {j.get('done_n', 0):,} 個" + (f"・跳過 {j['skip']:,}（目標已經有同名同大小）" if j.get('skip') else '') + (f"・改名 {j['nren']:,}" if j.get('nren') else '')]
            if j.get('nren'): t += ['', '改名（目標已經有同名但不一樣的，另存成「名字 (2)」）：'] + [f'  {os.path.basename(r[1])}  ←  {r[0]}' for r in j.get('ren', [])[:30]]
            if j.get('nfail'): t += ['', '失敗（原檔都還在）：'] + [f'  {x[0]}\n      {x[1]}' for x in (c.fail if c else [])[:30]]
            return QMessageBox.information(self, f'📋 第 {jid} 筆明細', '\n'.join(t))
        if a == 'retry':
            r = self.XF.retry(self.E, jid); self.win.msg(r.get('message', ''), 4000)
            if not r.get('ok'): QMessageBox.information(self, '🔁 只重試失敗的', r.get('message', ''))
            return self.refresh()
        if a == 'csv':
            src = self.XF._csv_path(self.E, jid)
            f, _ = QFileDialog.getSaveFileName(self, '⬇ 明細 CSV', os.path.join(os.path.expanduser('~'), 'Desktop', f'穩定搬檔_第{jid}筆.csv'), 'CSV (*.csv)')
            if f:
                import shutil
                try: shutil.copyfile(src, f); self.win.msg(f'存好了：{f}', 4000)
                except Exception as ex: QMessageBox.information(self, '⬇ 明細 CSV', f'存不了：{ex}')
            return
        if a == 'stop' and QMessageBox.question(self, '🚛 停止', '停止這一筆？（已經傳好的留著，之後按「繼續」會跳過已經有的）') != QMessageBox.Yes: return
        r = self.XF.ctl(self.E, jid, a); self.win.msg(r.get('message', ''), 3000); self.refresh()

    # ---- 畫面
    def refresh(self, wait=0.4):
        if not self.isVisible(): return
        try: j = self.XF.view_fast(self.E, wait)
        except Exception: return
        if not j: self.sum.setText('讀取中…（硬碟很忙，等一下就好）'); return
        D = j['draft']; sig = (tuple(D['src']), D['dst'], D['mode'], D['cap'], D.get('junk'), D.get('verify'), D.get('conflict'))
        if sig != self._dsig:
            self._dsig = sig
            self.srcl.setText(f"<b>⬅ 要搬的（{len(D['src'])}）</b>"); self.dst.clear()
            if D['dst']: self.dst.addItem('📂 ' + D['dst'])
            self.junk.blockSignals(True); self.junk.setChecked(bool(D.get('junk'))); self.junk.blockSignals(False)
            self.cfl.setCurrentIndex(1 if D.get('conflict') == 'newer' else 0)
            self.vfy.blockSignals(True); self.vfy.setChecked(bool(D.get('verify'))); self.vfy.setVisible(D['mode'] != 'move'); self.vfy.blockSignals(False)
            self.mode.setCurrentIndex(2 if D.get('clear') and D['mode'] == 'move' else 1 if D['mode'] == 'move' else 0); self.spd.blockSignals(True); self.spd.setValue(min(20, round(int(D.get('cap') or 0) / 25))); self.spd.blockSignals(False); self.spd_l.setText('🧠 自動' if not D.get('cap') else f"{int(D['cap'])} MB/s")
            self.go.setEnabled(bool(D['src'] and D['dst']))
        sm = D.get('sum') or {}; scan = bool(sm.get('scan'))
        tsig = (tuple(D['src']), tuple(str(i.get('dup')) for i in D.get('items') or []), tuple((x['id'], x['state']) for x in j['jobs']))   # V0.6.85 數字變不重畫
        if tsig != self._tsig or (scan and time.time() - self._tt > 4):
            self._tsig = tsig; self._tt = time.time(); self._rebuild_tree(D)
        else: self._upd_top(D)
        if D['src']:
            self.sum.setText(f"📊 共 <b>{sm.get('d', 0):,}</b> 個資料夾・<b>{sm.get('n', 0):,}</b> 個檔・<b>{_fb(sm.get('b'))}</b>"
                             + ("　<span style='color:#f0ad4e'>讀取中…（不用等，可以先按開始）</span>" if scan else '　✔ 算好了')
                             + (f"　<small>目標剩 {_fb(sm['free'])}</small>" if sm.get('free') is not None else '') + ("　<b style='color:#ff5252'>⚠ 放不下</b>" if sm.get('short') else ''))
        else: self.sum.setText('')
        self.dedup.setVisible(bool(sm.get('ndup'))); self.dedup.setText(f"🚫 取消紅色（{sm.get('ndup', 0)} 項下面已經排過，不要再傳）")
        if not self.aft.view().isVisible(): self.aft.setCurrentIndex(max(0, self.aft.findData(j.get('after') or '')))
        if not self.sch.view().isVisible(): self.sch.setCurrentIndex(max(0, self.sch.findData(j.get('sched') or '')))
        J = j['jobs']; live = [x for x in J if x['state'] != 'done']; R = [x for x in J if x['state'] == 'run']
        tot = sum((x.get('total_b') or 0) - (x.get('done_b') or 0) for x in live); rate = sum(x.get('rate') or 0 for x in R); eta = max([x.get('eta') or 0 for x in R] or [0])
        vals = [(_fb(tot) if live else '—', f"{len(live)} 筆・{len(R)} 筆在傳" if live else '清單空的'), (f'{rate:.1f} MB/s' if rate else '—', '不同硬碟同時傳' if len(R) > 1 else ''),
                (_fin(eta) if eta else '—', f'還要 {_sec(eta)}' if eta else '')]
        for (nm, L), (a, b) in zip(self.h, vals):
            L.setText(f"<small style='color:#9aa4b2'>{nm}</small><br><span style='font-size:22px;font-weight:800;{'color:#4dd68a' if nm == '全部預計' else ''}'>{a}</span><br><small style='color:#9aa4b2'>{b}</small>")
        DK_ = j.get('disks') or []; keys = [d['X'] for d in DK_]
        if keys != list(self.dks.keys()):                                       # V0.7.14 硬碟有變：整排重建（之前偶爾留一張舊的卡片）
            while self.dkl.count():
                it_ = self.dkl.takeAt(0); w_ = it_.widget()
                if w_ is not None: w_.hide(); w_.setParent(None); w_.deleteLater()
            self.dks = {}
            for d in DK_: c = self.dks[d['X']] = DiskCard(); self.dkl.addWidget(c)
            self.dkl.addStretch(1)
        for d in DK_: self.dks[d['X']].set(d)
        self.dkw.setVisible(bool(DK_))
        ids = [x['id'] for x in J]
        for k in [k for k in self.cards if k not in ids]: self.cards.pop(k).deleteLater()
        for x in J:
            if x['id'] not in self.cards: self.cards[x['id']] = JobCard(self, x['id'])
        if ids != getattr(self, '_order', None):                                 # 順序變了才重排
            self._order = ids
            for c in self.cards.values(): self.jl.removeWidget(c)
            for i, k in enumerate(ids): self.jl.insertWidget(i, self.cards[k])
        for i, x in enumerate(J): self.cards[x['id']].set(x, i == 0, i == len(J) - 1)
        self.empty.setVisible(not J); self.clr.setVisible(any(x['state'] == 'done' for x in J))
        self.pa.setVisible(any(x['state'] in ('run', 'wait') for x in J)); self.ra.setVisible(any(x['state'] == 'pause' for x in J))

    def showEvent(self, e):
        super().showEvent(e); self._dsig = None; self._tsig = None; self.refresh()
