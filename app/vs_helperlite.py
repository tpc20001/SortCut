"""V0.7.51 🤝 幫手小視窗：幫手電腦（4080、公司那台…）只看這個——看不到檔名、圖片、影片，只有大小和進度.
點右下角圖示永遠開這個；完整的 SortCut 在背景跑、不出現."""
import time
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QSlider, QProgressBar, QFileDialog, QFrame)

import vs_dance as DN


def _fb(b):
    b = float(b or 0)
    for u in ('B', 'KB', 'MB', 'GB', 'TB'):
        if b < 1024 or u == 'TB': return f'{b:.0f} {u}' if u == 'B' else f'{b:.1f} {u}'
        b /= 1024


class LiteWin(QWidget):
    def __init__(self, win, eng, version):
        super().__init__(None, Qt.Tool | Qt.WindowStaysOnTopHint); self.win = win; self.E = eng; self.ver = version
        self.setWindowTitle('🤝 SortCut 幫手'); self.setFixedWidth(380)
        self.setStyleSheet('QWidget{background:#11151b;color:#e8ecf2;font-size:13px} QLineEdit{background:#1b212b;border:1px solid #2f3846;border-radius:6px;padding:4px}'
                           'QPushButton{background:#1f2631;border:1px solid #333d4b;border-radius:7px;padding:5px 10px} QPushButton:hover{background:#283140}'
                           'QProgressBar{background:#1b212b;border:none;border-radius:5px;height:10px;text-align:center;font-size:10px} QProgressBar::chunk{background:#ff7eb6;border-radius:5px}'
                           'QLabel#m{color:#8a96a8;font-size:12px}')
        v = QVBoxLayout(self); v.setContentsMargins(12, 10, 12, 10); v.setSpacing(6)
        r = QHBoxLayout(); self.dot = QLabel('⚪'); r.addWidget(self.dot); t = QLabel('<b>SortCut 幫手</b>'); r.addWidget(t, 1)
        b = QPushButton('✕'); b.setFixedWidth(30); b.clicked.connect(self.hide); r.addWidget(b); v.addLayout(r)
        # 連線設定（沒填好才展開）
        self.setf = QFrame(); sv = QVBoxLayout(self.setf); sv.setContentsMargins(0, 0, 0, 0)
        h = DN._hcfg(eng)
        self.e_m = QLineEdit(h['master']); self.e_m.setPlaceholderText('主電腦網址（https://…ts.net:9461）'); sv.addWidget(self.e_m)
        r = QHBoxLayout(); self.e_k = QLineEdit(); self.e_k.setPlaceholderText('配對碼' + ('（已存）' if h['key'] else '')); r.addWidget(self.e_k, 1)
        b = QPushButton('連上'); b.clicked.connect(self._save); r.addWidget(b); sv.addLayout(r); v.addWidget(self.setf)
        self.l_ai = QLabel(''); self.l_ai.setObjectName('m'); v.addWidget(self.l_ai)
        self.l_dl = QLabel('📥 傳輸：—'); v.addWidget(self.l_dl); self.p_dl = QProgressBar(); self.p_dl.setTextVisible(False); v.addWidget(self.p_dl)
        self.l_sc = QLabel('🧠 辨識：—'); v.addWidget(self.l_sc); self.p_sc = QProgressBar(); self.p_sc.setTextVisible(False); v.addWidget(self.p_sc)
        self.l_msg = QLabel(''); self.l_msg.setObjectName('m'); self.l_msg.setWordWrap(True); v.addWidget(self.l_msg)
        self.l_spd = QLabel(''); self.l_spd.setToolTip('×＝每秒看幾秒影片（倍速）；MB/s＝每秒處理多少檔案'); v.addWidget(self.l_spd)
        self.l_px = QLabel(''); self.l_px.setObjectName('m'); self.l_px.setToolTip('主電腦先把影片轉成 480p 再傳過來（傳得快）'); v.addWidget(self.l_px)   # V0.7.74
        r = QHBoxLayout(); r.addWidget(QLabel('📁 暫存')); self.l_tmp = QLabel(''); self.l_tmp.setObjectName('m'); r.addWidget(self.l_tmp, 1)
        b = QPushButton('選'); b.clicked.connect(self._tmp); r.addWidget(b); v.addLayout(r)
        r = QHBoxLayout(); r.addWidget(QLabel('⚡ 效能')); self.cap = QSlider(Qt.Horizontal); self.cap.setRange(1, 10); self.cap.setValue(int(DN._cfg(eng)['cap']) // 10)
        self.l_cap = QLabel(f"{DN._cfg(eng)['cap']}%"); self.l_cap.setFixedWidth(40)
        self.cap.valueChanged.connect(lambda x: (self.l_cap.setText(f'{x * 10}%'), DN.setup(self.E, cap=x * 10))); r.addWidget(self.cap, 1); r.addWidget(self.l_cap); v.addLayout(r)
        r = QHBoxLayout(); self.l_up = QLabel(''); self.l_up.setObjectName('m'); r.addWidget(self.l_up, 1)
        self.b_ck = QPushButton('檢查'); self.b_ck.clicked.connect(self._check); r.addWidget(self.b_ck)
        self.b_up = QPushButton('⬇ 更新'); self.b_up.clicked.connect(self._update); r.addWidget(self.b_up); v.addLayout(r)
        r = QHBoxLayout(); b = QPushButton('完整版'); b.setToolTip('暫時打開完整的 SortCut；關掉後點右下角一樣是這個小視窗'); b.clicked.connect(self._full); r.addWidget(b); r.addStretch(1)
        self.b_on = QPushButton(''); self.b_on.clicked.connect(self._toggle); r.addWidget(self.b_on); v.addLayout(r)
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1000); self.refresh()

    def _save(self):
        DN.helper_setup(self.E, on=True, master=self.e_m.text().strip(), key=self.e_k.text().strip() or None); self.e_k.clear(); self.refresh()

    def _tmp(self):
        p = QFileDialog.getExistingDirectory(self, '暫存放哪（算完就刪）', str(DN.htmp(self.E)))
        if p: DN.helper_setup(self.E, tmp=os.path.normpath(p)); self.refresh()

    def _toggle(self):
        DN.helper_setup(self.E, on=not DN._hcfg(self.E)['on']); self.refresh()

    def _check(self):
        self._ck = (time.time(), getattr(self.E, 'cloud_upd', None))         # V0.7.67 記下按的時間：結果回來或 30 秒到就不再停在「檢查中」
        try: self.win._cloud_check(True)
        except Exception: pass
        self.l_up.setText('檢查中…')

    def _update(self):
        try: self.win._cloud_go()
        except Exception: pass
        self._ut = time.time(); self.l_up.setText('更新中…（好了會自己換新版）')

    def _full(self):
        """V0.7.63 只是暫時打開完整版；關掉大視窗後，點右下角一樣開小視窗（精簡模式不會被關掉）."""
        self.hide()
        try: self.win.from_tray()
        except Exception: pass

    def refresh(self):
        if not self.isVisible(): return
        L = DN.lite_state(self.E); h = DN._hcfg(self.E)
        ok = bool(h['master'] and h['key']); self.setf.setVisible(not ok or not L['on'])
        self.dot.setText('🟢' if L['run'] else '⚪'); self.b_on.setText('⏸ 暫停幫忙' if L['on'] else '▶ 開始幫忙')
        I = L['inst']; self.l_ai.setText(('🤖 AI：' + (I.get('msg') or '下載中…') + (f" {I.get('pct')}%" if I.get('run') and I.get('pct') else '')) if (I.get('run') or not L['ai']) else '🤖 AI：裝好了')
        d = L['dl']; self.l_dl.setText(f"📥 傳輸：{_fb(d['got'])}／{_fb(d['z'])}" if d['on'] else ('📥 傳輸：等下一支' if L['on'] else '📥 傳輸：—'))
        self.p_dl.setValue(int(d['got'] * 100 / max(1, d['z'])) if d['on'] else 0)
        c = L['sc']; self.l_sc.setText((f"🧠 辨識：{_fb(c['z'])}　{round(c['pct'] or 0)}%" + ('　⏸ 喘口氣' if L['paused'] else '')) if c['on'] else '🧠 辨識：—')
        self.p_sc.setValue(int(c['pct'] or 0) if c['on'] else 0)
        self.l_msg.setText(f"已算完 {L['done']} 支" + (f"・等著算 {L['wait']} 支" if L['wait'] else '') + (f"・{L['msg']}" if L['msg'] and not L['msg'].startswith('✔') else ''))
        self.l_tmp.setText(L['tmp'])
        sp = lambda x: f"{x['x']}×・{x['mb']} MB/s" if x else '還在量'                                  # V0.7.61 兩邊速度對照
        self.l_spd.setText(f"⚡ 這台：{sp(L.get('spd'))}　｜　主電腦：{sp(L.get('mspd'))}")
        X = L.get('mpx') or {}
        self.l_px.setText((f"🔵 主電腦轉 480p：" + (f"這支 {X.get('pct', 0)}%" if X.get('on') else '沒在轉') + f"・轉好待傳 {X.get('ready', 0)} 支・已轉好 {X.get('done', 0)} 支") if X else '')
        self.l_px.setVisible(bool(X))
        r = getattr(self.E, 'cloud_upd', None) or {}; I2 = r.get('info') or {}
        newer = bool(r.get('ok') and r.get('newer') and I2.get('version') != self.ver)
        ck = getattr(self, '_ck', None); busy = bool(getattr(self.win, '_cloud_busy', False))
        if ck and (getattr(self.E, 'cloud_upd', None) is not ck[1] or time.time() - ck[0] > 30): self._ck = ck = None
        if busy: self.l_up.setText(f'☁ 下載 V{I2.get("version", "")} 中…（好了會自己換新版）')
        elif not ck and time.time() - getattr(self, '_ut', 0) > 20: self.l_up.setText(f"☁ V{self.ver}・" + ('有新版' if newer else '已是最新'))
        self.b_up.setVisible(newer)
