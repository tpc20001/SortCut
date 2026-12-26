"""🧠 AI 大腦 2.0：電腦版的入口（V0.8.98；原本這裡是 AI 大腦 1.0 的畫面，1.0 拿掉了）.

2.0 的畫面本體跟手機是同一頁（用瀏覽器開本機的手機網頁），這裡只放：現在的狀態（白話）、建索引／停、幾顆打開網頁的按鈕。
讀狀態都在背景那條線做，畫面這條線只負責把字貼上去（主程式不會卡）。
"""
import threading

from PySide6.QtCore import Qt, QTimer, Signal, QUrl
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame, QMessageBox
from PySide6.QtGui import QDesktopServices

PAGES = (('b2', '🧠 打開 AI 大腦 2.0（找照片、影片）', '打字就找照片、影片；選資料夾、建索引、AI 元件和模型都在這一頁', True),
         ('b2lab', '🧪 AI 大腦分析', '用同一個測試資料夾，把每個模型都跑一遍，比誰準、誰快', False),
         ('who', '📟 誰在用 CPU／GPU', 'AI 大腦、跳舞、轉 480p、轉檔…每一件現在用了幾 %', False),
         ('disp', '🚦 效能調度', '這台的 SortCut 每個功能在做什麼、多快、還剩多少；右上角的 🚦 打開三台電腦、四套軟體的全貌（只能看）', False),
         ('heat', '🌡 過熱保護', '顯示卡、CPU、主機板到幾度就先停轉檔', False))


class AiPage(QWidget):
    gotS = Signal(object)

    def __init__(self, win, eng):
        super().__init__(); self.win = win; self.E = eng; self._busy = False; self._on = False
        v = QVBoxLayout(self); v.setContentsMargins(14, 12, 14, 12); v.setSpacing(10)
        t = QLabel('🧠 AI 大腦 2.0'); t.setStyleSheet('font-size:20px;font-weight:700;color:#ff9f43'); v.addWidget(t)
        n = QLabel('照片＋影片一起找：打「牛仔褲」「海邊」「狗狗」就找到。全部在你自己的電腦上跑，不會上傳。'
                   '<br><span style="color:#8a96a8">畫面跟手機是同一頁，按下面的按鈕用瀏覽器開（第一次要輸入 PIN）。AI 大腦 1.0 已經拿掉了。</span>')
        n.setWordWrap(True); n.setTextFormat(Qt.RichText); v.addWidget(n)
        r = QHBoxLayout(); v.addLayout(r)
        for key, tx, tip, main in PAGES:
            b = QPushButton(tx); b.setToolTip(tip); b.setCursor(Qt.PointingHandCursor); b.setMinimumHeight(40)
            if main: b.setStyleSheet('QPushButton{background:#ff9f43;color:#111;font-weight:700;border-radius:8px;padding:6px 14px}')
            b.clicked.connect(lambda _c=False, k=key: self.open_web(k)); r.addWidget(b)
        r.addStretch(1)
        f = QFrame(); f.setObjectName('b2st'); f.setStyleSheet('QFrame#b2st{border:1px solid rgba(127,127,127,.35);border-radius:10px}'); v.addWidget(f)
        fv = QVBoxLayout(f); fv.setContentsMargins(12, 10, 12, 10)
        self.l_head = QLabel('讀取中…'); self.l_head.setWordWrap(True); self.l_head.setStyleSheet('font-size:15px;font-weight:700'); fv.addWidget(self.l_head)
        self.l_msg = QLabel(''); self.l_msg.setWordWrap(True); self.l_msg.setStyleSheet('color:#8a96a8'); fv.addWidget(self.l_msg)
        self.l_lines = QLabel(''); self.l_lines.setWordWrap(True); self.l_lines.setTextFormat(Qt.RichText); fv.addWidget(self.l_lines)
        self.l_cnt = QLabel(''); self.l_cnt.setWordWrap(True); self.l_cnt.setStyleSheet('color:#8a96a8'); fv.addWidget(self.l_cnt)
        r2 = QHBoxLayout(); fv.addLayout(r2)
        self.b_go = QPushButton('▶ 建索引'); self.b_go.setToolTip('照設定好的資料夾建索引（做好的不會重做）；資料夾在「打開 AI 大腦 2.0」那一頁選'); self.b_go.clicked.connect(self._go); r2.addWidget(self.b_go)
        self.b_stop = QPushButton('⏸ 停'); self.b_stop.clicked.connect(self._stop); r2.addWidget(self.b_stop); r2.addStretch(1)
        v.addStretch(1)
        self.gotS.connect(self._show); self.tm = QTimer(self); self.tm.timeout.connect(self.refresh); self.tm.start(2000)

    def open_web(self, key):
        """用瀏覽器開本機的手機網頁（跟手機一模一樣）."""
        try:
            if not self.E.cfg.get('web_on'): QMessageBox.information(self, 'AI 大腦 2.0', '要先在「設定 → 手機網頁」打開「開啟手機網頁」，畫面在那裡。'); return
            QDesktopServices.openUrl(QUrl(f"http://127.0.0.1:{int(self.E.cfg.get('web_port') or 8461)}/#tool/{key}"))
        except Exception as ex: QMessageBox.warning(self, 'AI 大腦 2.0', f'打不開：{ex}')

    def _call(self, fn):
        def go():
            try: r = fn()
            except Exception as ex: r = {'message': f'{type(ex).__name__}: {ex}'}
            try: self.gotS.emit({'_msg': (r or {}).get('message', '')})
            except RuntimeError: pass
        threading.Thread(target=go, name='B2PageDo', daemon=True).start()

    def _go(self):
        import vs_brain2 as B
        self._call(lambda: B.job_start(self.E))

    def _stop(self):
        import vs_brain2 as B
        self._call(lambda: B.job_stop(self.E, '在電腦版按了停'))

    def refresh(self, force=False):
        """每 2 秒（只有這一頁開著的時候）：在背景讀狀態，讀好再貼到畫面."""
        if self._busy or not (force or self.isVisible()): return
        self._busy = True

        def go():
            try:
                import vs_brain2 as B
                S = B.status(self.E)
            except Exception as ex: S = {'_err': f'{type(ex).__name__}: {ex}'}
            try: self.gotS.emit(S)
            except RuntimeError: pass                                              # 視窗關掉了
        threading.Thread(target=go, name='B2PageSt', daemon=True).start()

    def _show(self, S):
        if '_msg' in S:
            if S['_msg']:
                try: self.win.msg(S['_msg'], 8000)
                except Exception: pass
            self.refresh(True); return
        self._busy = False
        if S.get('_err'): self.l_head.setText('讀不到狀態'); self.l_msg.setText(S['_err']); return
        D = S.get('diag') or {}; n = S.get('n') or S.get('info') or {}; j = S.get('job') or {}; ev = (S.get('ev') or {}).get('job') or {}
        self.l_head.setText(D.get('head') or '')
        self.l_msg.setText(str(ev.get('msg') or '') if j.get('on') else '')
        self.l_lines.setText('<br>'.join(('<span style="color:#f0ad4e">%s</span>' if k == 'warn' else '%s') % str(t).replace('<', '&lt;') for k, t in (D.get('lines') or [])))
        f = lambda x: f'{int(n.get(x) or 0):,}'
        self.l_cnt.setText(f"共 {f('files')} 個（📷 {f('photos')}・🎞 {f('videos')}）・做好 {f('done')}・待做 {f('todo')}・壞檔 {f('bad')}" + (f"・模型 {S.get('model')}" if S.get('model') else '・還沒有模型') if n else '')
        on = bool(j.get('on')); self.b_go.setEnabled(not on and bool(S.get('roots'))); self.b_stop.setEnabled(on)
