"""🔁 兩邊比對：電腦版畫面（V0.6.77）。比對、刪檔都在 vs_bdcmp（手機同一套）."""
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView,
                               QAbstractItemView, QMessageBox, QInputDialog, QProgressBar, QComboBox, QLineEdit)

K = {'same': ('✅', '右邊有（同名同大小）'), 'gone': ('🗑', '右邊以前有、已經刪掉的'), 'only': ('❓', '只有左邊有')}


def _fb(b):
    b = float(b or 0)
    return f'{b / 1e12:.2f} TB' if b >= 1e12 else f'{b / 1e9:.1f} GB' if b >= 1e9 else f'{b / 1e6:.1f} MB' if b >= 1e6 else f'{b / 1e3:.0f} KB'


class BdCmpPage(QWidget):
    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        t = QLabel('🔁 兩邊比對（舊資料包 vs 硬碟）'); t.setStyleSheet('font-size:20px;font-weight:700;color:#4dc9ff'); v.addWidget(t)
        n = QLabel('左邊選一包舊資料（例如百度網盘整包下載下來的資料夾），右邊選現在的硬碟（例如 O:\\）。<b>只比檔名＋大小</b>（最快，不讀內容），右邊<b>只讀、絕對不動</b>。')
        n.setWordWrap(True); n.setTextFormat(Qt.RichText); v.addWidget(n)
        r = QHBoxLayout(); v.addLayout(r)
        self.b_l = QPushButton('⬅ 左邊：選資料夾…'); self.b_r = QPushButton('➡ 右邊：選硬碟…'); self.b_go = QPushButton('🔁 開始比對')
        self.b_go.setStyleSheet('QPushButton{background:#e91e63;color:white;font-weight:700;padding:7px 16px;border-radius:8px}')
        for b in (self.b_l, self.b_r): b.setStyleSheet('QPushButton{text-align:left;padding:7px 12px}'); r.addWidget(b, 1)
        r.addWidget(self.b_go)
        self.msg = QLabel(''); self.msg.setWordWrap(True); v.addWidget(self.msg)
        self.big = QLabel(''); self.big.setTextFormat(Qt.RichText); self.big.setWordWrap(True); v.addWidget(self.big)
        self.bar = QProgressBar(); self.bar.setRange(0, 1000); self.bar.setTextVisible(False); self.bar.setMaximumHeight(12); v.addWidget(self.bar)
        r2 = QHBoxLayout(); v.addLayout(r2)
        self.b_del = QPushButton('🗑 刪左邊「✅ 右邊有」的'); self.b_delg = QPushButton('＋ 連「🗑 以前刪掉的」也刪')
        self.b_del.setStyleSheet('QPushButton{background:#f0ad4e;color:#222;font-weight:700;padding:6px 14px;border-radius:8px}')
        r2.addWidget(self.b_del); r2.addWidget(self.b_delg); r2.addStretch(1)
        r3 = QHBoxLayout(); v.addLayout(r3)
        self.kind = QComboBox(); self.kind.addItem('全部', ''); [self.kind.addItem(f'{a} {b}', k) for k, (a, b) in K.items()]
        self.top = QComboBox(); self.top.addItem('📁 全部資料夾', ''); self.q = QLineEdit(); self.q.setPlaceholderText('🔍 找檔名')
        r3.addWidget(self.kind); r3.addWidget(self.top, 1); r3.addWidget(self.q, 1)
        self.tb = QTableWidget(0, 4); self.tb.setHorizontalHeaderLabels(['', '左邊的檔', '大小', '右邊']); self.tb.verticalHeader().setVisible(False)
        self.tb.setEditTriggers(QAbstractItemView.NoEditTriggers); h = self.tb.horizontalHeader(); h.setSectionResizeMode(1, QHeaderView.Stretch); h.setSectionResizeMode(3, QHeaderView.Stretch)
        v.addWidget(self.tb, 1)
        self.b_l.clicked.connect(lambda: self._pick('left')); self.b_r.clicked.connect(lambda: self._pick('right')); self.b_go.clicked.connect(self._go)
        self.b_del.clicked.connect(lambda: self._del(False)); self.b_delg.clicked.connect(lambda: self._del(True))
        self.kind.currentIndexChanged.connect(lambda _i: self.refresh(True)); self.top.currentIndexChanged.connect(lambda _i: self.refresh(True)); self.q.returnPressed.connect(lambda: self.refresh(True))
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1500); self._sig = None; self._tops = None

    def _c(self):
        return dict(self.E.cfg.get('bdcmp_ui') or {})

    def _pick(self, w):
        c = self._c(); d = QFileDialog.getExistingDirectory(self, '⬅ 左邊：舊資料包' if w == 'left' else '➡ 右邊：現在的硬碟', c.get(w) or '')
        if d: c[w] = os.path.normpath(d); self.E.cfg.set('bdcmp_ui', c); self.refresh(True)

    def _go(self):
        import vs_bdcmp as BD
        c = self._c()
        if not c.get('left') or not c.get('right'): return self.win.msg('左邊、右邊都要選', 4000)
        r = BD.start(self.E, c['left'], c['right']); self.win.msg(r.get('message', ''), 4000); self.refresh(True)

    def _del(self, g):
        import vs_bdcmp as BD
        tp = self.top.currentData() or ''
        if QMessageBox.question(self, '🗑 刪左邊', f"永久刪掉左邊{('「' + tp + '」裡') if tp else ''}{'「✅ 右邊有」和「🗑 以前刪掉的」' if g else '「✅ 右邊有」'}的檔？\n\n"
                                '• 不經過資源回收筒（為了空出空間）\n• ✅ 的每個檔會順手抽查頭中尾跟右邊一樣才刪，對不上的留著\n• 「❓ 只有左邊有」的絕對不刪\n• 右邊完全不動') != QMessageBox.Yes: return
        if g:
            t, ok = QInputDialog.getText(self, '確定', '「🗑 以前刪掉的」右邊已經沒有了，刪了就真的沒了。確定請打：刪除')
            if not ok or t.strip() != '刪除': return self.win.msg('沒有刪', 3000)
        r = BD.delete(self.E, ['same', 'gone'] if g else ['same'], tp); self.win.msg(r.get('message', ''), 5000); self.refresh(True)

    def refresh(self, force=False):
        if not force and not self.isVisible(): return
        import vs_bdcmp as BD
        c = self._c()
        self.b_l.setText('⬅ 左邊：' + (c.get('left') or '選資料夾…')); self.b_r.setText('➡ 右邊：' + (c.get('right') or '選硬碟…'))
        j = BD.view(self.E, self.kind.currentData() or '', self.top.currentData() or '', 0, 500, self.q.text().strip())
        D = j.get('del') or {}; busy = j.get('run') or D.get('run')
        self.msg.setText(('⏳ ' if j['run'] else '') + (j.get('msg') or '') + (('\n' + ('⏳ ' if D.get('run') else '') + D['msg']) if D.get('msg') else ''))
        self.b_go.setEnabled(not busy); self.b_del.setEnabled(bool(j.get('tot')) and not busy); self.b_delg.setEnabled(bool(j.get('tot')) and not busy and bool((j.get('tot') or {}).get('gone', [0])[0]))
        if not j.get('tot'): self.big.setText(''); self.bar.setValue(0); return
        t = j['tot']; col = '#2ecc71' if j['pct_b'] >= 70 else '#f0ad4e'
        self.big.setText(f"<span style='font-size:30px;font-weight:800;color:{col}'>{j['pct_b']}%</span>　的容量右邊已經有（同名同大小）"
                         + ('　<b style="color:#2ecc71">✔ 超過七成</b>' if j['pct_b'] >= 70 else '')
                         + f"<br><span style='color:#8a94a3'>數量 {j['pct_n']}%；連以前刪掉的：容量 {j['pct_b_g']}%</span><br>"
                         + '　'.join(f"{K[k][0]} {K[k][1]} <b>{t[k][0]:,}</b> 個・{_fb(t[k][1])}" for k in K)
                         + f"<br><span style='color:#8a94a3'>左邊 {j['nl']:,} 個・右邊 {j['nr']:,} 個・{j['left']} ⇄ {j['right']}</span>")
        self.bar.setValue(int(j['pct_b'] * 10)); self.b_del.setText(f"🗑 刪左邊「✅ 右邊有」的（{t['same'][0]:,} 個・{_fb(t['same'][1])}）")
        tops = [n for n, _v in j.get('top') or []]
        if tops != self._tops:
            self._tops = tops; cur = self.top.currentData(); self.top.blockSignals(True); self.top.clear(); self.top.addItem('📁 全部資料夾', '')
            for n, v in j.get('top') or []:
                a = sum(x[1] for x in v.values()) or 1; self.top.addItem(f"📁 {n}　{100 * v['same'][1] / a:.0f}%・{_fb(a)}", n)
            i = self.top.findData(cur); self.top.setCurrentIndex(max(0, i)); self.top.blockSignals(False)
        sig = (j.get('t'), j.get('count'), self.kind.currentData(), self.top.currentData(), self.q.text())
        if sig == self._sig and not force: return
        self._sig = sig; R = j.get('rows') or []; self.tb.setRowCount(len(R))
        for i, (rel, sz, k, m) in enumerate(R):
            for c_, x in enumerate((K[k][0], rel, _fb(sz), m)): self.tb.setItem(i, c_, QTableWidgetItem(x))
