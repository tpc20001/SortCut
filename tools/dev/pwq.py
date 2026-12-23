"""2.0 頁：日期、壞檔清單、以圖找圖的按鈕（先跑過 mkst.py）."""
import sys, json, asyncio, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pw
from playwright.async_api import async_playwright
st = json.load(open('/tmp/b2t/st_idle.json', encoding='utf-8'))['/api/b2']['_get']; posts = []; errs = []; img = open('/tmp/b2t/lab/紅色/p0.jpg', 'rb').read()
IT = [{'id': i, 'path': f'F:\\旅遊\\海邊\\IMG_{i}.jpg', 'kind': 'vp'[i % 2], 'size': 3e6, 'mtime': 1.7e9, 'dur': 60, 'nf': 3, 'state': 1, 'err': '', 'ts': 12, 'segs': []} for i in range(1, 13)]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await (await b.new_context(viewport={'width': 390, 'height': 1500})).new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('dialog', lambda d: asyncio.ensure_future(d.accept()))
        async def hd(r):
            path = re.sub(r'^https?://[^/]+', '', r.request.url).split('?')[0]; J = lambda o: r.fulfill(status=200, content_type='application/json', body=json.dumps(o, ensure_ascii=False))
            if path == '/': return await r.fulfill(status=200, content_type='text/html; charset=utf-8', body=pw.PAGE)
            if path == '/api/login': return await J({'ok': True, 'token': 't'})
            if path == '/api/b2':
                if r.request.method == 'GET': return await (r.fulfill(status=200, content_type='image/jpeg', body=img) if 'a=' in r.request.url else J(st))
                d = json.loads(r.request.post_data); a = d.get('a')
                if a in ('list', 'search'):
                    d['img'] = bool(d.get('img')); posts.append(d)
                    if d.get('st'): return await J({'ok': True, 'total': 2, 'items': [dict(x, state=d['st'], why='等太久都沒有畫面（硬碟太忙或被限速）') for x in IT[:2]]})
                    return await J({'ok': True, 'total': 12, 'items': IT, 'n_frames': 99, 'ms': 5, 'terms': ['牛仔褲', '短髮'] if a == 'search' else None})
                if a != 'dirs': posts.append(d)
                return await J({'ok': True, 'dirs': []})
            return await J({'ok': True})
        await pg.route('**/*', hd); await pg.goto('http://x.test/'); await pg.wait_for_timeout(400); await pg.fill('#pin', '1234'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(700)
        await pg.evaluate("location.hash='#tool/b2'"); await pg.wait_for_timeout(2500); posts.clear()
        await pg.click('[data-b2=auto]'); await pg.click('[data-b2=bad]'); await pg.wait_for_timeout(700); await pg.screenshot(path='/tmp/b2t/q_bad.png')
        await pg.click('[data-b2=gone]'); await pg.wait_for_timeout(500); await pg.click('[data-gc]'); await pg.wait_for_timeout(500)
        await pg.select_option('#b2D', '7'); await pg.wait_for_timeout(400); await pg.fill('#b2Q', '牛仔褲 短髮'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(600); await pg.click('[data-lk="1"]'); await pg.wait_for_timeout(600)
        await pg.set_input_files('#b2Im', '/tmp/b2t/lab/紅色/p0.jpg'); await pg.wait_for_timeout(900); await pg.screenshot(path='/tmp/b2t/q_img.png'); await b.close()
    for x in posts: print(x)
    print('errs', [e for e in errs if 'map' not in e])
asyncio.run(main())
