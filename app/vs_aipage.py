"""🧠 AI 找照片：電腦版畫面（V0.7.18）. 做事都在 vs_ai（手機同一套）."""
import os, threading, time

from PySide6.QtCore import Qt, QTimer, QSize, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
                               QProgressBar, QComboBox, QLineEdit, QListWidget, QListWidgetItem, QCheckBox, QMenu, QFrame, QListView, QMessageBox, QInputDialog, QSlider, QTreeWidget, QTreeWidgetItem, QSplitter)
from PySide6.QtGui import QPixmap, QIcon, QGuiApplication, QDesktopServices, QImage
from PySide6.QtCore import QUrl

import vs_ai as A


def _fb(b):
    b = float(b or 0)
    return f'{b / 1e9:.2f} GB' if b >= 1e9 else f'{b / 1e6:.0f} MB'


class AiPage(QWidget):
    done = Signal(object, object)
    gotS = Signal(object)                                                          # V0.8.24 讀狀態改在背景（以前每秒在畫面那條線讀，影片多時整個程式「沒有回應」）                                                  # 背景做完 → 回到畫面

    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng; self.res = {}; self.busy = False; self.lastq = ''
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        b2 = QFrame(); b2.setObjectName('b2ban'); b2.setStyleSheet('QFrame#b2ban{border:1px solid #ff9f43;border-radius:10px;background:rgba(255,159,67,.10)}'); hb = QHBoxLayout(b2); hb.setContentsMargins(10, 6, 10, 6)   # V0.8.79 🧠 AI 大腦 2.0 入口
        lb = QLabel('<b style="color:#ff9f43">🧠 AI 大腦 2.0</b>　照片＋影片一起找（新版，跟手機同一個畫面）'); lb.setTextFormat(Qt.RichText); hb.addWidget(lb, 1)
        bo = QPushButton('🧠 打開 AI 大腦 2.0'); bo.setStyleSheet('QPushButton{background:#ff9f43;color:#111;font-weight:700;border-radius:8px;padding:6px 12px}'); hb.addWidget(bo)
        bo.clicked.connect(self._open_b2); v.addWidget(b2)
        t = QLabel('🧠 AI 大腦 1.0（舊）'); t.setStyleSheet('font-size:20px;font-weight:700;color:#ff7eb6'); v.addWidget(t)
        n = QLabel('打字就找照片：「聖誕節」「狗狗」「海邊」「生日蛋糕」；或拿一張照片「找像這張的」。找到的勾一勾，一次複製／搬到一個資料夾（走 🚛 穩定搬檔）。'
                   '<br><span style="color:#8a96a8">全部在你自己的電腦上跑（顯示卡 DirectML），照片不會上傳。</span>')
        n.setWordWrap(True); n.setTextFormat(Qt.RichText); v.addWidget(n)
        # ① 安裝＋模型
        self.setup = QFrame(); self.setup.setStyleSheet('QFrame#aiset{border:1px solid rgba(127,127,127,.35);border-radius:10px}'); self.setup.setObjectName('aiset'); v.addWidget(self.setup)
        sv = QVBoxLayout(self.setup); sv.setContentsMargins(10, 8, 10, 8)
        r = QHBoxLayout(); sv.addLayout(r)
        self.l_inst = QLabel(''); self.l_inst.setWordWrap(True); r.addWidget(self.l_inst, 1)
        self.b_quick = QPushButton('⚡ 一鍵開始'); self.b_quick.setToolTip('裝元件 → 下載建議模型（XLM-R 基本）＋人臉 → 建索引 → 找臉；做過的會跳過'); self.b_quick.setStyleSheet('QPushButton{background:#2f9bff;color:white;font-weight:700;padding:6px 14px;border-radius:8px}')
        self.b_quick.clicked.connect(lambda: (self.win.msg(A.quick(self.E).get('message', ''), 10000), self.refresh(True))); r.addWidget(self.b_quick)
        self.b_inst = QPushButton('① 一鍵安裝 AI 元件（約 300 MB）'); self.b_inst.clicked.connect(self._install); r.addWidget(self.b_inst)
        self.cpu = QCheckBox('不用顯示卡（只用 CPU）'); self.cpu.toggled.connect(lambda on: (self.E.cfg.set('ai_cpu', bool(on)), A.shutdown(self.E))); r.addWidget(self.cpu)
        h = QLabel('② 模型（勾「用」＝建索引、搜尋都用它；可以勾好幾個，按「⚡ 比一比」看哪個又快又準）'); h.setStyleSheet('font-weight:700;margin-top:4px'); sv.addWidget(h)
        self.tb = QTableWidget(0, 7); self.tb.setHorizontalHeaderLabels(['用', '模型', '語言', '等級', '大小', '狀態', '']); self.tb.verticalHeader().hide()
        self.tb.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tb.setSelectionMode(QAbstractItemView.NoSelection)
        hh = self.tb.horizontalHeader(); hh.setSectionResizeMode(QHeaderView.ResizeToContents); hh.setSectionResizeMode(5, QHeaderView.Stretch)
        self.tb.setMinimumHeight(220); sv.addWidget(self.tb); self.tb.cellClicked.connect(self._cell)
        r2 = QHBoxLayout(); sv.addLayout(r2)
        self.b_bench = QPushButton('⚡ 比一比（下載好的模型：載入多久、每秒幾張）'); self.b_bench.clicked.connect(self._bench); r2.addWidget(self.b_bench)
        self.l_bench = QLabel(''); self.l_bench.setWordWrap(True); self.l_bench.setTextFormat(Qt.RichText); r2.addWidget(self.l_bench, 1)
        self.b_fold = QPushButton('▲ 收起設定'); self.b_fold.clicked.connect(lambda: self._fold(not self.tb.isHidden())); r2.addWidget(self.b_fold)
        # ③ 資料夾＋索引
        r = QHBoxLayout(); v.addLayout(r)
        self.l_fold = QLabel(''); self.l_fold.setWordWrap(True); r.addWidget(self.l_fold, 1)
        for tx, fn in (('＋ 加資料夾', self._addf), ('清掉', self._clrf)):
            b = QPushButton(tx); b.clicked.connect(fn); r.addWidget(b)
        self.b_idx = QPushButton('🔄 建／更新索引'); self.b_idx.setStyleSheet('QPushButton{background:#ff7eb6;color:#111;font-weight:700;padding:6px 14px;border-radius:8px}'); self.b_idx.clicked.connect(self._index); r.addWidget(self.b_idx)
        self.c_ip = QCheckBox('照片'); self.c_iv = QCheckBox('影片'); K_ = self.E.cfg.get('ai_idx') or ['photo']; self.c_ip.setChecked('photo' in K_); self.c_iv.setChecked('video' in K_)   # V0.7.37 一顆建索引：勾哪些就建哪些
        self.c_iv.setToolTip('影片用 SortCut 做好的預覽圖（每部挑 10 張）')
        for c_ in (self.c_ip, self.c_iv): c_.toggled.connect(lambda _on: self.E.cfg.set('ai_idx', [k for k, c2 in (('photo', self.c_ip), ('video', self.c_iv)) if c2.isChecked()])); r.addWidget(c_)
        self.b_vid = self.c_iv
        self.b_stop = QPushButton('⏹'); self.b_stop.clicked.connect(lambda: A.index_stop(self.E)); r.addWidget(self.b_stop)
        self.auto = QCheckBox('每天凌晨 3 點自動更新（新照片、人臉）'); self.auto.setChecked(bool(self.E.cfg.get('ai_auto'))); self.auto.toggled.connect(lambda on: self.E.cfg.set('ai_auto', bool(on))); r.addWidget(self.auto)
        self.mix = QCheckBox('混合找'); self.mix.setToolTip('HotZone 的作法：路徑／檔名有同義字（聖誕節 → christmas、xmas…）、或節日期間拍的照片加分'); self.mix.setChecked(self.E.cfg.get('ai_mix') is not False); self.mix.toggled.connect(lambda on: self.E.cfg.set('ai_mix', bool(on))); r.addWidget(self.mix)
        try: A.start_auto(self.E)
        except Exception: pass
        self.bar = QProgressBar(); self.bar.setTextVisible(True); self.bar.setMaximumHeight(16); v.addWidget(self.bar)
        self.l_idx = QLabel(''); self.l_idx.setStyleSheet('color:#8a96a8'); v.addWidget(self.l_idx)
        # ④ 搜尋
        r = QHBoxLayout(); v.addLayout(r)
        self.q = QLineEdit(); self.q.setPlaceholderText('🔍 打要找的：聖誕節、狗狗、海邊、生日蛋糕、穿紅衣服的小孩…'); self.q.returnPressed.connect(self._search); self.q.setMinimumHeight(34); r.addWidget(self.q, 1)
        self._qt = QTimer(self); self._qt.setSingleShot(True); self._qt.timeout.connect(self._auto); self.q.textChanged.connect(lambda _t: self._qt.start(700))   # V0.7.29 打字就找；清空＝列出全部
        b = QPushButton('🔍 找'); b.clicked.connect(self._search); r.addWidget(b)
        self.fd = QComboBox(); self.fd.setToolTip('只找這個資料夾'); self.fd.setMaximumWidth(220); r.addWidget(self.fd); self._fdsig = None
        self.k_p = QPushButton('📷 照片'); self.k_v = QPushButton('🎞 影片')   # V0.7.38 兩顆開關：亮的就找（兩顆都亮＝照片＋影片），不再有「全部」
        for b_ in (self.k_p, self.k_v): b_.setCheckable(True); b_.setToolTip('亮的就找；兩顆都亮＝照片跟影片一起找'); r.addWidget(b_)
        self.k_p.setChecked(True)
        self.k_p.toggled.connect(lambda on: on or self.k_v.isChecked() or self.k_p.setChecked(True)); self.k_v.toggled.connect(lambda on: on or self.k_p.isChecked() or self.k_p.setChecked(True))
        b = QPushButton('🖼 以圖搜圖…'); b.setToolTip('選一張照片（不一定要在索引裡），找長得像的'); b.clicked.connect(self._byfile); r.addWidget(b)
        self.b_pid = QPushButton(''); self.b_pid.setVisible(False); self.b_pid.setToolTip('打字找的時候只找這個人的照片；按一下取消'); self.b_pid.clicked.connect(lambda: self._set_pid(None)); r.addWidget(self.b_pid); self.pid = None
        self.mc = QComboBox(); self.mc.setToolTip('好幾個模型時：看哪一個的結果'); self.mc.currentIndexChanged.connect(lambda _i: self._show()); r.addWidget(self.mc)
        self.hist = QHBoxLayout(); v.addLayout(self.hist)
        # ⑤ 人臉（V0.7.19）
        r = QHBoxLayout(); v.addLayout(r)
        self.b_face = QPushButton('👤 找人臉、分人'); self.b_face.setToolTip('索引裡的照片：找出每一張臉，同一個人放一起；之後取名字、分類（家人、朋友…）'); self.b_face.clicked.connect(self._faces); r.addWidget(self.b_face)
        self.b_fstop = QPushButton('⏹'); self.b_fstop.clicked.connect(lambda: A.faces_stop(self.E)); r.addWidget(self.b_fstop)
        self.kind = QComboBox(); self.kind.addItems(['全部的人'] + A.KINDS); self.kind.currentIndexChanged.connect(lambda _i: self._people()); r.addWidget(self.kind)
        self.l_face = QLabel(''); self.l_face.setStyleSheet('color:#8a96a8'); r.addWidget(self.l_face, 1)
        self.ppl = QListWidget(); self.ppl.setViewMode(QListView.IconMode); self.ppl.setFlow(QListView.LeftToRight); self.ppl.setWrapping(False); self.ppl.setIconSize(QSize(72, 72)); self.ppl.setGridSize(QSize(92, 112))
        self.ppl.setFixedHeight(132); self.ppl.setMovement(QListView.Static); self.ppl.itemClicked.connect(self._pick_person); self.ppl.setContextMenuPolicy(Qt.CustomContextMenu); self.ppl.customContextMenuRequested.connect(self._pmenu)
        self.ppl.setVisible(False); v.addWidget(self.ppl); self._fsig = None
        rr = QHBoxLayout(); v.addLayout(rr); self.l_res = QLabel(''); rr.addWidget(self.l_res, 1)
        rr.addWidget(QLabel('至少多像')); self.sim = QSlider(Qt.Horizontal); self.sim.setRange(0, 90); self.sim.setFixedWidth(160); self.sim.setToolTip('往右＝只留比較像的（0＝全部列出）')
        self.sim.setValue(int(self.E.cfg.get('ai_minsim') or 0)); self.sim.valueChanged.connect(lambda x: (self.E.cfg.set('ai_minsim', int(x)), self._show())); rr.addWidget(self.sim)
        self.grid = QListWidget(); self.grid.setViewMode(QListView.IconMode); self.grid.setIconSize(QSize(180, 180)); self.grid.setGridSize(QSize(196, 214)); self.grid.setResizeMode(QListView.Adjust)
        self.grid.setMovement(QListView.Static); self.grid.setSelectionMode(QAbstractItemView.ExtendedSelection); self.grid.setUniformItemSizes(True); self.grid.setWordWrap(True)
        self.grid.itemDoubleClicked.connect(lambda it: self._open(it.data(Qt.UserRole)['p'])); self.grid.setContextMenuPolicy(Qt.CustomContextMenu); self.grid.customContextMenuRequested.connect(self._menu)
        self.grid.itemSelectionChanged.connect(self._selmsg)
        self.ftree = QTreeWidget(); self.ftree.setHeaderLabels(['📁 資料夾', '張數', '大小', '拍攝']); self.ftree.setMinimumWidth(240)   # V0.7.29 資料夾一層一層：點哪個＝只看那裡、打字只找那裡
        self.ftree.header().setSectionResizeMode(0, QHeaderView.Stretch)
        for c_ in (1, 2, 3): self.ftree.header().setSectionResizeMode(c_, QHeaderView.ResizeToContents)
        self.ftree.itemExpanded.connect(self._fexp); self.ftree.itemClicked.connect(self._fpick); self.scope = None; self._ftsig = None
        sp = QSplitter(Qt.Horizontal); sp.addWidget(self.ftree); sp.addWidget(self.grid); sp.setStretchFactor(1, 1); sp.setSizes([300, 900]); v.addWidget(sp, 1)
        self.grid.verticalScrollBar().valueChanged.connect(lambda v_: self.b_more.isVisible() and v_ >= self.grid.verticalScrollBar().maximum() - 200 and not getattr(self, '_moring', False) and (setattr(self, '_moring', True), self.b_more.click()))   # 捲到底自動再列
        self.b_more = QPushButton('⬇ 再多列 300 張'); self.b_more.setVisible(False); self.b_more.clicked.connect(lambda: self._list(len(((self.res.get('📷') or {}).get('rows')) or []))); v.addWidget(self.b_more)
        r = QHBoxLayout(); v.addLayout(r)
        for tx, fn in (('全選', self.grid.selectAll), ('全不選', self.grid.clearSelection)):
            b = QPushButton(tx); b.clicked.connect(fn); r.addWidget(b)
        self.l_sel = QLabel(''); r.addWidget(self.l_sel, 1)
        self.b_cp = QPushButton('📁 選的複製到…'); self.b_cp.clicked.connect(lambda: self._classify('copy')); r.addWidget(self.b_cp)
        self.b_jpg = QPushButton('🖼 送去 JPG 快速分類'); self.b_jpg.setToolTip('選的照片排成一排，用 JPG 快速分類一張一張分（按數字鍵）'); self.b_jpg.clicked.connect(self._to_jpg); r.addWidget(self.b_jpg)
        self.b_mv = QPushButton('🚚 選的搬到…'); self.b_mv.clicked.connect(lambda: self._classify('move')); r.addWidget(self.b_mv)
        self.done.connect(self._done); self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1000); self._sig = None
        self.refresh(force=True)

    # ------------------------------------------------------------ 背景

    def _open_b2(self):
        """V0.8.79 電腦版打開 AI 大腦 2.0：用瀏覽器開本機的手機網頁（跟手機一模一樣；第一次要輸入 PIN）."""
        try:
            if not self.E.cfg.get('web_on'): QMessageBox.information(self, 'AI 大腦 2.0', '要先在「設定 → 手機網頁」打開「開啟手機網頁」，2.0 的畫面在那裡。'); return
            QDesktopServices.openUrl(QUrl(f"http://127.0.0.1:{int(self.E.cfg.get('web_port') or 8461)}/#tool/b2"))
        except Exception as ex: QMessageBox.warning(self, 'AI 大腦 2.0', f'打不開：{ex}')
    def _bg(self, tag, fn, *a, **k):
        if self.busy and tag in ('search', 'bench'): return
        if tag in ('search', 'bench'): self.busy = True
        def run():
            try: r = fn(*a, **k)
            except Exception as ex: r = {'ok': False, 'message': f'{type(ex).__name__}: {ex}'}
            self.done.emit(tag, r)
        threading.Thread(target=run, name='AiUi', daemon=True).start()

    def _done(self, tag, r):
        if tag in ('search', 'bench'): self.busy = False
        if tag == 'search' and getattr(self, '_pendq', False): self._pendq = False; QTimer.singleShot(0, self._auto)
        if tag == 'fkids' and isinstance(r, tuple):
            it, rr = r
            try:
                if it.childCount() == 1 and it.child(0).data(0, Qt.UserRole) is None: it.takeChild(0)
                self._fadd(it, rr.get('dirs') or [])
                if rr.get('here'): it.setToolTip(0, f"{it.toolTip(0)}\n這一層直接放的照片：{rr['here']:,} 張（{_fb(rr.get('here_b') or 0)}）")
            except RuntimeError: pass
            return
        if not isinstance(r, dict): return
        if tag == 'search':
            if not r.get('ok'): self.l_res.setText('✖ ' + str(r.get('message') or '')); return
            self.res = r.get('res') or {}; cur = self.mc.currentText(); self.mc.blockSignals(True); self.mc.clear(); self.mc.addItems(list(self.res)); self.mc.setVisible(len(self.res) > 1)
            if cur in self.res: self.mc.setCurrentText(cur)
            self.mc.blockSignals(False); self._ms = r.get('ms'); self._show(); self._hist()
        elif tag == 'bench':
            if not r.get('ok'): self.l_bench.setText('✖ ' + str(r.get('message') or '')); return
            L = []
            for o in r.get('rows') or []:
                lab = A.INFO.get(o['model'], (0, o['model']))[1]
                L.append(f"<b>{lab}</b>：" + (f"✖ {o['error']}" if o.get('error') else f"載入 {o.get('load_s')} 秒・<b>{o.get('img_s')} 張/秒</b>・打字 {o.get('text_ms')} ms・{o.get('provider')}"))
            self.l_bench.setText('<br>'.join(L) + f"<br><span style='color:#8a96a8'>（用 {r.get('n')} 張照片測；準不準：同一句話各模型找一次，看哪個前面比較對）</span>")
        elif tag == 'people':
            self.ppl.clear(); L = r.get('rows') or []; self.ppl.setVisible(bool(L))
            for p in L:
                it = QListWidgetItem(f"{p['name'] or '？'}\n{p['n']} 張"); it.setData(Qt.UserRole, p); it.setToolTip((p['kind'] + '・' if p['kind'] else '') + '點一下看他的照片；右鍵取名字、分類')
                try:
                    b = A.face_thumb(self.E, p['cover'])
                    if b: pm = QPixmap(); pm.loadFromData(b); it.setIcon(QIcon(pm))
                except Exception: pass
                self.ppl.addItem(it)
        elif tag == 'list':
            self._moring = False
            if not r.get('ok'): self.l_res.setText('✖ ' + str(r.get('message') or '')); return
            if not r.get('off') and not r.get('n') and self._kind() == 'photo' and not self.k_v.isChecked():   # V0.8.38 這裡沒照片：自動把 🎞 影片打開再列一次（跟手機一樣）
                self.k_v.setChecked(True); self._list(0); return
            old = ((self.res.get('📷') or {}).get('rows') or []) if r.get('off') else []
            self.res = {'📷': {'rows': old + (r.get('rows') or []), 'n': r.get('n', 0), 'list': True}}; self.lastq = ''
            if old and self.grid.count() == len(old):                          # 再多列：接在後面加，不整個重畫（捲動位置不跳）
                R_ = self.res['📷']; i0 = self.grid.count()
                for x in r.get('rows') or []:
                    it = QListWidgetItem(os.path.basename(x['p'])); it.setData(Qt.UserRole, x); it.setToolTip(x['p']); self.grid.addItem(it)
                self.b_more.setVisible(len(R_['rows']) < (R_.get('n') or 0)); self.l_res.setText(f"📷 全部照片：列出 {len(R_['rows']):,}／{R_.get('n', 0):,} 張（新拍的在前）　打字就開始找")
                self._thgen = getattr(self, '_thgen', 0) + 1; self._thi = i0; QTimer.singleShot(0, lambda g=self._thgen: self._thumb_tick(g)); return
            self.mc.blockSignals(True); self.mc.clear(); self.mc.addItems(['📷']); self.mc.setVisible(False); self.mc.blockSignals(False); self._ms = 0; self._show()
        elif tag == 'froots':
            cur = self.scope; self.ftree.clear(); al = QTreeWidgetItem(['📷 全部']); al.setData(0, Qt.UserRole, ''); self.ftree.addTopLevelItem(al)
            self._fadd(None, r.get('dirs') or [])
            if len(r.get('dirs') or []) == 1: self.ftree.topLevelItem(1).setExpanded(True)
        elif tag == 'person':
            self.res = {'👤': {'rows': r.get('rows') or [], 'n': len(r.get('rows') or [])}}; self.mc.blockSignals(True); self.mc.clear(); self.mc.addItems(['👤']); self.mc.setVisible(False); self.mc.blockSignals(False); self._ms = 0; self._show()
        elif r.get('message'):
            try: self.win.msg(('' if r.get('ok', True) else '✖ ') + str(r['message']), 8000)
            except Exception: pass

    # ------------------------------------------------------------ 畫面
    def refresh(self, force=False):
        if not force and not self.isVisible(): return
        if getattr(self, '_sbusy', False) and time.time() - getattr(self, '_st0', 0) < 60: return
        if not getattr(self, '_gconn', False): self._gconn = True; self.gotS.connect(self._applyS)
        self._sbusy = True; self._st0 = time.time()

        def job():
            try: S = A.state(self.E)
            except Exception as ex: S = {'_err': str(ex)}
            self.gotS.emit(S)
        threading.Thread(target=job, name='AiState', daemon=True).start()

    def _applyS(self, S):
        self._sbusy = False
        if not S or S.get('_err'): self.l_inst.setText(f"讀不到狀態：{(S or {}).get('_err', '')}"); return
        I = S['inst']
        if I.get('run'): self.l_inst.setText('⏳ ' + str(I.get('msg') or '')); self.b_inst.setEnabled(False)
        elif S['installed']: self.l_inst.setText('✅ AI 元件裝好了' + (f"（{I.get('providers')}）" if I.get('providers') else '') + (f"<br>🎮 {S['gpu']['name']}：{S['gpu']['tip']}" if (S.get('gpu') or {}).get('name') else '') + (f"　<span style='color:#e5484d'>{S['werr']}</span>" if S.get('werr') else '')); self.b_inst.setText('重裝／更新'); self.b_inst.setEnabled(True)
        else: self.l_inst.setText((('✖ ' + I['msg']) if I.get('err') else '① 先裝 AI 元件：一份獨立的 Python＋onnxruntime（不會動到你電腦裡別的 Python）') + ('' if S['win'] else '（只有 Windows 能裝）')); self.b_inst.setEnabled(S['win'])
        self.b_quick.setEnabled(not S.get('quick') and S['win'] or bool(self.E.cfg.get('ai_py'))); self.b_quick.setText('⏳ 一鍵開始中…' if S.get('quick') else '⚡ 一鍵開始')
        self.l_inst.setTextFormat(Qt.RichText); self.cpu.blockSignals(True); self.cpu.setChecked(S['cpu']); self.cpu.blockSignals(False)
        sig = str([(m['name'], m['have'], m['on'], m['dl'].get('msg'), m['dl'].get('run'), m.get('speed')) for m in S['models']])
        if sig != self._sig:
            self._sig = sig; self.tb.setRowCount(len(S['models']))
            for i, m in enumerate(S['models']):
                c = QTableWidgetItem('☑' if m['on'] else ('☐' if m['have'] else '')); c.setTextAlignment(Qt.AlignCenter); self.tb.setItem(i, 0, c)
                it = QTableWidgetItem(m['label']); it.setToolTip(m['name'] + '\n' + m['note']); self.tb.setItem(i, 1, it)
                self.tb.setItem(i, 2, QTableWidgetItem(m['lang'])); self.tb.setItem(i, 3, QTableWidgetItem(m['tier']))
                self.tb.setItem(i, 4, QTableWidgetItem(_fb(m['bytes']) if m['bytes'] else f"約 {m['mb'] / 1000:.1f} GB"))
                d = m['dl']; sp = m.get('speed') or {}
                spt = f"🖥 這台實測：每秒 {sp['img_s']} 張（{sp.get('gpu') or sp.get('prov') or ''}・{sp.get('how', '')}）" if sp.get('img_s') else ''
                st = d.get('msg') if d.get('run') or (d.get('msg') or '').startswith('✖') else (('✅ 有了' + ('　' + spt if spt else '　（還沒在這台量過：建索引或按「⚡ 比一比」就會記下來）')) if m['have'] else m['note'])
                it5 = QTableWidgetItem(st or ''); it5.setToolTip(m['note']); self.tb.setItem(i, 5, it5)
                self.tb.setItem(i, 6, QTableWidgetItem('⏳' if d.get('run') else ('🗑 刪掉' if m['have'] else '⬇ 下載')))
        elif any(m['dl'].get('run') for m in S['models']):
            for i, m in enumerate(S['models']):
                if m['dl'].get('run'): self.tb.item(i, 5).setText(m['dl'].get('msg') or '')
        F = S['folders']
        if F != self._fdsig:
            self._fdsig = list(F); cur = self.fd.currentText(); self.fd.blockSignals(True); self.fd.clear(); self.fd.addItems(['全部資料夾'] + F)
            if cur in F: self.fd.setCurrentText(cur)
            self.fd.blockSignals(False); self.fd.setVisible(False)
        self.l_fold.setText('③ 要找的資料夾：' + ('、'.join(F) if F else '<span style="color:#f0ad4e">還沒選（按「＋ 加資料夾」，例如 D:\\照片）</span>') + f"　・索引裡 {S['n_img']:,} 張照片" + (f"、{S.get('n_vid', 0):,} 部影片" if S.get('n_vid') else ''))
        self.l_fold.setTextFormat(Qt.RichText)
        ix = S['index']; run = bool(ix.get('run'))
        self.bar.setVisible(run); self.b_stop.setVisible(run); self.b_idx.setEnabled(not run); self.b_vid.setEnabled(not run and S['installed'])
        if run:
            if ix.get('stage') == 'scan': self.bar.setRange(0, 0); self.l_idx.setText(f"看有哪些照片… {ix.get('scan_n', 0):,} 張")
            else:
                tot = max(1, ix.get('total') or 1); self.bar.setRange(0, tot); self.bar.setValue(ix.get('done') or 0)
                eta = ix.get('eta'); self.l_idx.setText((f"⏸ {ix['hold']}　" if ix.get('hold') else '') + f"算特徵 {ix.get('done', 0):,}／{ix.get('total', 0):,} 張・{ix.get('rate', 0)} 張/秒" + (f"・還要約 {eta // 60} 分 {eta % 60} 秒" if eta else '') + f"　{os.path.basename(ix.get('cur') or '')}")
        else: self.l_idx.setText(ix.get('msg') or ('建好索引才能找（第一次比較久；之後只算新增、改過的）' if S['installed'] else ''))
        if not getattr(self, '_folded_once', False) and S['installed'] and any(m['have'] for m in S['models']): self._folded_once = True; self._fold(True)
        if not self.hist.count(): self._hist(S.get('hist'))
        fs_ = (tuple(S['folders']), bool((S.get('index') or {}).get('run')), self._kind())
        if fs_ != self._ftsig and S['installed']: self._ftsig = fs_; self._froots()
        if not self.res and not self.q.text().strip() and S['installed'] and S['n_img'] and not getattr(self, '_listed', False): self._listed = True; self._list(0)
        fx = S.get('faces') or {}; frun = bool(fx.get('run')); fm = S.get('face_model') or {}
        self.b_fstop.setVisible(frun); self.b_face.setEnabled(not frun and S['installed'] and S['n_img'] > 0)
        if frun: self.l_face.setText(f"👤 找臉 {fx.get('done', 0):,}／{fx.get('total', 0):,} 張・找到 {fx.get('n_face', 0):,} 張臉・{fx.get('rate', 0)} 張/秒")
        elif fm.get('dl', {}).get('run'): self.l_face.setText('⬇ 人臉模型 ' + str(fm['dl'].get('msg') or ''))
        else: self.l_face.setText(fx.get('msg') or ('第一次會下載人臉模型（約 190 MB）' if not fm.get('have') else ''))
        fs = (fx.get('msg'), frun)
        if fs != self._fsig and not frun and S['installed'] and fm.get('have'): self._fsig = fs; self._people()

    def _fold(self, hide):
        for w in (self.tb, self.b_bench, self.l_bench): w.setVisible(not hide)
        self.b_fold.setText('▼ 設定（安裝、模型、比一比）' if hide else '▲ 收起設定')

    def _hist(self, H=None):
        H = H if H is not None else (self.E.cfg.get('ai_hist') or [])
        while self.hist.count():
            w = self.hist.takeAt(0).widget()
            if w: w.deleteLater()
        if H: self.hist.addWidget(QLabel('🕘'))
        for q in (H or [])[:5]:                                                    # V0.7.37 最近 5 筆，每筆可以 ✕ 刪掉
            b = QPushButton(q); b.setStyleSheet('QPushButton{padding:2px 10px;border-radius:10px}'); b.clicked.connect(lambda _c=False, q=q: (self.q.setText(q), self._search())); self.hist.addWidget(b)
            x = QPushButton('✕'); x.setFixedWidth(24); x.setToolTip('刪掉這筆'); x.clicked.connect(lambda _c=False, q=q: (A.hist_del(self.E, q), self._hist())); self.hist.addWidget(x)
        self.hist.addStretch(1)

    def _show(self):
        m = self.mc.currentText() or (list(self.res)[0] if self.res else ''); R = (self.res.get(m) or {})
        rows = R.get('rows') or []; self.grid.clear(); n0 = len(rows); x_ = self.sim.value() / 100.0
        if rows and x_ > 0 and 'med' in R: top = rows[0]['s']; cut = R['med'] + (top - R['med']) * x_; rows = [r for r in rows if r['s'] >= cut]
        self.b_more.setVisible(bool(R.get('list')) and len(rows) < (R.get('n') or 0))
        if R.get('list'): self.l_res.setText(f"📷 全部照片：列出 {len(rows):,}／{R.get('n', 0):,} 張（新拍的在前）　打字就開始找"); self.l_res.setTextFormat(Qt.PlainText)
        else: self.l_res.setText((f"找「{self.lastq}」：" if self.lastq else '') + f"{len(rows)} 張" + (f"（滑桿藏掉 {n0 - len(rows)} 張）" if n0 > len(rows) else '') + f"（索引裡 {R.get('n', 0):,} 張・{self._ms} ms・{R.get('provider', '')}）" + (f"　{R['message']}" if R.get('message') else '') + '　雙擊打開、右鍵「找像這張的」')
        for x in rows:
            it = QListWidgetItem(f"{os.path.basename(x['p'])}" + (f"\n{x['s']:.3f}" if not R.get('list') else '') + (' ' + ''.join(c for c in x['why'] if c in '📁📅') if x.get('why') else '')); it.setData(Qt.UserRole, x); it.setToolTip(x['p'] + ('\n' + x['why'] if x.get('why') else ''))
            self.grid.addItem(it)
        self._selmsg(); self._thgen = getattr(self, '_thgen', 0) + 1; self._thi = 0; QTimer.singleShot(0, lambda g=self._thgen: self._thumb_tick(g))   # 縮圖一批一批補（6 萬張也不會卡）

    def _thumb_tick(self, gen):
        if gen != self._thgen: return
        n = self.grid.count(); i0 = self._thi; i1 = min(n, i0 + 48)
        if i0 >= n: return
        its = [self.grid.item(i) for i in range(i0, i1)]
        try: B = A.thumbs(self.E, [it.data(Qt.UserRole)['id'] for it in its])
        except Exception: B = {}
        for it in its:
            b = B.get(it.data(Qt.UserRole)['id'])
            if b: pm = QPixmap(); pm.loadFromData(b); it.setIcon(QIcon(pm))
        self._thi = i1; QTimer.singleShot(15, lambda: self._thumb_tick(gen))

    def _selmsg(self):
        n = len(self.grid.selectedItems()); self.l_sel.setText(f'選了 {n} 張' if n else '先選照片（Ctrl／Shift 多選，或「全選」）'); self.b_cp.setEnabled(n > 0); self.b_mv.setEnabled(n > 0); self.b_jpg.setEnabled(n > 0)

    # ------------------------------------------------------------ 動作
    def _install(self):
        r = A.install(self.E); self.win.msg(r.get('message', ''), 8000); self.refresh(True)

    def _cell(self, row, col):
        S = A.models(self.E); m = S[row] if row < len(S) else None
        if not m: return
        if col == 0 and m['have']:
            sel = [x['name'] for x in S if x['on'] and x['name'] != m['name']] + ([] if m['on'] else [m['name']]); A.set_models(self.E, sel)
        elif col == 6 and not m['dl'].get('run'):
            if m['have']:
                if QMessageBox.question(self, '刪掉模型', f"刪掉「{m['label']}」（{_fb(m['bytes'])}）？之後要用再下載。") != QMessageBox.Yes: return
                self._bg('rm', A.remove_model, self.E, m['name'])
            else:
                if not A.installed(self.E): self.win.msg('先按「① 一鍵安裝 AI 元件」', 6000); return
                r = A.download(self.E, m['name']); self.win.msg(r.get('message', ''), 8000)
        self._sig = None; self.refresh(True)

    def _bench(self):
        self.l_bench.setText('⚡ 比一比中…（每個模型都要載入一次，大模型要等一下）'); self._bg('bench', A.bench, self.E)

    def _addf(self):
        d = QFileDialog.getExistingDirectory(self, '要找照片的資料夾', '')
        if d: F = list(self.E.cfg.get('ai_folders') or []); F += [] if d in F else [d]; self.E.cfg.set('ai_folders', F); self.refresh(True)

    def _clrf(self): self.E.cfg.set('ai_folders', []); self.refresh(True)

    def _index(self):
        self._bg('idx', A.index_all, self.E); self.win.msg('🔄 建索引…', 4000)

    def _search(self):
        q = self.q.text().strip()
        if not q: return
        if self.busy: self._pendq = True; return                                 # 上一個還在找：找完再用最新打的字找一次
        self.lastq = q + (f'（{self.b_pid.text()[2:-2]}）' if self.pid else ''); self.l_res.setText(f'找「{q}」中…（第一次要載入模型，等幾秒）'); self._bg('search', A.search, self.E, text=q, **self._kw(), **({'pid': self.pid} if self.pid else {}))

    def _byfile(self):
        p, _f = QFileDialog.getOpenFileName(self, '以圖搜圖：選一張照片', '', '圖片 (*.jpg *.jpeg *.png *.webp *.bmp *.heic *.tif *.tiff)')
        if p: self.lastq = '像 ' + os.path.basename(p); self.l_res.setText('找像這張的…'); self._bg('search', A.search, self.E, path=p, **self._kw())

    def _like(self, x):
        self.lastq = '像 ' + os.path.basename(x['p']); self.l_res.setText('找像這張的…'); self._bg('search', A.search, self.E, iid=x['id'], **self._kw())

    def _open(self, p):
        try: os.startfile(p)
        except Exception as ex: self.win.msg(f'打不開：{ex}', 6000)

    def _menu(self, pos):
        it = self.grid.itemAt(pos)
        if not it: return
        x = it.data(Qt.UserRole); m = QMenu(self)
        m.addAction('🖼 找像這張的', lambda: self._like(x)); m.addAction('▶ 打開', lambda: self._open(x['p']))
        m.addAction('📂 在檔案總管顯示', lambda: __import__('core').explorer_select(x['p']))
        m.addAction('🌐 以圖搜圖（Google／Bing，你自己貼上）', lambda: self._web(x['p']))
        if self.pid and self.lastq.startswith('👤'):
            ids = [i.data(Qt.UserRole)['id'] for i in self.grid.selectedItems()] or [x['id']]
            m.addAction(f'🚫 這 {len(ids)} 張不是 {self.b_pid.text()[2:-2]}', lambda: (self._bg('not', A.not_person, self.E, self.pid, ids), [self.grid.takeItem(self.grid.row(i)) for i in list(self.grid.selectedItems()) or [it]]))
        m.exec(self.grid.mapToGlobal(pos))

    def _classify(self, mode):
        P = [it.data(Qt.UserRole)['p'] for it in self.grid.selectedItems()]
        if not P: return
        d = QFileDialog.getExistingDirectory(self, ('複製' if mode == 'copy' else '搬') + f' {len(P)} 張照片到…', '')
        if not d: return
        r = A.classify(self.E, P, d, mode, note=f'🧠 {self.lastq}'); self.win.msg(r.get('message', ''), 8000)

    # ------------------------------------------------------------ 人臉
    def _faces(self):
        if not A.have_model(self.E, A.FACE[0]):
            r = A.download(self.E, A.FACE[0]); self.win.msg(r.get('message', '') + '；下載好再按一次', 8000); return
        r = A.faces(self.E); self.win.msg(r.get('message', ''), 8000); self.refresh(True)

    def _people(self):
        k = self.kind.currentText(); self._bg('people', A.people, self.E, '' if k == '全部的人' else k)

    def _pick_person(self, it):
        p = it.data(Qt.UserRole); self._set_pid(p); self.lastq = '👤 ' + (p['name'] or f"第 {p['id']} 個人"); self.l_res.setText('讀照片…'); self._bg('person', A.person, self.E, p['id'])

    def _pmenu(self, pos):
        it = self.ppl.itemAt(pos)
        if not it: return
        p = it.data(Qt.UserRole); m = QMenu(self)
        m.addAction('✏ 取名字…（取一樣的名字＝合併成同一個人）', lambda: self._rename(p))
        km = m.addMenu('🏷 分類')
        for k in A.KINDS: km.addAction(('✔ ' if p['kind'] == k else '') + k, lambda k=k: self._bg('name', A.name_person, self.E, p['id'], p['name'], k))
        m.addAction('🌐 以圖搜圖：這個人是誰？（複製他的臉 → 網頁貼上）', lambda: self._web_face(p))
        m.addAction('🙈 不要列出這個人', lambda: self._bg('name', A.name_person, self.E, p['id'], p['name'], None, True))
        m.exec(self.ppl.mapToGlobal(pos)); QTimer.singleShot(600, self._people)

    def _rename(self, p):
        n, ok = QInputDialog.getText(self, '取名字', '這個人叫什麼？（例如：媽媽、小明）', text=p['name'] or '')
        if ok: self._bg('name', A.name_person, self.E, p['id'], n.strip()); QTimer.singleShot(600, self._people)

    def _set_pid(self, p):
        self.pid = p['id'] if p else None; self.b_pid.setVisible(bool(p))
        if p: self.b_pid.setText(f"👤 {p['name'] or '這個人'} ✕"); self.q.setPlaceholderText(f"🔍 在 {p['name'] or '這個人'} 的照片裡找：聖誕節、海邊…")
        else: self.q.setPlaceholderText('🔍 打要找的：聖誕節、狗狗、海邊、生日蛋糕、穿紅衣服的小孩…')

    def _kind(self): p_, v_ = self.k_p.isChecked(), self.k_v.isChecked(); return 'all' if p_ and v_ else ('video' if v_ else 'photo')

    def _kw(self):
        k = {'kind': self._kind()}
        if self.scope: k['folder'] = self.scope
        return k

    # ------------------------------------------------------------ 以圖搜圖（網路，你自己按）
    ENGINES = [('Google 以圖搜圖', 'https://images.google.com/'), ('Bing 以圖搜圖', 'https://www.bing.com/visualsearch')]

    def _web_img(self, img):
        if img.isNull(): self.win.msg('讀不到這張圖', 6000); return
        QGuiApplication.clipboard().setImage(img)
        names = [n for n, _u in self.ENGINES]; i = 0
        try:
            from PySide6.QtWidgets import QInputDialog as QI
            n, ok = QI.getItem(self, '以圖搜圖', '圖已經複製好了。用哪個網站？（打開後在搜尋框按 Ctrl+V 貼上）', names, 0, False)
            if not ok: return
            i = names.index(n)
        except Exception: pass
        QDesktopServices.openUrl(QUrl(self.ENGINES[i][1])); self.win.msg('🌐 已打開網頁、圖已複製：在以圖搜圖的地方按 Ctrl+V 貼上', 10000)

    def _web(self, path):
        im = QImage(path)
        if not im.isNull() and max(im.width(), im.height()) > 1600: im = im.scaled(1600, 1600, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self._web_img(im)

    def _web_face(self, p):
        b = A.face_thumb(self.E, p['cover']); im = QImage()
        if b: im.loadFromData(b)
        self._web_img(im)

    def _to_jpg(self):
        P = [it.data(Qt.UserRole)['p'] for it in self.grid.selectedItems() if not it.data(Qt.UserRole).get('vt') and it.data(Qt.UserRole).get('frame') is None]
        if not P: self.win.msg('先選照片（影片不行）', 6000); return
        jp = getattr(self.win, 'jpgp', None)
        if jp is None or not hasattr(jp, 'start_paths'): self.win.msg('JPG 快速分類沒有載入', 6000); return
        r = jp.start_paths(P, f'🧠 {self.lastq}'); self.win.msg(r.get('message', ''), 8000)
        if r.get('ok'): self.win._page(75)

    def _auto(self):
        t = self.q.text().strip()
        if t: self._search()
        else: self._list(0)

    def _list(self, off=0):
        if not A.installed(self.E): return
        if not off: self.l_res.setText('📷 讀照片清單…')
        self._bg('list', A.list_all, self.E, off, 300, self._kind(), self._kw().get('folder') or '', self.pid)

    # ------------------------------------------------------------ 資料夾樹（V0.7.29）
    @staticmethod
    def _finfo(it, d):
        import time as _t
        it.setText(1, f"{d.get('n', 0):,}"); it.setText(2, _fb(d.get('b') or 0))
        a, b = d.get('t0'), d.get('t1')
        if a: x = _t.strftime('%Y/%m', _t.localtime(a)); y = _t.strftime('%Y/%m', _t.localtime(b or a)); it.setText(3, x if x == y else f'{x}～{y}')
        it.setData(0, Qt.UserRole, d.get('path') or '')

    def _froots(self):
        self._bg('froots', A.dirs, self.E, '', self._kind())

    def _fexp(self, it):
        p = it.data(0, Qt.UserRole)
        if p and it.childCount() == 1 and it.child(0).data(0, Qt.UserRole) is None: self._bg('fkids', lambda: (it, A.dirs(self.E, p, self._kind())))

    def _fadd(self, parent, D):
        for d in D:
            it = QTreeWidgetItem([('📁 ' + (d['name'].replace('\\', '/').rstrip('/').split('/')[-1] or d['name']))]); self._finfo(it, d); it.setToolTip(0, d['path'])
            ph = QTreeWidgetItem(['…']); ph.setData(0, Qt.UserRole, None); it.addChild(ph)
            (parent.addChild(it) if parent is not None else self.ftree.addTopLevelItem(it))

    def _fpick(self, it, _c=0):
        p = it.data(0, Qt.UserRole); self.scope = p or None
        self.q.setPlaceholderText(f"🔍 只在「{os.path.basename(p.rstrip(chr(92) + '/')) or p}」裡找：聖誕節、狗狗…" if p else '🔍 打要找的：聖誕節、狗狗、海邊、生日蛋糕、穿紅衣服的小孩…')
        self._auto()
