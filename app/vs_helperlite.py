"""V0.7.51 🤝 幫手小視窗：幫手電腦（4080、公司那台…）只看這個——看不到檔名、圖片、影片，只有大小和進度.
點右下角圖示永遠開這個；完整的 SortCut 在背景跑、不出現."""
import time
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QSlider, QProgressBar, QFileDialog, QFrame, QDoubleSpinBox, QSpinBox, QComboBox)

import vs_dance as DN


def _fb(b):
    b = float(b or 0)
    for u in ('B', 'KB', 'MB', 'GB', 'TB'):
        if b < 1024 or u == 'TB': return f'{b:.0f} {u}' if u == 'B' else f'{b:.1f} {u}'
        b /= 1024


def _eta_txt(L):
    """V0.8.05 上班（12–18）／下班（18–24）時段的速度，和還要幾天."""
    try:
        S = {x['s']: x for x in (L.get('slots') or [])}
        f = lambda ks: [S[k]['fph'] for k in ks if S.get(k, {}).get('fph')]
        a, b = f(['12–15', '15–18']), f(['18–21', '21–24']); ml = L.get('mleft') or {}
        t = ([f"上班 {round(sum(a) / len(a), 1)} 支/時"] if a else []) + ([f"下班 {round(sum(b) / len(b), 1)} 支/時"] if b else [])
        if ml.get('n'): t.append(f"還剩 {ml['n']} 支・{round((ml.get('z') or 0) / 1e9)} GB")
        if L.get('eta_d') is not None: t.append(f"只靠這台約 {L['eta_d']} 天")
        return ('\n⏱ ' + '・'.join(t)) if t else ''
    except Exception: return ''


class LiteWin(QWidget):
    def __init__(self, win, eng, version):
        super().__init__(None, Qt.Tool | Qt.WindowStaysOnTopHint); self.win = win; self.E = eng; self.ver = version
        mk = eng.pc_mark() if hasattr(eng, 'pc_mark') else ''; col = eng.pc_color() if hasattr(eng, 'pc_color') else '#888'   # V0.7.79 共用規則 1：小視窗也帶電腦編號顏色
        self.setWindowTitle((f'{mk}｜SortCut 幫手' if mk else '🤝 SortCut 幫手') + f'　V{version}'); self.setFixedWidth(380)
        self.setStyleSheet('QWidget{background:#11151b;color:#e8ecf2;font-size:13px} QLineEdit{background:#1b212b;border:1px solid #2f3846;border-radius:6px;padding:4px}'
                           'QPushButton{background:#1f2631;border:1px solid #333d4b;border-radius:7px;padding:5px 10px} QPushButton:hover{background:#283140}'
                           'QProgressBar{background:#1b212b;border:none;border-radius:5px;height:10px;text-align:center;font-size:10px} QProgressBar::chunk{background:#ff7eb6;border-radius:5px}'
                           'QLabel#m{color:#8a96a8;font-size:12px}')
        v = QVBoxLayout(self); v.setContentsMargins(12, 10, 12, 10); v.setSpacing(5)          # V0.7.77 版面縮緊：按鈕放最上面、進度條裡面直接寫數字
        r = QHBoxLayout(); self.dot = QLabel('⚪'); r.addWidget(self.dot); t = QLabel((f'<b style="color:#0b0e13;background:{col};border-radius:9px;padding:0 6px">{mk}</b> ' if mk else '') + '<b>SortCut 幫手</b>'); r.addWidget(t, 1)
        b = QPushButton('完整版'); b.setToolTip('暫時打開完整的 SortCut；關掉後一樣是這個小視窗'); b.clicked.connect(self._full); r.addWidget(b)
        self.b_on = QPushButton(''); self.b_on.clicked.connect(self._toggle); r.addWidget(self.b_on)
        b = QPushButton('✕'); b.setFixedWidth(30); b.clicked.connect(self.hide); r.addWidget(b); v.addLayout(r)
        # 連線設定（沒填好才展開）
        self.setf = QFrame(); sv = QVBoxLayout(self.setf); sv.setContentsMargins(0, 0, 0, 0)
        h = DN._hcfg(eng)
        self.e_m = QLineEdit(h['master']); self.e_m.setPlaceholderText('主電腦網址（https://…ts.net:9461）'); sv.addWidget(self.e_m)
        r = QHBoxLayout(); self.e_k = QLineEdit(); self.e_k.setPlaceholderText('配對碼' + ('（已存）' if h['key'] else '')); r.addWidget(self.e_k, 1)
        b = QPushButton('連上'); b.clicked.connect(self._save); r.addWidget(b); sv.addLayout(r); v.addWidget(self.setf)
        self.l_ai = QLabel(''); self.l_ai.setObjectName('m'); v.addWidget(self.l_ai)                         # AI 裝好了就藏起來
        def bar(ic):
            r_ = QHBoxLayout(); l_ = QLabel(ic); l_.setFixedWidth(22); r_.addWidget(l_); p_ = QProgressBar(); p_.setTextVisible(True); p_.setFixedHeight(18); r_.addWidget(p_, 1); v.addLayout(r_); return p_
        self.p_dl = bar('📥'); self.p_dl.setToolTip('傳輸：從主電腦拿影片'); self.p_sc = bar('🧠'); self.p_sc.setToolTip('辨識：AI 在看')
        self.l_msg = QLabel(''); self.l_msg.setObjectName('m'); self.l_msg.setWordWrap(True); v.addWidget(self.l_msg)
        self.l_spd = QLabel(''); self.l_spd.setObjectName('m'); self.l_spd.setWordWrap(True); self.l_spd.setToolTip('×＝每秒看幾秒影片（倍速）；🔵＝主電腦先把影片轉成 480p 再傳過來'); v.addWidget(self.l_spd)
        r = QHBoxLayout(); r.addWidget(QLabel('⚡')); self.cap = QSlider(Qt.Horizontal); self.cap.setRange(1, 10); self.cap.setValue(int(DN._cfg(eng)['cap']) // 10)
        self.l_cap = QLabel(f"{DN._cfg(eng)['cap']}%"); self.l_cap.setFixedWidth(36)
        self.cap.valueChanged.connect(lambda x: (self.l_cap.setText(f'{x * 10}%'), DN.setup(self.E, cap=x * 10))); r.addWidget(self.cap, 1); r.addWidget(self.l_cap); v.addLayout(r)
        r0 = QHBoxLayout(); r0.addWidget(QLabel('同時算')); self.s_par = QSpinBox(); self.s_par.setRange(1, 4); self.s_par.setSuffix(' 支'); self.s_par.setValue(int(DN._hcfg(eng).get('par') or 2))   # V0.7.95
        self.s_par.setToolTip('一次算幾支：2 支通常能讓顯示卡跑得比較滿；太熱就調回 1'); self.s_par.valueChanged.connect(lambda x: DN.helper_setup(self.E, par=x)); r0.addWidget(self.s_par); r0.addStretch(1); v.addLayout(r0)
        r = QHBoxLayout(); r.addWidget(QLabel('限速'))
        c = DN._cfg(eng); self.s_up = QDoubleSpinBox(); self.s_dn = QDoubleSpinBox()
        for sp_, k, ic in ((self.s_up, 'upmb', '⬆'), (self.s_dn, 'dlmb', '⬇')):
            sp_.setRange(0, 1000); sp_.setDecimals(1); sp_.setSingleStep(1); sp_.setSpecialValueText(f'{ic} 不限'); sp_.setPrefix(f'{ic} '); sp_.setSuffix(' MB/s'); sp_.setValue(float(c.get(k) or 0))
            sp_.setToolTip('上傳：這台當主電腦時傳給幫手的速度' if k == 'upmb' else '下載：這台當幫手時從主電腦拿影片的速度'); sp_.editingFinished.connect(lambda s_=sp_, k_=k: DN.setup(self.E, **{k_: s_.value()})); r.addWidget(sp_, 1)
        v.addLayout(r)
        r = QHBoxLayout(); r.addWidget(QLabel('🧪')); self.c_mode = QComboBox(); self.c_mode.addItems(DN.MODES); r.addWidget(self.c_mode, 1)   # V0.8.22 切 ROG 模式時記一下（主電腦算各模式的速度、溫度）
        b = QPushButton('＋ 現在開始是這個模式'); b.setToolTip('切換 ROG 模式（靜音／效能／增強…）後按一下；手機跳舞頁「🧪 4080 模式測試」看比較'); b.clicked.connect(self._mode); r.addWidget(b); v.addLayout(r)
        self.l_mode = QLabel(''); self.l_mode.setObjectName('m'); self.l_mode.setWordWrap(True); v.addWidget(self.l_mode)
        r = QHBoxLayout(); r.addWidget(QLabel('📁')); self.l_tmp = QLabel(''); self.l_tmp.setObjectName('m'); r.addWidget(self.l_tmp, 1)
        b = QPushButton('選'); b.clicked.connect(self._tmp); r.addWidget(b); v.addLayout(r)
        r = QHBoxLayout(); self.l_up = QLabel(''); self.l_up.setObjectName('m'); r.addWidget(self.l_up, 1)
        self.b_ck = QPushButton('檢查'); self.b_ck.clicked.connect(self._check); r.addWidget(self.b_ck)
        self.b_up = QPushButton('⬇ 更新'); self.b_up.clicked.connect(self._update); r.addWidget(self.b_up); v.addLayout(r)
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1000); self.refresh()

    def _save(self):
        DN.helper_setup(self.E, on=True, master=self.e_m.text().strip(), key=self.e_k.text().strip() or None); self.e_k.clear(); self.refresh()

    def _tmp(self):
        p = QFileDialog.getExistingDirectory(self, '暫存放哪（算完就刪）', str(DN.htmp(self.E)))
        if p: DN.helper_setup(self.E, tmp=os.path.normpath(p)); self.refresh()

    def _toggle(self):
        DN.helper_setup(self.E, on=not DN._hcfg(self.E)['on']); self.refresh()

    def _mode(self):
        import threading
        m = self.c_mode.currentText(); self.l_mode.setText(f'記錄中：{m}…')

        def go():
            r = DN.modes_api(self.E, 'add', m=m)
            R = r.get('rows') or []
            self._mode_txt = (f'🧪 現在：{m}（從 {time.strftime("%H:%M")} 開始；共 {len(R)} 段，手機跳舞頁看比較）' if r.get('ok') is not False else f'⚠ {r.get("message", "沒記到")}')
        self._mode_txt = ''; threading.Thread(target=go, daemon=True).start()
        QTimer.singleShot(2500, lambda: self.l_mode.setText(getattr(self, '_mode_txt', '') or self.l_mode.text()))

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
        I = L['inst']; need = bool(I.get('run') or not L['ai'])
        self.l_ai.setVisible(need); self.l_ai.setText(('🤖 AI：' + (I.get('msg') or '下載中…') + (f" {I.get('pct')}%" if I.get('run') and I.get('pct') else '')) if need else '')
        d = L['dl']; self.p_dl.setValue(int(d['got'] * 100 / max(1, d['z'])) if d['on'] else 0)
        self.p_dl.setFormat(f"{_fb(d['got'])}／{_fb(d['z'])}" if d['on'] else ('等下一支' if L['on'] else '—'))
        c = L['sc']; self.p_sc.setValue(int(c['pct'] or 0) if c['on'] else 0)
        self.p_sc.setFormat(((f"同時 {c.get('n')} 支・" if (c.get('n') or 0) > 1 else '1 支・') + f"{_fb(c['z'])}　{round(c['pct'] or 0)}%" + ('　⏸ 喘口氣' if L['paused'] else '')) if c['on'] else '—')   # V0.7.97 看得到同時在算幾支
        self.l_msg.setText(f"已算完 {L['done']} 支" + (f"・等著算 {L['wait']} 支" if L['wait'] else '') + (f"・{L['msg']}" if L['msg'] and not L['msg'].startswith('✔') else ''))
        tp = L['tmp']; self.l_tmp.setText(tp if len(tp) <= 42 else '…' + tp[-41:]); self.l_tmp.setToolTip(tp)
        sp = lambda x: f"{x['x']}×・{x['mb']} MB/s" if x else '還在量'
        X = L.get('mpx') or {}
        self.l_spd.setText(f"⚡ 這台 {sp(L.get('spd'))}　｜　主電腦 {sp(L.get('mspd'))}"
                           + (f"\n🔵 主電腦轉 480p：" + (f"同時轉 {X.get('n', 1)} 支・平均 {X.get('pct', 0)}%" if X.get('on') else '沒在轉') + f"・待傳 {X.get('ready', 0)}・已轉 {X.get('done', 0)}" if X else '')
                           + _eta_txt(L))
        r = getattr(self.E, 'cloud_upd', None) or {}; I2 = r.get('info') or {}
        newer = bool(r.get('ok') and r.get('newer') and I2.get('version') != self.ver)
        ck = getattr(self, '_ck', None); busy = bool(getattr(self.win, '_cloud_busy', False))
        if ck and (getattr(self.E, 'cloud_upd', None) is not ck[1] or time.time() - ck[0] > 30): self._ck = ck = None
        if busy: self.l_up.setText(f'☁ 下載 V{I2.get("version", "")} 中…（好了會自己換新版）')
        elif not ck and time.time() - getattr(self, '_ut', 0) > 20: self.l_up.setText(f"☁ V{self.ver}・" + ('有新版' if newer else '已是最新'))
        self.b_up.setVisible(newer)
