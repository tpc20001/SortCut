"""V0.7.18 🧠 AI 找照片：真的跑一次（Windows 雲端）——一鍵安裝 → 下載模型 → 建索引 → 中文／英文找照片 → 以圖搜圖 → 比一比 → 人臉.
用法：python tools/t_ai_real.py <工作資料夾> [模型名 ...]
照片：COCO 的貓、熊、停車標誌、客廳＋自己畫的紅藍兩張；insightface 的合照 t1.jpg（＋左右翻過來的一張）測人臉."""
import os, sys, time, json, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t_xfer import eng
import vs_ai as A

PICS = {'cats': 'http://images.cocodataset.org/val2017/000000039769.jpg', 'bear': 'http://images.cocodataset.org/val2017/000000000285.jpg',
        'stop': 'http://images.cocodataset.org/val2017/000000000724.jpg', 'room': 'http://images.cocodataset.org/val2017/000000000139.jpg'}
T1 = 'https://raw.githubusercontent.com/deepinsight/insightface/master/python-package/insightface/data/images/t1.jpg'


def until(f, sec, what):
    t = time.time()
    while time.time() - t < sec:
        v = f()
        if v: return v
        time.sleep(2)
    raise RuntimeError(f'等太久：{what}')


def main():
    W = sys.argv[1]; MS = sys.argv[2:] or ['nllb-clip-base-siglip__v1']
    data = os.path.join(W, 'data'); ph = os.path.join(W, 'photos'); fc = os.path.join(W, 'faces'); [os.makedirs(x, exist_ok=True) for x in (data, ph, fc)]
    e = eng(data); e.log.err = lambda m: print('ERR', m)
    t = time.time(); print(A.install(e))
    until(lambda: not A.state(e)['inst']['run'], 1800, '安裝'); S = A.state(e); print('安裝', round(time.time() - t), '秒', S['inst'])
    assert S['installed'], S['inst']
    for m in MS + ['buffalo_l']:
        t = time.time(); print(A.download(e, m))
        until(lambda: not A._G(e)['dl'][m]['run'], 3600, '下載 ' + m); print(m, A._G(e)['dl'][m]['msg'], round(time.time() - t), '秒')
        assert A.have_model(e, m), A._G(e)['dl'][m]
    for k, u in PICS.items(): urllib.request.urlretrieve(u, os.path.join(ph, k + '.jpg'))
    from PIL import Image, ImageOps
    for n, c in (('red', (220, 30, 30)), ('blue', (30, 40, 220))): Image.new('RGB', (400, 300), c).save(os.path.join(ph, n + '.jpg'))
    urllib.request.urlretrieve(T1, os.path.join(fc, 't1.jpg')); ImageOps.mirror(Image.open(os.path.join(fc, 't1.jpg'))).save(os.path.join(fc, 't1_flip.jpg'))
    A.set_models(e, MS); r = A.index(e, [ph, fc]); print(r); assert r['ok'], r
    ix = until(lambda: (lambda x: x if x and not x.get('run') and x.get('stage') == 'done' else None)(A.state(e)['index']), 1800, '建索引'); print('索引', ix['msg'])
    assert ix['done'] == 8 and not ix.get('err'), ix
    ok = True; out = []; tally = {}
    nm = lambda x: os.path.splitext(os.path.basename(x['p']))[0]
    for m in MS:
        en = '英文' in A.INFO[m][3]
        Q = ([('cat', 'cats'), ('a bear', 'bear'), ('stop sign', 'stop'), ('red', 'red'), ('people at a party', 't1')] if en else
             [('貓', 'cats'), ('貓咪', 'cats'), ('兩隻貓在睡覺', 'cats'), ('熊', 'bear'), ('停車標誌', 'stop'), ('紅色', 'red'), ('一群人合照', 't1'), ('客廳', 'room')])
        for q, want in Q:
            r = A.search(e, text=q, models_=[m], k=4); rows = r.get('res', {}).get(m, {}).get('rows') or []
            top = nm(rows[0]) if rows else '?'; good = top == want or (want == 't1' and top.startswith('t1'))
            out.append(f"{'✔' if good else '✖'} {m} 「{q}」 → {[(nm(x), x['s']) for x in rows]} {r.get('ms')}ms")
            ok = ok and good; tally.setdefault(m, [0, 0]); tally[m][0] += good; tally[m][1] += 1
        if m.startswith('nllb'):                                                 # NLLB 語言碼比一比：哪個對中文最好
            for pre in ('zho_Hant', ''):
                for q in ('貓咪', '小貓', '一隻熊', '狗狗'):
                    r = A.search(e, text=q, models_=[m], k=8, raw=True, prefix=pre); rows = r.get('res', {}).get(m, {}).get('rows') or []
                    out.append(f"  探 {pre or '(無)'} 「{q}」 → {[(nm(x), x['s']) for x in rows[:3]]}")
        r = A.search(e, path=os.path.join(fc, 't1_flip.jpg'), models_=[m], k=3); top = nm(r['res'][m]['rows'][0])
        out.append(f"{m} 以圖搜圖(t1_flip) → {[(nm(x), x['s']) for x in r['res'][m]['rows']]}"); ok = ok and top.startswith('t1')
    b = A.bench(e, MS, n=8); out.append('比一比：' + json.dumps(b.get('rows'), ensure_ascii=False))
    # 人臉
    t = time.time(); print(A.faces(e))
    fx = until(lambda: (lambda x: x if x and not x.get('run') and x.get('stage') == 'done' else None)(A.state(e)['faces']), 1800, '找臉'); out.append(f"人臉：{fx['msg']}（{round(time.time() - t)} 秒）")
    P = A.people(e, mn=1); out.append(f"人：{[(p['id'], p['n']) for p in P['rows']]}・臉 {P['faces']}")
    two = [p for p in P['rows'] if p['n'] == 2]
    if len(two) < 4: ok = False; out.append('✖ 同一張照片左右翻過來，大部分的人應該認得出是同一個人（每人 2 張）')
    if P['rows']:
        p0 = P['rows'][0]; A.name_person(e, p0['id'], '測試阿明', '家人'); R = A.person(e, p0['id'])['rows']; out.append(f"阿明的照片：{[nm(x) for x in R]}")
        assert A.face_thumb(e, p0['cover'])[:2] == b'\xff\xd8'
        assert any(p['name'] == '測試阿明' and p['kind'] == '家人' for p in A.people(e, kind='家人', mn=1)['rows'])
    out.append('準度：' + '、'.join(f'{m} {a}/{b}' for m, (a, b) in tally.items()))
    print('\n'.join(out)); A.shutdown(e)
    try: print(open(os.path.join(data, 'ai', 'worker.log'), encoding='utf-8').read()[-2500:])
    except Exception: pass
    if os.environ.get('AI_COMPARE'): print('（比較模式：不因找錯失敗）'); ok = True
    assert ok, '找錯了'
    print('AI REAL OK')


if __name__ == '__main__': main()
