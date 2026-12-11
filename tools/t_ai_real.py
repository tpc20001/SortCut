"""V0.7.18 🧠 AI 找照片：真的跑一次（Windows 雲端）——一鍵安裝（下載 Python＋套件）→ 下載模型 → 建索引 → 中文／英文找照片 → 以圖搜圖 → 比一比.
用法：python tools/t_ai_real.py <工作資料夾> [模型名 ...]
照片：COCO 的兩隻貓（網路下載）＋自己畫的紅、藍、綠、白四張. 找「貓」第一名要是貓、找「紅色」第一名要是紅的."""
import os, sys, time, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_xfer import eng
import vs_ai as A

CATS = 'http://images.cocodataset.org/val2017/000000039769.jpg'


def until(f, sec, what):
    t = time.time()
    while time.time() - t < sec:
        v = f()
        if v: return v
        time.sleep(2)
    raise RuntimeError(f'等太久：{what}')


def main():
    W = sys.argv[1]; MS = sys.argv[2:] or ['nllb-clip-base-siglip__v1']
    data = os.path.join(W, 'data'); ph = os.path.join(W, 'photos'); os.makedirs(data, exist_ok=True); os.makedirs(ph, exist_ok=True)
    e = eng(data); e.log.err = lambda m: print('ERR', m)
    t = time.time(); r = A.install(e); print(r)
    until(lambda: not A.state(e)['inst']['run'], 1800, '安裝'); S = A.state(e); print('安裝', round(time.time() - t), '秒', S['inst'])
    assert S['installed'], S['inst']
    for m in MS:
        t = time.time(); print(A.download(e, m))
        until(lambda: not A._G(e)['dl'][m]['run'], 3600, '下載 ' + m); print(m, A._G(e)['dl'][m], round(time.time() - t), '秒')
        assert A.have_model(e, m), A._G(e)['dl'][m]
    urllib.request.urlretrieve(CATS, os.path.join(ph, 'cats.jpg'))
    from PIL import Image  # CI 的 Python 有裝 pillow（畫測試圖用）
    for n, c in (('red', (220, 30, 30)), ('blue', (30, 40, 220)), ('green', (30, 200, 40)), ('white', (250, 250, 250))): Image.new('RGB', (400, 300), c).save(os.path.join(ph, n + '.jpg'))
    A.set_models(e, MS); r = A.index(e, [ph]); print(r); assert r['ok'], r
    ix = until(lambda: (lambda x: x if x and not x.get('run') and x.get('stage') == 'done' else None)(A.state(e)['index']), 1800, '建索引'); print('索引', ix)
    assert ix['done'] == 5 and not ix.get('err'), ix
    ok = True; out = []
    for m in MS:
        en = '英文' in A.INFO[m][3]
        for q, want in ((('a photo of cats' if en else '貓'), 'cats'), (('red' if en else '紅色'), 'red'), (('two cats sleeping on a pink blanket' if en else '兩隻貓在睡覺'), 'cats')):
            r = A.search(e, text=q, models_=[m], k=5); rows = r.get('res', {}).get(m, {}).get('rows') or []
            top = os.path.splitext(os.path.basename(rows[0]['p']))[0] if rows else '?'
            out.append(f'{m} 「{q}」 → {top} {[(os.path.basename(x["p"]), x["s"]) for x in rows]} {r.get("ms")}ms')
            if top != want: ok = False
        cid = next(x['id'] for x in A.search(e, text='貓' if not en else 'cat', models_=[m])['res'][m]['rows'] if 'cats' in x['p'])
        r = A.search(e, path=os.path.join(ph, 'red.jpg'), models_=[m], k=3); out.append(f'{m} 以圖搜圖(red.jpg) → {[(os.path.basename(x["p"]), x["s"]) for x in r["res"][m]["rows"]]}')
        if os.path.basename(r['res'][m]['rows'][0]['p']) != 'red.jpg': ok = False
    b = A.bench(e, MS, n=5); out.append('比一比：' + json.dumps(b.get('rows'), ensure_ascii=False))
    print('\n'.join(out)); A.shutdown(e)
    try: print(open(os.path.join(data, 'ai', 'worker.log'), encoding='utf-8').read()[-3000:])
    except Exception: pass
    assert ok, '找錯了'
    print('AI REAL OK')


if __name__ == '__main__': main()
