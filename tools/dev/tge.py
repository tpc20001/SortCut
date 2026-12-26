"""🐢 vs_gentle：限速真的有效、內容一樣、叫停會停、FFmpeg 直接複製也壓得住."""
import os, sys, time, shutil, subprocess, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import vs_gentle as G
T = '/tmp/b2t/tge'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/a/s'); b = os.urandom(1 << 20); f = T + '/a/big.bin'
with open(f, 'wb') as o: [o.write(b) for _ in range(60)]
for i in range(300): open(f'{T}/a/s/{i}.jpg', 'wb').write(os.urandom(20000))
G.load = lambda *a, **k: (10.0, 5.0)
t = time.time(); G.copy2(f, T + '/x.bin', G.Pace((), 20)); d = time.time() - t; print(f'限 20 MB/s：63 MB 花 {d:.1f} 秒'); assert 2.4 < d < 5 and open(f, 'rb').read() == open(T + '/x.bin', 'rb').read()
G.load = lambda *a, **k: (None, None); t = time.time(); G.copy2(f, T + '/x.bin', G.Pace((), 200)); d = time.time() - t; print(f'看不到用量：{d:.1f} 秒'); assert d > 5
G.load = lambda *a, **k: (99.0, 5.0); st = []; P = G.Pace((), 200, stop=lambda: bool(st)); r = []
th = threading.Thread(target=lambda: r.append(1) if not G.shutil.os.path.exists('/nope') and _t(P) else None)
def _t(P):
    try: G.copy2(f, T + '/y.bin', P)
    except InterruptedError: return True
th.start(); time.sleep(1.5); assert not r and '很忙' in P.note, P.note; st.append(1); th.join(5); assert r and not os.path.exists(T + '/y.bin') and not os.path.exists(T + '/y.bin.vsg'); print('✔ 忙就停、叫停收乾淨')
G.load = lambda *a, **k: (10.0, 5.0); t = time.time(); G.copytree(T + '/a/s', T + '/s2'); print(f'300 個小檔 {time.time() - t:.2f} 秒'); assert len(os.listdir(T + '/s2')) == 300; G.rmtree(T + '/s2'); assert not os.path.exists(T + '/s2')
G.move(T + '/x.bin', T + '/z.bin'); assert not os.path.exists(T + '/x.bin')
v = T + '/v.avi'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=s=640x360:d=20', '-c:v', 'rawvideo', v], check=True); z = os.path.getsize(v) / 1e6
G.CAP = 60.0; t = time.time(); r = G.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-c', 'copy', T + '/w.avi'], 60); d = time.time() - t; print(f'FFmpeg 直接複製 {z:.0f} MB：{d:.1f} 秒（{z / d:.0f} MB/s）', r.returncode, r.stderr[-200:]); assert r.returncode == 0 and z / d < 100 and abs(os.path.getsize(T + '/w.avi') / 1e6 - z) < 1
shutil.rmtree(T); print('✔ 全過')
