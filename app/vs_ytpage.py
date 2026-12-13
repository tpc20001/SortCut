"""▶ YouTube（官方介面）：電腦版畫面（V0.7.62）. 做事都在 vs_yt（手機同一套）."""
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QLineEdit, QMessageBox, QPlainTextEdit

import vs_yt as YT

PV = {'private': '🔒 私人', 'unlisted': '🔗 不公開', 'public': '🌐 公開'}


class YtPage(QWidget):
    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng
        v = QVBoxLayout(self); v.setContentsMargins(10, 10, 10, 10)
        t = QLabel('▶ YouTube（官方介面）'); t.setStyleSheet('font-size:20px;font-weight:700;color:#ff4d6d'); v.addWidget(t)
        n = QLabel('用 YouTube 官方介面管理你自己的頻道：讀出全部影片、把私人改成「不公開」。官方每天額度大約只能改 190 支。\n'
                   '① 鑰匙：到 console.cloud.google.com 建專案 → 啟用 YouTube Data API v3 → OAuth 同意畫面（外部、把自己加成測試使用者）→ 憑證：OAuth 用戶端 ID（電腦版應用程式）→ 貼到下面。只存在這台電腦。')
        n.setWordWrap(True); v.addWidget(n)
        S = YT.state(eng)
        r = QHBoxLayout(); self.cid = QLineEdit(S['cid']); self.cid.setPlaceholderText('用戶端 ID'); r.addWidget(self.cid, 2)
        self.sec = QLineEdit(); self.sec.setEchoMode(QLineEdit.Password); self.sec.setPlaceholderText('用戶端密鑰' + ('（已存）' if S['sec_set'] else '')); r.addWidget(self.sec, 1)
        b = QPushButton('存'); b.clicked.connect(lambda: (YT.setup(self.E, self.cid.text(), self.sec.text()), self.sec.clear(), self.refresh())); r.addWidget(b); v.addLayout(r)
        r = QHBoxLayout()
        for txt, fn in (('🔑 登入 YouTube', lambda: self._say(YT.login(self.E))), ('登出', lambda: self._say(YT.logout(self.E))), ('📋 讀清單', lambda: self._say(YT.scan(self.E))),
                        ('🧪 先試改 5 支成不公開', lambda: self._unlist(5)), ('🔗 改今天的額度（190 支）', lambda: self._unlist(190)), ('⏹ 停', lambda: YT.stop(self.E))):
            b = QPushButton(txt); b.clicked.connect(fn); r.addWidget(b)
        r.addStretch(1); v.addLayout(r)
        self.msg = QLabel(''); self.msg.setWordWrap(True); v.addWidget(self.msg)
        self.res = QPlainTextEdit(); self.res.setReadOnly(True); v.addWidget(self.res, 1)
        self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(1500); self.refresh()

    def _say(self, r):
        if r.get('message'): self.win.msg(r['message'])
        self.refresh()

    def _unlist(self, n):
        if QMessageBox.question(self, 'YouTube', f'把 {n} 支「私人」影片改成「不公開」（有連結的人才看得到，搜尋不到）？') == QMessageBox.Yes: self._say(YT.unlist(self.E, n))

    def refresh(self):
        if not self.isVisible(): return
        S = YT.state(self.E); J = S['job']
        lf = S.get('left'); exp = ('　⚠ 登入過期了，按「🔑 登入 YouTube」重新登入' if lf == 0 else (f'　⚠ 登入大約 {lf} 天後過期（Google 測試版）' if lf is not None and lf <= 2 else ''))
        m = [('✔ 已登入' if S['logged'] else '還沒登入') + exp + (f"　🔑 {S['login']['msg']}" if S['login']['msg'] else '')]
        if S['n']: m.append(f"{S['ch']}：共 {S['n']:,} 支・" + '・'.join(f"{PV.get(k, k)} {v:,}" for k, v in S['counts'].items()))
        if J['msg']: m.append(J['msg'])
        m.append(f"今天用掉的額度大約 {S['units']:,}／10,000（每改一支 50）"); self.msg.setText('\n'.join(m))
        self.res.setPlainText('\n'.join(f"{'✔' if r['ok'] else '✖'} {r['t'] or r['id']}　{r['msg']}" for r in reversed(S['res'])))
