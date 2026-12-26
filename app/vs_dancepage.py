"""💃 跳舞精華：電腦版畫面（V0.7.47）. 做事都在 vs_dance（手機同一套）."""
import os
import time

import threading

from PySide6.QtCore import Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QPainter, QColor, QPen
from PySide6.QtWidgets import (QMessageBox, QLineEdit, QGroupBox, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QSlider, QCheckBox, QTableWidget, QTableWidgetItem,
                               QHeaderView, QAbstractItemView, QProgressBar, QDoubleSpinBox, QSpinBox)

import vs_dance as DN


def _fb(b):
    b = float(b or 0)
    for u in ('B', 'KB', 'MB', 'GB', 'TB'):
        if b < 1024 or u == 'TB': return f'{b:.0f} {u}' if u == 'B' else f'{b:.1f} {u}'
        b /= 1024


def _esc(x): return str(x).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')      # 舊的 EXE 裡沒有 html 這個模組


def _sec(s):
    s = int(round(float(s or 0))); return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'


class DancePage(QWidget):
    got = Signal(object, bool)

    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng; self._sig = None; self._rows = []
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        t = QLabel('💃 跳舞精華'); t.setStyleSheet('font-size:20px;font-weight:700;color:#ff7eb6'); v.addWidget(t)
        n = QLabel('把影片（例如 IG 整理收好的「螢幕錄影」）交給 AI 看：找出跳舞的段落，剪下來接成一支「…_跳舞精華.mp4」。AI 跟 TikLive 用同一套（自己電腦跑、不上傳）。原檔不動。')
        n.setWordWrap(True); v.addWidget(n)
        # V0.9.22 跳舞分析交給 TikLive：上面的設定和開始按鈕收起來（box），只留說明和以前的結果
        self.n0 = n; self.l_hand = QLabel(''); self.l_hand.setWordWrap(True); self.l_hand.setTextFormat(Qt.RichText); self.l_hand.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.l_hand.setStyleSheet('border:1px solid #b48cff;border-radius:10px;padding:8px;background:rgba(180,140,255,.10)'); self.l_hand.setVisible(False); v.addWidget(self.l_hand)
        self.b_px = QPushButton(''); self.b_px.clicked.connect(self._pxclear); self.b_px.setVisible(False); v.addWidget(self.b_px, 0, Qt.AlignLeft)
        self.box = QWidget(); bv = QVBoxLayout(self.box); bv.setContentsMargins(0, 0, 0, 0); v.addWidget(self.box)
        c = DN._cfg(eng)
        r = QHBoxLayout(); r.addWidget(QLabel('① 影片在哪：')); self.l_src = QLabel(c['src'] or '還沒選'); self.l_src.setWordWrap(True); r.addWidget(self.l_src, 1)
        b = QPushButton('📁 選…'); b.clicked.connect(lambda: self._pick('src')); r.addWidget(b); bv.addLayout(r)
        r = QHBoxLayout(); r.addWidget(QLabel('② 精華放哪：')); self.l_out = QLabel(c['out'] or '還沒選'); self.l_out.setWordWrap(True); r.addWidget(self.l_out, 1)
        b = QPushButton('📁 選…'); b.clicked.connect(lambda: self._pick('out')); r.addWidget(b); bv.addLayout(r)
        r = QHBoxLayout(); self.c_px = QCheckBox('🔵 先轉成 480p 再給幫手'); self.c_px.setToolTip('打勾：先在這台轉小再傳（在外面、網路慢的時候）；不勾：幫手直接拿原檔（同一個區網）')
        self.c_px.setChecked(int(c.get('pxcap') or 0) > 0); self.c_px.toggled.connect(lambda x: DN.setup(self.E, px480=x)); r.addWidget(self.c_px); r.addStretch(1)      # V0.9.15 效能拉桿拿掉：用多少改到 🚦 效能調度調
        r.addWidget(QLabel('🎯 靈敏度')); self.sn = QDoubleSpinBox(); self.sn.setRange(0.5, 2.0); self.sn.setSingleStep(0.1); self.sn.setValue(float(c['sens'])); self.sn.valueChanged.connect(lambda x: DN.setup(self.E, sens=x)); r.addWidget(self.sn)
        r.addWidget(QLabel('　最短')); self.mn = QSpinBox(); self.mn.setRange(2, 120); self.mn.setValue(int(c['min'])); self.mn.setSuffix(' 秒'); self.mn.valueChanged.connect(lambda x: DN.setup(self.E, min=x)); r.addWidget(self.mn); bv.addLayout(r)
        r = QHBoxLayout(); self.c_auto = QCheckBox('全自動：AI 沒裝就自己裝（失敗會重試），有新影片就自己看、自己剪'); self.c_auto.setChecked(bool(c['auto'])); self.c_auto.toggled.connect(lambda x: DN.setup(self.E, auto=x)); r.addWidget(self.c_auto, 1)
        self.b_ins = QPushButton('⬇ 安裝 AI（約 400 MB）'); self.b_ins.clicked.connect(lambda: self._say(DN.install(self.E))); r.addWidget(self.b_ins)
        b = QPushButton('▶ 開始看'); b.clicked.connect(lambda: self._say(DN.start(self.E))); r.addWidget(b)
        b = QPushButton('⏹ 停'); b.clicked.connect(lambda: DN.stop(self.E)); r.addWidget(b)
        b = QPushButton('📊 儀表板'); b.setToolTip('轉 480p／傳給 4080／AI 在看：各多少、多快、預計多久（用瀏覽器開，跟手機同一頁）'); b.clicked.connect(self._dash); r.addWidget(b); bv.addLayout(r)   # V0.8.95
        g = QGroupBox('🤝 幫手電腦（4080、第三台…一起算；有空就來拿下一支，快的自然拿得多）'); gv = QVBoxLayout(g)
        self.l_key = QLabel(''); self.l_key.setTextInteractionFlags(Qt.TextSelectableByMouse); self.l_key.setWordWrap(True); gv.addWidget(self.l_key)
        r = QHBoxLayout(); self.c_loc = QCheckBox('這台自己也算'); self.c_loc.setChecked(c.get('local', True) is not False); self.c_loc.toggled.connect(lambda x: DN.setup(self.E, local=x)); r.addWidget(self.c_loc)
        self.c_hlp = QCheckBox('讓幫手電腦來拿'); self.c_hlp.setChecked(c.get('helpers', True) is not False); self.c_hlp.toggled.connect(lambda x: DN.setup(self.E, helpers=x)); r.addWidget(self.c_hlp)
        self.c_pxa = QCheckBox('🔵 全部先轉好 480p'); self.c_pxa.setToolTip('打勾：硬碟夠就把還沒看的全部先轉成 480p，等幫手來拿（硬碟剩不到 30 GB 才停）；不勾：只先轉好 50 支'); self.c_pxa.setChecked(c.get('pxall', True) is not False); self.c_pxa.toggled.connect(lambda x: DN.setup(self.E, pxall=x)); r.addWidget(self.c_pxa)   # V0.8.94
        r.addWidget(QLabel('　限速'))                                                    # V0.7.77 上傳（這台傳給幫手）／下載（這台當幫手時）MB/s，0＝不限
        for k, ic, tip in (('upmb', '⬆ 上傳', '這台當主電腦時，傳影片給幫手的速度'), ('dlmb', '⬇ 下載', '這台當幫手時，從主電腦拿影片的速度')):
            sp_ = QDoubleSpinBox(); sp_.setRange(0, 1000); sp_.setDecimals(1); sp_.setSpecialValueText(f'{ic} 不限'); sp_.setPrefix(f'{ic} '); sp_.setSuffix(' MB/s'); sp_.setValue(float(c.get(k) or 0)); sp_.setToolTip(tip)
            sp_.editingFinished.connect(lambda s_=sp_, k_=k: DN.setup(self.E, **{k_: s_.value()})); r.addWidget(sp_)
        r.addStretch(1); gv.addLayout(r)
        r = QHBoxLayout(); self.b_bulk = QPushButton(''); self.b_bulk.clicked.connect(self._bulk); r.addWidget(self.b_bulk)   # V0.8.92 🚚 大量傳輸（跟手機一樣）
        r.addWidget(QLabel('存到')); self.s_bgb = QSpinBox(); self.s_bgb.setRange(5, 4000); self.s_bgb.setSuffix(' GB'); self.s_bgb.setValue(int(c['bulk'].get('gb') or 180)); self.s_bgb.editingFinished.connect(lambda: DN.bulk_set(self.E, gb=self.s_bgb.value())); r.addWidget(self.s_bgb)
        r.addWidget(QLabel('Wi-Fi')); self.e_ss = QLineEdit(str(c['bulk'].get('ssid') or '')); self.e_ss.setMaximumWidth(140); self.e_ss.editingFinished.connect(lambda: DN.bulk_set(self.E, ssid=self.e_ss.text())); r.addWidget(self.e_ss)
        r.addStretch(1); gv.addLayout(r); self._bulk_ui()
        self.l_hl = QLabel(''); self.l_hl.setWordWrap(True); gv.addWidget(self.l_hl)
        hc = DN._hcfg(eng); r = QHBoxLayout(); self.c_hon = QCheckBox('這台當幫手'); self.c_hon.setChecked(bool(hc['on'])); r.addWidget(self.c_hon)
        self.e_m = QLineEdit(hc['master']); self.e_m.setPlaceholderText('主電腦網址（https://…ts.net:9461）'); r.addWidget(self.e_m, 2)
        self.e_k = QLineEdit(); self.e_k.setPlaceholderText('配對碼' + ('（已存，要換再填）' if hc['key'] else '')); r.addWidget(self.e_k, 1)
        self.e_n = QLineEdit(hc['name']); self.e_n.setPlaceholderText('這台的名字'); r.addWidget(self.e_n, 1)
        b = QPushButton('存'); b.clicked.connect(self._hsave); r.addWidget(b); gv.addLayout(r)
        self.c_lite = QCheckBox('幫手精簡模式：大視窗藏起來，只留右下角小圖示（點了只看到傳輸／辨識進度，看不到檔名、圖片、影片）'); self.c_lite.setChecked(bool(hc.get('lite', True))); gv.addWidget(self.c_lite)
        self.l_hs = QLabel(''); self.l_hs.setStyleSheet('color:#8a96a8'); gv.addWidget(self.l_hs); bv.addWidget(g)
        self.msg = QLabel(''); self.msg.setWordWrap(True); v.addWidget(self.msg); self.pg = QProgressBar(); self.pg.setVisible(False); v.addWidget(self.pg)
        self.tb = QTableWidget(0, 4); self.tb.setHorizontalHeaderLabels(['影片', '結果', '大小', '']); self.tb.verticalHeader().setVisible(False)
        self.tb.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tb.setSelectionBehavior(QAbstractItemView.SelectRows); self.tb.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.tb.cellDoubleClicked.connect(self._open); self.tb.setToolTip('雙擊：有精華就播精華，沒有就播原片'); v.addWidget(self.tb, 1)
        self._inflight = False; self.got.connect(self._apply)
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(2000); self.refresh(True)

    def _dash(self):
        try:
            if not self.E.cfg.get('web_on'): self._say({'message': '要先在「設定 → 手機網頁」打開「開啟手機網頁」，儀表板在那裡。'}); return
            QDesktopServices.openUrl(QUrl(f"http://127.0.0.1:{int(self.E.cfg.get('web_port') or 8461)}/#tool/ddash"))
        except Exception as ex: self._say({'message': f'打不開：{ex}'})

    def _bulk_ui(self):
        on = bool(DN._cfg(self.E)['bulk'].get('on'))
        self.b_bulk.setText('🚚 大量傳輸中：按這裡取消' if on else '🚚 開始大量傳輸')
        self.b_bulk.setStyleSheet('QPushButton{background:#ff9f43;color:#111;font-weight:700}' if on else '')
        self.b_bulk.setToolTip('上班時用：3060 一直轉 480p 給幫手，幫手存到設定的 GB 才停，上傳下載不限速（幫手要連著指定的 Wi-Fi）。取消＝回到平常：幫手存 50 支、上傳下載照限速。')

    def _bulk(self):
        on = not bool(DN._cfg(self.E)['bulk'].get('on'))
        DN.bulk_set(self.E, on=on, gb=self.s_bgb.value(), ssid=self.e_ss.text()); self._bulk_ui()

    def _hsave(self):
        DN.helper_setup(self.E, on=self.c_hon.isChecked(), master=self.e_m.text().strip(), key=self.e_k.text().strip() or None, name=self.e_n.text().strip(), lite=self.c_lite.isChecked()); self.e_k.clear(); self.win.msg('✔ 幫手設定存好了')
        if self.c_hon.isChecked() and self.c_lite.isChecked():                  # 切成幫手版：大視窗收起來、打開小視窗
            try: self.win._lite_boot(); self.win._tray_click()
            except Exception: pass

    def _pxclear(self):
        if QMessageBox.question(self, '🧹 清掉 480p 暫存', '把以前先轉好、等幫手來拿的 480p 暫存清掉？\n\n這些已經用不到了。原片、結果、精華都不會動。清掉以後救不回來（也不需要）。') == QMessageBox.Yes: self._say(DN.px_clear(self.E))

    def _hand(self, S):
        """V0.9.22 交給 TikLive 以後：設定和開始按鈕收起來，寫現在停到哪、交接單出了沒."""
        Hd = S.get('hand'); self.box.setVisible(not Hd); self.n0.setVisible(not Hd); self.l_hand.setVisible(bool(Hd))
        if not Hd: self.b_px.setVisible(False); return
        c = S.get('cfg') or {}; st = Hd.get('st')
        t = '💃 <b>跳舞分析已經交給 TikLive 了</b>：SortCut 不再看新的影片。'
        if st == 'stop': t += '<br>⏳ ' + _esc(Hd.get('msg') or '正在收尾') + '。停好以後會自己出交接單給 TikLive。'
        elif st == 'done': t += f"<br>✔ 交接單 {time.strftime('%m/%d %H:%M', time.localtime(Hd.get('t') or 0))} 出好了：" + _esc(Hd.get('txt') or '') + '。<br>原片和結果從現在起都不再動；剪好的精華留著，下面照樣可以看。'
        else: t += '<br>這台沒有要交的東西，也不用再幫忙算了。'
        if c.get('src'): t += f"<br><span style='color:#8a96a8'>影片：{_esc(c['src'])}　精華：{_esc(c.get('out') or '')}</span>"
        self.l_hand.setText(t); px = Hd.get('px') or [0, 0]
        self.b_px.setVisible(bool(px[0])); self.b_px.setEnabled(not Hd.get('pxrun'))
        self.b_px.setText('🧹 清理中…' if Hd.get('pxrun') else f'🧹 清掉 480p 暫存（{px[0]:,} 個、{px[1] / 1e9:.1f} GB）：以前先轉好等幫手來拿的，已經用不到')

    def _say(self, r):
        if r.get('message'): self.win.msg(r['message'])
        self.refresh(True)

    def _pick(self, k):
        p = QFileDialog.getExistingDirectory(self, '影片在哪' if k == 'src' else '精華放哪', DN._cfg(self.E)[k] or '')
        if p: DN.setup(self.E, **{k: os.path.normpath(p)}); (self.l_src if k == 'src' else self.l_out).setText(os.path.normpath(p)); self.refresh(True)

    def _open(self, i, _j):
        if 0 <= i < len(self._rows):
            r = self._rows[i]; QDesktopServices.openUrl(QUrl.fromLocalFile(r['out'] or r['p']))

    def refresh(self, force=False):
        """V0.7.51 讀狀態在背景做（影片很多時要掃資料夾，不卡畫面）."""
        if (not self.isVisible() and not force) or self._inflight: return
        try: self._bulk_ui()                                                     # 手機那邊按了也跟著變
        except Exception: pass
        self._inflight = True
        def job():
            try: S = DN.state(self.E)
            except Exception: S = None
            self.got.emit(S, force)
        threading.Thread(target=job, daemon=True).start()

    def _apply(self, S, force):
        self._inflight = False
        if not S: return
        I, J, Sm = S['inst'], S['job'], S['sum']; Hd = S.get('hand')
        try: self._hand(S)
        except Exception: self.E.log.err('💃 交給 TikLive 的說明')
        self.b_ins.setVisible(not S['installed']); self.b_ins.setEnabled(not I['run'])
        m = []
        if I['run'] or (I['msg'] and not S['installed']): m.append('🤖 ' + (I['msg'] or ''))
        if J['run']: m.append(f"💃 {J['cur']}　{J['msg']}" + ('・⏸ 讓電腦喘口氣' if J['paused'] else ''))
        elif J['msg']: m.append(J['msg'])
        sp = lambda x: f"{x['x']}× 倍速・{x['mb']} MB/s" if x else '還在量'                         # V0.7.61 速度＋大概什麼時候看完
        H = [h for h in S['helpers'] if h['on'] and h.get('spd')]
        if (S.get('spd') or H) and not Hd:
            mb = ((S['spd'] or {}).get('mb', 0) if S['cfg'].get('local') is not False else 0) + sum(h['spd'].get('mb', 0) for h in H)
            tz = sum(r['z'] for r in S['rows'] if r['st'] == 'todo'); eta = tz / 1e6 / mb if mb else 0
            m.append(f"⚡ {S.get('me') or '本機'}：{sp(S.get('spd'))}" + ''.join(f"｜{h.get('lab') or h['name']}：{sp(h['spd'])}" for h in H))
        X = S.get('px') or {}
        if X.get('busy') and S['cfg'].get('pxcap'): m.append(f"🔵 轉 480p 給幫手：" + ('、'.join(f"{round(j_['pct'])}%" for j_ in X.get('jobs') or []) and f"同時轉 {len(X['jobs'])} 支（" + '、'.join(f"{round(j_['pct'])}%" for j_ in X['jobs']) + '）' or '等著') + f"・準備好 {X.get('ready', 0)} 支・轉好過 {X.get('done', 0)} 支　🩷 本機 AI 用 {X.get('aicap')}%")
        if Sm['n']:                                                                     # V0.7.86 儀表板：剩幾支（倒數）、每小時幾支、大約幾小時後完成
            left = sum(1 for r in S['rows'] if r['st'] == 'todo'); ph = S.get('ph')
            m.append((f"🟣 還沒看的 {left:,} 支由 TikLive 接手" if Hd else f"⏳ 還剩 {left:,} 支　🚀 每小時 " + (f"約 {round(ph)} 支" if ph is not None else '還在量') + (f"　🏁 大約 {round(left / ph) if left / ph >= 1 else '不到 1'} 小時後完成" if ph else ''))
                     + f"\n✔ 已完成 {Sm['done']:,}　💃 有跳舞 {Sm['dance']:,}　🎬 精華 {_fb(Sm['oz'])}　（共 {Sm['n']:,} 支，{_fb(Sm['z'])}）")
        X = S.get('sys') or {}                                                          # V0.7.89 這台電腦狀態＋瓶頸（幫手才有）
        if X: m.append(f"🖥 CPU {X.get('cpu', '—')}%・記憶體 {X.get('ram', '—')}%・顯卡 {X.get('gpu', '—')}%（編碼 {X.get('enc', '—')}%／解碼 {X.get('dec', '—')}%）・顯卡記憶體 {X.get('vram', '—')}%・顯卡 {X.get('gt', '—')}°・CPU {X.get('ct') if X.get('ct') is not None else '—'}°・網路 ⬇{X.get('rx', '—')} ⬆{X.get('tx', '—')} MB/s")
        if S.get('cfg'):
            if self.c_px.isChecked() != (int(S['cfg'].get('pxcap') or 0) > 0): self.c_px.blockSignals(True); self.c_px.setChecked(int(S['cfg'].get('pxcap') or 0) > 0); self.c_px.blockSignals(False)
        if S.get('tly'): m.append(f"🟣 TikLive 正在用顯示卡（要 {S['tly']['cap']}%）：SortCut 的 AI 先退到 {S.get('aicap')}%")
        D = (S.get('lite') or {}).get('diag')
        if D and D.get('who'): m.append(f"🔎 瓶頸：{D['who']}　{D['why']}")
        self.msg.setText('\n'.join(m))
        self.l_key.setText(f"這台是主電腦：在幫手電腦填「主電腦網址」＝這台 SortCut 的手機網址（Tailscale，例如 https://…ts.net:9461），配對碼＝ <b>{S['key']}</b>")
        L = []
        for h in S['helpers']:
            now = f"算 {h['cur']} {round(h['pct'] or 0)}%" if h['cur'] else ('等下一支' if h['on'] else f"{h['ago']} 秒前")
            L.append(f"{'🟢' if h['on'] else '⚪'} {h.get('lab') or h['name']}　{now}・算完 {h['done']} 支")
        self.l_hl.setText('\n'.join(L) or '還沒有幫手電腦連上來')
        hs = S['hs']; self.l_hs.setText((f"{'🟢' if hs['run'] else '⚪'} " + (f"正在算 {hs['cur']} {round(hs['pct'] or 0)}%・" if hs['cur'] else '') + f"{hs['msg'] or ''}・算完 {hs['done']} 支") if self.c_hon.isChecked() else '')
        self.pg.setVisible(bool(I['run'] or J['run'])); self.pg.setValue(int(I['pct'] if I['run'] else J['pct'] or 0))
        AC = S.get('active') or []; byn = {r['n']: r for r in S['rows']}                 # V0.7.80 上面：正在做的；下面：做完的（還沒看的不列）
        act = [dict(byn.get(a['n']) or {'p': '', 'n': a['n'], 'st': 'todo', 'segs': [], 'dl': 0, 'dur': 0, 'err': '', 'z': 0, 'oz': 0, 'out': ''}, _a=a) for a in AC]
        done = [r for r in S['rows'] if r['st'] != 'todo']
        sig = str([(a['n'], a['what'], a['who'], round(a.get('pct') or 0)) for a in AC] + [(r['p'], r['st'], r['oz'], r.get('by')) for r in done])
        if sig == self._sig and not force: return
        self._sig = sig; self._rows = act + done; self.tb.setRowCount(len(self._rows))
        ic = {'todo': '', 'none': '😶 沒找到跳舞', 'err': '⚠ 出錯', 'dance': ''}
        for i, r in enumerate(self._rows):
            if r.get('_a'):
                a = r['_a']; res = f"⏳［{a['who']}］{a['what']}" + (f" {round(a.get('pct') or 0)}%" if a['k'] < 2 else '')
                for j, x in enumerate([r['n'], res, _fb(r['z']), '']): self.tb.setItem(i, j, QTableWidgetItem(x))
                continue
            res = (f"💃 {len(r['segs'])} 段、共 {_sec(r['dl'])}／原本 {_sec(r['dur'])}" if r['st'] == 'dance' else ic[r['st']]) + (f"：{r['err']}" if r['err'] else '')
            if r.get('by'): res = f"［{r['by']}］" + res                       # V0.7.78 哪台算的
            if r.get('part'): res += f"　⚠ 後面壞掉，只看前 {_sec(r['part'])}"
            for j, x in enumerate([r['n'], res, f"{_fb(r['z'])}" + (f" → {_fb(r['oz'])}" if r['oz'] else ''), '▶ 精華' if r['out'] else '']): self.tb.setItem(i, j, QTableWidgetItem(x))
