"""🧠 AI 大腦 2.0：在 Windows 雲端真的跑一次（V0.9.04；以前是測 1.0）.
python tools/t_ai.py <工作資料夾> [模型…]　沒給模型＝假模型（平均顏色，不用下載）；給了＝真的一鍵安裝 AI 元件、下載模型.
掃描 → 照片 → 影片 → 搜尋（中文、好幾樣、以圖找圖、日期）→ 壞檔清單 → 🧪 分析（比模型、比加速）→ 鎖定 → 重開後馬上找."""
import os, sys, time, json, subprocess, shutil, tempfile, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_xfer import eng
import vs_ai as A, vs_brain2 as B, vs_lab2 as L
PICS = {'貓/cats': '000000039769', '熊/bear': '000000000285', '停車標誌/stop': '000000000724', '客廳/room': '000000000139'}
FAKE = len(sys.argv) < 3


def until(f, sec, what):
    t = time.time()
    while time.time() - t < sec:
        v = f()
        if v: return v
        time.sleep(1)
    raise RuntimeError(f'等太久：{what}｜{json.dumps(B.G["ev"], ensure_ascii=False)[:1500]}')


def make(ph, ff):
    from PIL import Image
    C = {'紅色': (220, 25, 25), '藍色': (25, 35, 220), '綠色': (25, 200, 40)}
    for n, c in C.items():
        d = os.path.join(ph, n); os.makedirs(d, exist_ok=True)
        for i in range(4): Image.new('RGB', (400 + i, 300), tuple(max(0, x - i * 5) for x in c)).save(os.path.join(d, f'{n}{i}.jpg'), quality=90)
        subprocess.run([ff, '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x%02x%02x%02x:s=640x360:r=25:d=30' % c, '-g', '50', '-pix_fmt', 'yuv420p', os.path.join(d, f'{n} 影片.mp4')], check=True)
    if not FAKE:
        for k, u in PICS.items():
            f = os.path.join(ph, k.replace('/', os.sep) + '.jpg'); os.makedirs(os.path.dirname(f), exist_ok=True); urllib.request.urlretrieve(f'http://images.cocodataset.org/val2017/{u}.jpg', f)
            subprocess.run([ff, '-loglevel', 'error', '-y', '-loop', '1', '-i', f, '-t', '24', '-r', '25', '-vf', 'scale=640:-2', '-g', '50', '-pix_fmt', 'yuv420p', f[:-4] + ' 影片.mp4'], check=True)
    open(os.path.join(ph, '壞的.jpg'), 'wb').write(b'not a jpeg'); open(os.path.join(ph, '壞的.mp4'), 'wb').write(b'x' * 500)


def main():
    W = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); MS = sys.argv[2:] or ['fake']; data = os.path.join(W, 'data'); ph = os.path.join(W, '測試照片'); os.makedirs(data, exist_ok=True); os.makedirs(ph, exist_ok=True)
    ff = shutil.which('ffmpeg'); assert ff and shutil.which('ffprobe'), '要有 ffmpeg'
    e = eng(data); e.ff = ff; e.ffprobe = shutil.which('ffprobe'); e.root = W; e.data = data; e.log.err = lambda *m: print('ERR', *m); e.log.w = lambda *m: print('LOG', *m)
    class Cfg(dict):
        def set(s, k, v): s[k] = v
    e.cfg = Cfg(e.cfg); make(ph, ff); t = time.time()
    if FAKE: A.py_exe = lambda E: sys.executable; A.installed = lambda E: True
    else:
        print(A.install(e)); until(lambda: not A.state(e)['inst']['run'], 1800, '安裝'); S = A.state(e); print('安裝', round(time.time() - t), '秒', S['inst']); assert S['installed'], S['inst']
        for m in MS: t = time.time(); print(A.download(e, m)); until(lambda: not A._G(e)['dl'][m]['run'], 3600, '下載 ' + m); print(m, A._G(e)['dl'][m]['msg'], round(time.time() - t), '秒'); assert A.have_model(e, m)
    e.cfg.set('ai_models', MS); e.cfg.set('b2_roots', [{'path': ph, 'photo': True, 'video': True}]); t = time.time(); print(B.job_start(e))
    until(lambda: not B.job_get(e).get('on') and not (B.G['ev'].get('job') or {}).get('run'), 1200, '建索引'); st = B.status(e); n = st['n']; print('建索引', round(time.time() - t), '秒', n, st['diag'], B.speed(e))
    k = 3 * 5 + (0 if FAKE else 8); assert n['done'] == k and n['bad'] == 2 and not n['todo'], n
    assert all(x['why'] for x in B.listing(e, st=-1)['items'])
    nm = lambda r: [os.path.basename(x['path']) for x in r['items'][:4]]; bad = []
    for q, w in [('紅色', '紅色'), ('藍色', '藍色')] + ([] if FAKE else [('貓', 'cats'), ('一隻熊', 'bear'), ('停車標誌', 'stop'), ('客廳', 'room')]):
        t = time.time(); r = B.search(e, q); g = r.get('ok') and w in nm(r)[0]; print('✔' if g else '✖', q, nm(r) if r.get('ok') else r, round(time.time() - t, 2), '秒'); bad += [] if g else [q]
    r = B.search(e, '紅色、藍色'); print('好幾樣', nm(r), r['terms']); assert len(r['terms']) == 2
    if not FAKE:                                                                  # V0.9.13 兩個詞用真的照片測（貓那張照片裡真的有兩支遙控器）
        for q, w in (('貓、遙控器', 'cats'), ('熊、草地', 'bear'), ('電視、椅子', 'room')): r = B.search(e, q); g = w in ' '.join(nm(r)[:2]); print('✔' if g else '✖', q, nm(r), [(x['score'], x['z']) for x in r['items'][:6]], r['terms']); bad += [] if g else [q]
    if not FAKE:                                                                  # V0.9.14 診斷：單獨一個詞、整句話各自排第幾（不算對錯）
        for q in ('電視', '椅子', '電視和椅子', '沙發', '餐桌', '有電視和椅子的房間', '貓', '遙控器', '貓和遙控器'): r = B.search(e, q); print('🔬', q, [(os.path.basename(x['path']), x['score']) for x in r['items'][:7]])
    i = next(x['id'] for x in B.listing(e, kind='p')['items'] if '綠色' in x['path']); r = B.search(e, '', like=i); print('以圖找圖', nm(r)); assert '綠色' in nm(r)[1]
    assert not B.search(e, '紅色', t0=time.time() + 86400)['items']
    # 🧪 分析
    L.post(e, {'a': 'dir', 'p': ph}); S = L.state(e); print('考題', [q['q'] for q in S['qs']]); assert '紅色' in [q['q'] for q in S['qs']]
    for kind in ('m', 's'):
        r = L.start(e, kind=kind); print(r); assert r['ok'], r; time.sleep(2); until(lambda: not L.state(e)['run'], 1800, '分析'); x = L.result(e, r['id']); print('建議', x['best'], x['end'], x['why'])
        for w in x['wfs']: print('  ', w['name'], w['st'], w.get('err', ''), w.get('dev'), '全部', w.get('wall'), '秒 抽', w.get('t_ext'), '算', w.get('t_emb_v'), '退回', w.get('fb'), '像', w.get('sim'), w.get('sc'))
        assert x['end'] == 'done' and x['wfs'][0]['st'] == 'done' and x['wfs'][0]['bad'] == (2 if kind == 'm' else 1), x['wfs'][0]
    assert len(x['wfs']) == 7 and all(w['st'] == 'done' for w in x['wfs']); print(L.post(e, {'a': 'lock', 'id': x['id'], 'w': 's1'}))
    B.stop_all(); B.G['w'] = None; t = time.time(); r = B.search(e, '紅色'); print('重開後第一次找', round(time.time() - t, 1), '秒（含開工人、載入模型）', nm(r)); assert r['ok'] and '紅色' in nm(r)[0]
    # V0.9.12 指定一張不存在的顯示卡：不能當掉（自己退回 CPU），專門算圖的那個要說「開不起來」
    B.stop_all(); B.G['w'] = None; os.environ['VS_GPU_DML'] = '9'; r = B.search(e, '紅色'); print('指定不存在的卡 → 搜尋', r.get('ok'), nm(r)); assert r['ok'] and '紅色' in nm(r)[0]
    p = subprocess.Popen([A.py_exe(e), '-I', os.path.join(os.path.dirname(B.__file__), 'vs_b2_worker.py'), '--data', str(A.adir(e)), '--embed', MS[0]], stdin=subprocess.PIPE, stdout=subprocess.PIPE); h8 = p.stdout.read(8); n_, d_ = __import__('struct').unpack('<ii', h8); m_ = p.stdout.read(d_).decode('utf-8') if n_ < 0 else ''; print('另一張卡的程式', n_, m_); assert FAKE or n_ == -1 and m_; p.kill(); os.environ.pop('VS_GPU_DML')
    print((B.ddir(e) / 'worker.log').read_text(encoding='utf-8', errors='replace')[-2500:]); B.stop_all()
    assert not bad, f'這幾個沒找到對的：{bad}'
    print('AI TEST OK')
    os._exit(0)


if __name__ == '__main__': main()
