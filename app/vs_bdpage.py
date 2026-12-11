"""🔁 兩邊比對：電腦版畫面（V0.6.77）。比對、刪檔都在 vs_bdcmp（手機同一套）."""
import os, time

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView,
                               QAbstractItemView, QMessageBox, QInputDialog, QProgressBar, QComboBox, QLineEdit, QTreeWidget, QTreeWidgetItem, QCheckBox, QMenu)
from PySide6.QtGui import QColor, QBrush

K = {'same': ('✅', '右邊有（同名同大小）'), 'gone': ('🗑', '右邊以前有、已經刪掉的'), 'conv': ('🔄', '轉過檔（同資料夾同檔名）'), 'dir': ('📁', '右邊有這個資料夾'), 'only': ('❓', '只有左邊有'), 'diff': ('⚠', '名字大小一樣、內容不一樣')}
COL = {'same': '#2ecc71', 'gone': '#f0ad4e', 'conv': '#2f9bff', 'dir': '#a66cff', 'only': '#e5484d', 'diff': '#ff3fa4'}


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
        self.b_r2 = QPushButton('＋ 右邊再加一顆'); self.b_r2.setToolTip('右邊好幾顆硬碟一起比：任何一顆有就算有'); self.b_r2.clicked.connect(lambda: self._pick('right2')); r.addWidget(self.b_r2)   # V0.7.27
        r.addWidget(self.b_go)
        self.msg = QLabel(''); self.msg.setWordWrap(True); v.addWidget(self.msg)
        self.big = QLabel(''); self.big.setTextFormat(Qt.RichText); self.big.setWordWrap(True); v.addWidget(self.big)
        self.bar = QProgressBar(); self.bar.setRange(0, 1000); self.bar.setTextVisible(False); self.bar.setMaximumHeight(12); v.addWidget(self.bar)
        r2 = QHBoxLayout(); v.addLayout(r2)
        self.b_del = QPushButton('🗑 刪左邊「✅ 右邊有」的'); self.b_delg = QPushButton('＋ 連「🗑 以前刪掉的」也刪')
        self.b_del.setStyleSheet('QPushButton{background:#f0ad4e;color:#222;font-weight:700;padding:6px 14px;border-radius:8px}')
        self.b_delc = QPushButton('＋ 連「🔄 轉過檔」也刪'); self.b_delc.clicked.connect(lambda: self._del(True, True))
        r2.addWidget(self.b_del); r2.addWidget(self.b_delg); r2.addWidget(self.b_delc); r2.addStretch(1)
        self.b_tx = QPushButton('🚛 「只有左邊有」→ 排進穩定搬檔'); self.b_tx.setToolTip('左邊有、右邊沒有的，複製到右邊同樣的位置（用穩定搬檔排隊傳，不卡硬碟）')
        self.b_tx.clicked.connect(self._to_xfer); r2.addWidget(self.b_tx)
        r3 = QHBoxLayout(); v.addLayout(r3); r3.addWidget(QLabel('🌳 樹狀圖（大的在上面）　看：')); self.ck = {}      # V0.6.78 勾要看哪幾種、點資料夾展開、點兩下檔案打開
        for k, (a, b) in K.items():
            c = QCheckBox(f'{a} {b}'); c.setChecked(True); c.setStyleSheet(f'QCheckBox{{color:{COL[k]};font-weight:700}}'); c.toggled.connect(lambda _on: self.rebuild()); r3.addWidget(c); self.ck[k] = c
        r3.addStretch(1); self.b_csv = QPushButton('📤 匯出清單（CSV）'); r3.addWidget(self.b_csv); self.b_csv.clicked.connect(self._csv)
        self.b_vf = QPushButton('🔬 抽查內容（頭中尾）'); r3.addWidget(self.b_vf); self.b_vf.setToolTip('「✅ 右邊有」的每個檔讀頭、中、尾各 64 KB 跟右邊比（只讀）；不一樣的改成「⚠ 內容不一樣」，不會被刪')
        self.b_vf.clicked.connect(self._verify)
        self.b_dur = QPushButton('⏱ 比影片長度'); r3.addWidget(self.b_dur); self.b_dur.setToolTip('「🔄 轉過檔」的影片兩邊都讀影片長度（ffprobe），差 2 秒內＝同一部（只讀）')   # V0.7.09
        self.b_dur.clicked.connect(lambda: (lambda BD: (self.win.msg(BD.dur_check(self.E).get('message', ''), 4000), self.refresh(True)))(__import__('vs_bdcmp')))
        self.b_html = QPushButton('📄 存成網頁報告'); r3.addWidget(self.b_html); self.b_html.setToolTip('一頁 HTML：總表、每個資料夾、只有左邊有的清單；手機也看得懂、可以傳給別人')   # V0.7.15
        self.b_html.clicked.connect(self._html)
        import vs_bdcmp as BD_
        self.c_wk = QCheckBox('📅 每週自動比一次（結果有變才通知）'); self.c_wk.setChecked(BD_.weekly(self.E)['on']); r3.addWidget(self.c_wk)   # V0.7.27
        self.c_wk.toggled.connect(self._weekly)
        try: BD_.start_weekly(self.E)
        except Exception: pass
        self.b_rep = QPushButton('📚 之前的報告'); r3.addWidget(self.b_rep); self.b_rep.clicked.connect(self._reports)   # V0.6.92
        self.tr = QTreeWidget(); self.tr.setHeaderLabels(['名稱', '大小', '個數', '右邊對到的']); self.tr.setColumnWidth(0, 520); self.tr.setColumnWidth(1, 100); self.tr.setColumnWidth(2, 70)
        self.tr.setContextMenuPolicy(Qt.CustomContextMenu); self.tr.customContextMenuRequested.connect(self._menu)
        self.tr.itemExpanded.connect(self._expand); self.tr.itemDoubleClicked.connect(lambda it, _c: self._open(it, 'open')); v.addWidget(self.tr, 1)
        self.tr.setToolTip('點 ▸ 展開資料夾；點兩下檔案用電腦的預設程式打開；右鍵「在檔案總管顯示」')
        self.b_l.clicked.connect(lambda: self._pick('left')); self.b_r.clicked.connect(lambda: self._pick('right')); self.b_go.clicked.connect(self._go)
        self.b_del.clicked.connect(lambda: self._del(False)); self.b_delg.clicked.connect(lambda: self._del(True))
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1500); self._sig = None; self._tops = None

    def _to_xfer(self):
        import vs_bdcmp as BD
        p = BD.to_xfer_plan(self.E, ['only'])
        if not p.get('ok') or not p.get('n'): return self.win.msg(p.get('message') or '沒有「只有左邊有」的', 4000)
        if QMessageBox.question(self, '🚛 排進穩定搬檔', f"「❓ 只有左邊有」{p['n']:,} 個檔、{_fb(p['b'])}\n→ 複製到右邊同樣的位置（{p['right']}）\n\n右邊剩 {_fb(p['free']) if p['free'] is not None else '?'}"
                                + ('\n⚠ 放不下！' if p['short'] else '') + '\n\n左邊不動、右邊已經有同名同大小的會跳過。排進去？') != QMessageBox.Yes: return
        r = BD.to_xfer(self.E, ['only']); self.win.msg(r.get('message', ''), 5000)
        if r.get('ok'): self.win._page(77)

    def _verify(self):
        import vs_bdcmp as BD
        r = BD.verify(self.E); self.win.msg(r.get('message', ''), 4000); self.refresh(True)

    def _reports(self):
        """V0.6.92 之前的報告：選一份打開."""
        import vs_bdcmp as BD
        from PySide6.QtWidgets import QMenu
        R = BD.reports(self.E); m = QMenu(self)
        if not R: m.addAction('（還沒有，比完一次就會留一份）').setEnabled(False)
        for x in R:
            m.addAction(f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(x['t'] or 0))}　{x['pct_b']}%　{x['left']} ⇄ {x['right']}",
                        lambda rid=x['id']: (self.win.msg(BD.open_report(self.E, rid).get('message', ''), 4000), self.refresh(True)))
        m.exec(self.b_rep.mapToGlobal(self.b_rep.rect().bottomLeft()))

    def _c(self):
        return dict(self.E.cfg.get('bdcmp_ui') or {})

    def _pick(self, w):
        c = self._c(); d = QFileDialog.getExistingDirectory(self, '⬅ 左邊：舊資料包' if w == 'left' else '➡ 右邊：現在的硬碟', c.get(w) or '')
        if d and w == 'right2':
            R_ = [x for x in (c.get('right') or '').split(';') if x]; d = os.path.normpath(d)
            if d not in R_: R_.append(d)
            c['right'] = ';'.join(R_); self.E.cfg.set('bdcmp_ui', c); self.refresh(True); return
        if d: c[w] = os.path.normpath(d); self.E.cfg.set('bdcmp_ui', c); self.refresh(True)

    def _go(self):
        import vs_bdcmp as BD
        c = self._c()
        if not c.get('left') or not c.get('right'): return self.win.msg('左邊、右邊都要選', 4000)
        r = BD.start(self.E, c['left'], c['right']); self.win.msg(r.get('message', ''), 4000); self.refresh(True)

    def _del(self, g, c_=False):
        import vs_bdcmp as BD
        tp = ''
        if QMessageBox.question(self, '🗑 刪左邊', f"永久刪掉左邊{('「' + tp + '」裡') if tp else ''}{'「✅ 右邊有」「🗑 以前刪掉的」「🔄 轉過檔」' if c_ else '「✅ 右邊有」和「🗑 以前刪掉的」' if g else '「✅ 右邊有」'}的檔？\n\n"
                                '• 不經過資源回收筒（為了空出空間）\n• ✅ 的每個檔會順手抽查頭中尾跟右邊一樣才刪，對不上的留著\n• 「❓ 只有左邊有」的絕對不刪\n• 右邊完全不動') != QMessageBox.Yes: return
        if g:
            t, ok = QInputDialog.getText(self, '確定', '「🗑 以前刪掉的」右邊已經沒有了，刪了就真的沒了。確定請打：刪除')
            if not ok or t.strip() != '刪除': return self.win.msg('沒有刪', 3000)
        r = BD.delete(self.E, ['same', 'gone', 'conv'] if c_ else ['same', 'gone'] if g else ['same'], tp); self.win.msg(r.get('message', ''), 5000); self.refresh(True)

    def refresh(self, force=False):
        if not force and not self.isVisible(): return
        import vs_bdcmp as BD
        c = self._c()
        self.b_l.setText('⬅ 左邊：' + (c.get('left') or '選資料夾…')); self.b_r.setText('➡ 右邊：' + ((c.get('right') or '').replace(';', ' ＋ ') or '選硬碟…'))
        j = BD.view(self.E, '', '', 0, 1, '')
        D = j.get('del') or {}; busy = j.get('run') or D.get('run')
        self.msg.setText(('⏳ ' if j['run'] else '') + (j.get('msg') or '') + (('\n' + ('⏳ ' if D.get('run') else '') + D['msg']) if D.get('msg') else ''))
        self.b_go.setEnabled(not busy); self.b_vf.setEnabled(bool(j.get('tot')) and not busy); self.b_dur.setEnabled(bool((j.get('tot') or {}).get('conv', [0])[0]) and not busy); self.b_tx.setEnabled(bool((j.get('tot') or {}).get('only', [0])[0]) and not busy); self.b_del.setEnabled(bool(j.get('tot')) and not busy); self.b_delg.setEnabled(bool(j.get('tot')) and not busy and bool((j.get('tot') or {}).get('gone', [0])[0])); self.b_delc.setEnabled(bool(j.get('tot')) and not busy and bool((j.get('tot') or {}).get('conv', [0])[0]))
        if not j.get('tot'): self.big.setText(''); self.bar.setValue(0); return
        t = j['tot']; col = '#2ecc71' if j['pct_b'] >= 70 else '#f0ad4e'
        self.big.setText(f"<span style='font-size:30px;font-weight:800;color:{col}'>{j['pct_b']}%</span>　的容量右邊已經有（同名同大小）"
                         + ('　<b style="color:#2ecc71">✔ 超過七成</b>' if j['pct_b'] >= 70 else '')
                         + (f"<br>⏱ 轉過檔的 {j['dur']['n']:,} 部：長度一樣 <b style='color:#2ecc71'>{j['dur']['ok']:,}</b>" + (f"・<b style='color:#ff3fa4'>⚠ 不一樣 {j['dur']['bad']:,}</b>" if j['dur']['bad'] else '') + (f"・讀不到 {j['dur']['un']:,}" if j['dur']['un'] else '') if j.get('dur') else '')
                         + (f"<br>🔬 抽查內容：<b style='color:#2ecc71'>{j['vf']['ok']:,}</b> 個一樣（容量 <b>{j['vf']['pct_b']}%</b>）" + (f"・<b style='color:#ff3fa4'>⚠ {j['vf']['bad']:,} 個內容不一樣</b>" if j['vf']['bad'] else '') if j.get('vf') else '')
                         + f"<br><span style='color:#8a94a3'>數量 {j['pct_n']}%；連以前刪掉的 {j['pct_n_g']}%；再加 🔄 轉過檔 <b>{j.get('pct_n_c')}%</b>；再加 📁 有資料夾 {j.get('pct_n_d')}%</span><br>"
                         + '　'.join(f"{K[k][0]} {K[k][1]} <b>{t.get(k, [0, 0])[0]:,}</b> 個・{_fb(t.get(k, [0, 0])[1])}" for k in K)
                         + f"<br><span style='color:#8a94a3'>左邊 {j['nl']:,} 個・右邊 {j['nr']:,} 個・{j['left']} ⇄ {j['right']}・{time.strftime('%m/%d %H:%M', time.localtime(j.get('t') or 0))}</span>"
                         + (lambda P: f"<br>📈 比上次（{time.strftime('%m/%d', time.localtime(P['t'] or 0))}）：容量 <b style='color:{'#2ecc71' if j['pct_b'] >= P['pct_b'] else '#e5484d'}'>{j['pct_b'] - P['pct_b']:+.1f}%</b>・數量（含轉過檔）<b>{(j.get('pct_n_c') or 0) - (P.get('pct_n_c') or 0):+.1f}%</b>" if P else '')(j.get('prev')))
        self.bar.setValue(int(j['pct_b'] * 10)); self.b_del.setText(f"🗑 刪左邊「✅ 右邊有」的（{t['same'][0]:,} 個・{_fb(t['same'][1])}）")
        sig = (j.get('t'), j.get('nl'))
        if sig != self._sig or force: self._sig = sig; self.rebuild()

    def _kinds(self):
        return [k for k, c in self.ck.items() if c.isChecked()] or list(K)

    def _fill(self, parent, d):
        import vs_bdcmp as BD
        t = BD.tree(self.E, d, self._kinds())
        if not t.get('ok'): return
        for x in t['dirs']:
            it = QTreeWidgetItem(['📁 ' + x['name'], _fb(x['b']), f"{x['n']:,}", '']); it.setData(0, Qt.UserRole, ('d', x['rel']))
            v = x['tot']; a = x['b'] or 1; it.setToolTip(0, '　'.join(f"{K[k][0]} {v.get(k, [0, 0])[0]:,} 個・{100 * v.get(k, [0, 0])[1] / a:.0f}%" for k in K))
            if v['only'][1] / a > .5: it.setForeground(0, QBrush(QColor(COL['only'])))
            it.addChild(QTreeWidgetItem(['…'])); it.setChildIndicatorPolicy(QTreeWidgetItem.ShowIndicator)
            (parent.addChild(it) if parent is not None else self.tr.addTopLevelItem(it))
        for f in t['files']:
            it = QTreeWidgetItem([f'● {f[0]}', _fb(f[1]), '', f[3]]); it.setForeground(0, QBrush(QColor(COL[f[2]]))); it.setData(0, Qt.UserRole, ('f', f[4]))
            (parent.addChild(it) if parent is not None else self.tr.addTopLevelItem(it))
        if t['nfiles'] > len(t['files']):
            it = QTreeWidgetItem([f"…還有 {t['nfiles'] - len(t['files']):,} 個檔"]); (parent.addChild(it) if parent is not None else self.tr.addTopLevelItem(it))

    def rebuild(self):
        self.tr.clear(); self._fill(None, '')

    def _expand(self, it):
        d = it.data(0, Qt.UserRole)
        if not d or d[0] != 'd' or it.data(0, Qt.UserRole + 1): return
        it.setData(0, Qt.UserRole + 1, True); it.takeChildren(); self._fill(it, d[1])

    def _open(self, it, how):
        import vs_bdcmp as BD
        d = it.data(0, Qt.UserRole) if it else None
        if not d or d[0] != 'f': return
        r = BD.open_file(self.E, d[1], how); self.win.msg(r.get('message', ''), 3000)

    def _menu(self, pos):
        it = self.tr.itemAt(pos); d = it.data(0, Qt.UserRole) if it else None
        if not d or d[0] != 'f': return
        m = QMenu(self); m.addAction('🖥 打開', lambda: self._open(it, 'open')); m.addAction('📂 在檔案總管顯示', lambda: self._open(it, 'reveal')); m.exec(self.tr.viewport().mapToGlobal(pos))

    def _html(self):
        import vs_bdcmp as BD
        p, _f = QFileDialog.getSaveFileName(self, '📄 存成網頁報告', os.path.join(os.path.expanduser('~'), 'Desktop', f'兩邊比對報告_{time.strftime("%Y%m%d")}.html'), 'HTML (*.html)')
        if not p: return
        try:
            h = BD.html_report(self.E)
            if not h: return self.win.msg('先比對一次', 4000)
            open(p, 'w', encoding='utf-8').write(h); self.win.msg(f'📄 存好了：{p}', 5000)
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(p))
        except Exception as ex: self.win.msg(f'存不了：{ex}', 5000)

    def _csv(self):
        import vs_bdcmp as BD
        p, _f = QFileDialog.getSaveFileName(self, '📤 匯出清單', '兩邊比對.csv', 'CSV (*.csv)')
        if not p: return
        try: open(p, 'w', encoding='utf-8', newline='').write(BD.csv_text(self.E, self._kinds())); self.win.msg(f'📤 匯出好了：{p}', 5000)
        except Exception as ex: self.win.msg(f'匯出失敗：{ex}', 5000)


def _weekly_impl(self, on):
    import vs_bdcmp as BD_
    r = BD_.weekly_set(self.E, on)
    try: self.win.msg(r.get('message', ''), 8000)
    except Exception: pass
    if not r.get('ok'): self.c_wk.blockSignals(True); self.c_wk.setChecked(False); self.c_wk.blockSignals(False)


BdCmpPage._weekly = _weekly_impl
