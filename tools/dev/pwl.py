"""🧪 分析頁截圖（先跑過 tl.py）：python3 pwl.py"""
import sys, json, asyncio, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pw
from playwright.async_api import async_playwright
C = json.load(open('/tmp/b2t/lab_c.json', encoding='utf-8')); D = json.load(open('/tmp/b2t/lab.json')); posts = []; errs = []
img = open('/tmp/b2t/lab/紅色/p0.jpg', 'rb').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, hh, out in ((390, 2000, 'm'), (1280, 1500, 'd')):
            pg = await (await b.new_context(viewport={'width': w, 'height': hh}, device_scale_factor=1)).new_page(); await pg.add_init_script("localStorage.setItem('vsLbKD','1')"); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            async def hd(r):
                u = r.request.url; path = re.sub(r'^https?://[^/]+', '', u).split('?')[0]; J = lambda o: r.fulfill(status=200, content_type='application/json', body=json.dumps(o, ensure_ascii=False))
                if path == '/': return await r.fulfill(status=200, content_type='text/html; charset=utf-8', body=pw.PAGE)
                if path == '/api/login': return await J({'ok': True, 'token': 't'})
                if path == '/api/b2': return await r.fulfill(status=200, content_type='image/jpeg', body=img)
                if path == '/api/b2lab':
                    if r.request.method == 'POST': posts.append(json.loads(r.request.post_data)); return await J({'ok': True})
                    return await J(C['R'] if 'a=run' in u else C['S'])
                return await J({'ok': True})
            await pg.route('**/*', hd); await pg.goto('http://x.test/'); await pg.wait_for_timeout(400); await pg.fill('#pin', '1234'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(700)
            await pg.evaluate("location.hash='#tool/b2lab'"); await pg.wait_for_timeout(2500); await pg.click('[data-l=kd][data-k=s]'); await pg.wait_for_timeout(300); await pg.screenshot(path=f'/tmp/b2t/lab_{out}.png')
            print(await pg.evaluate("[document.documentElement.scrollWidth, innerWidth]"))
            if out == 'm':
                await pg.fill('#lbQ', '帽子'); await pg.wait_for_timeout(2300); print('打字留著', await pg.input_value('#lbQ')); await pg.click('[data-l=add]'); await pg.click('[data-l=mk]'); await pg.click('[data-l=q] >> nth=1'); await pg.wait_for_timeout(300)
        await b.close()
    print(posts, 'errs', [e for e in errs if 'map' not in e])
asyncio.run(main())
