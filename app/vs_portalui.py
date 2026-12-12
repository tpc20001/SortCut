"""📱 其他手機入口：電腦版畫面（V0.7.42）. 做事都在 vs_portal（手機同一套）."""
import os
import threading

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QGuiApplication
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
                               QAbstractItemView, QMessageBox, QInputDialog, QComboBox)

import vs_portal as PT

COL = [('綠', '#45d483'), ('藍', '#4dc9ff'), ('黃', '#ffc94d'), ('粉', '#ff7eb6'), ('紫', '#b48cff'), ('橘', '#ff8a3d')]


class PortalPage(QWidget):
    done = Signal(object)

    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng; self._sig = None
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        t = QLabel('📱 其他手機入口（工作／私人…）'); t.setStyleSheet('font-size:20px;font-weight:700;color:#45d483'); v.addWidget(t)
        n = QLabel('每個入口是一個乾淨的手機網頁：自己的網址、名字、PIN，只看得到你指定的那一個資料夾（照片、影片、Word、txt、3D…照月份排），'
                   'SortCut 其他功能和私人的東西都看不到。資料夾所在的硬碟拔掉，手機就顯示「資料夾不在」。要先打開「📱 手機網頁」。')
        n.setWordWrap(True); v.addWidget(n)
        r = QHBoxLayout(); self.nm = QLineEdit(); self.nm.setPlaceholderText('名字（例如：工作）'); r.addWidget(self.nm, 1)
        self.pin = QLineEdit(); self.pin.setPlaceholderText('PIN（4～20 個字）'); self.pin.setEchoMode(QLineEdit.Password); r.addWidget(self.pin)
        self.col = QComboBox(); [self.col.addItem(a, b) for a, b in COL]; r.addWidget(self.col); v.addLayout(r)
        r = QHBoxLayout(); self.fd = QLineEdit(); self.fd.setPlaceholderText('只看得到哪個資料夾（按右邊選）'); r.addWidget(self.fd, 1)
        b = QPushButton('📁 選…'); b.clicked.connect(lambda: self._pick(self.fd)); r.addWidget(b)
        b = QPushButton('＋ 開這個入口'); b.clicked.connect(self._add); r.addWidget(b); v.addLayout(r)
        self.tb = QTableWidget(0, 5); self.tb.setHorizontalHeaderLabels(['名字', '狀態', '資料夾', '手機用的埠', '']); self.tb.verticalHeader().setVisible(False)
        self.tb.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tb.setSelectionBehavior(QAbstractItemView.SelectRows); self.tb.setSelectionMode(QAbstractItemView.SingleSelection)
        h = self.tb.horizontalHeader(); h.setSectionResizeMode(2, QHeaderView.Stretch); v.addWidget(self.tb, 1)
        r = QHBoxLayout()
        for txt, fn in (('📱 打開手機網址（設定 Tailscale＋複製）', self._ts), ('⏯ 打開／關掉', self._toggle), ('✏ 改名字', self._rename), ('🔑 換 PIN', self._repin), ('📁 換資料夾', self._refolder), ('🗑 刪掉', self._rm)):
            b = QPushButton(txt); b.clicked.connect(fn); r.addWidget(b)
        r.addStretch(1); v.addLayout(r)
        self.done.connect(self._ts_done)
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(3000); self.refresh(True)

    def _pick(self, ed):
        p = QFileDialog.getExistingDirectory(self, '選資料夾', ed.text() or '')
        if p: ed.setText(os.path.normpath(p))
        return p

    def _cur(self):
        i = self.tb.currentRow(); R = PT.view(self.E)['rows']
        if i < 0 or i >= len(R): QMessageBox.information(self, '手機入口', '先在上面點選一個入口'); return None
        return R[i]

    def _msg(self, r):
        if r.get('message'): self.win.msg(r['message'])
        if not r.get('ok') and r.get('message'): QMessageBox.warning(self, '手機入口', r['message'])
        self.refresh(True)

    def _apply(self):
        import sys
        f = next((getattr(m, 'portals_apply') for m in list(sys.modules.values()) if m is not None and callable(getattr(m, 'portals_apply', None))), None)
        try: f() if f else PT.apply(self.E)
        except Exception: PT.apply(self.E)

    def _add(self):
        r = PT.add(self.E, self.nm.text(), self.fd.text(), self.pin.text(), self.col.currentData()); self._apply()
        if r.get('ok'): self.nm.clear(); self.pin.clear(); self.fd.clear()
        self._msg(r)

    def _toggle(self):
        p = self._cur()
        if p: self._msg(PT.edit(self.E, p['id'], on=not p['on'])); self._apply()

    def _rename(self):
        p = self._cur()
        if not p: return
        t, ok = QInputDialog.getText(self, '改名字', '新的名字', text=p['name'])
        if ok and t.strip(): self._msg(PT.edit(self.E, p['id'], name=t.strip()))

    def _repin(self):
        p = self._cur()
        if not p: return
        t, ok = QInputDialog.getText(self, '換 PIN', '新的 PIN（換了每支手機都要重新登入）', QLineEdit.Password)
        if ok and t: self._msg(PT.edit(self.E, p['id'], pin=t))

    def _refolder(self):
        p = self._cur()
        if not p: return
        f = QFileDialog.getExistingDirectory(self, '換成哪個資料夾', p['folder'] or '')
        if f: self._msg(PT.edit(self.E, p['id'], folder=os.path.normpath(f)))

    def _rm(self):
        p = self._cur()
        if p and QMessageBox.question(self, '手機入口', f'關掉並刪除「{p["name"]}」？（資料夾裡的東西不會動）') == QMessageBox.Yes: self._msg(PT.remove(self.E, p['id']))

    def _ts(self):
        p = self._cur()
        if not p: return
        self.win.msg('設定 Tailscale 中…（第一次可能要 10～30 秒）', 30000)
        threading.Thread(target=lambda: self.done.emit(PT.tailscale_on(self.E, p['id'])), daemon=True).start()

    def _ts_done(self, r):
        if r.get('ok') and r.get('url'):
            QGuiApplication.clipboard().setText(r['url'])
            QMessageBox.information(self, '手機入口', f'好了！網址已複製：\n\n{r["url"]}\n\n用手機（Tailscale 開著）打開 → 輸入這個入口的 PIN → 「加到主畫面」就變成一個 App。')
        else: QMessageBox.warning(self, '手機入口', 'Tailscale 設定沒成功：\n' + (r.get('message') or ''))

    def refresh(self, force=False):
        if not self.isVisible() and not force: return
        R = PT.view(self.E)['rows']; sig = str(R)
        if sig == self._sig and not force: return
        self._sig = sig; cur = self.tb.currentRow(); self.tb.setRowCount(len(R))
        for i, p in enumerate(R):
            st = ('● 開著' if p['running'] else '⚠ 沒開起來' + (f'：{p["err"]}' if p['err'] else '')) if p['on'] else '○ 關著'
            vals = [p['name'], st, p['folder'] + ('' if p['here'] else '（現在不在）'), f"本機 {p['port']}／手機 :{p['https']}", '']
            for j, x in enumerate(vals):
                it = QTableWidgetItem(x)
                if j == 0: it.setForeground(QColor(p['color'] or '#45d483'))
                self.tb.setItem(i, j, it)
        if 0 <= cur < len(R): self.tb.selectRow(cur)
