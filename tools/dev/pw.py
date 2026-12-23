"""手機頁測試：python3 pw.py <hash> <out.png> [status.json] [寬] [高]   （用攔截的方式給頁面假資料）"""
import os
import sys, json, asyncio, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import vs_webpage as W
from playwright.async_api import async_playwright
PAGE = W.PAGE if isinstance(W.PAGE, str) else W.PAGE.decode('utf-8')

async def main(hash_, out, canned, w, h, wait_ms=1500, js=None):
    errs = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300] + ' | ' + str(getattr(e, 'stack', ''))[:600])); pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
        async def handle(route):
            u = route.request.url; path = re.sub(r'^https?://[^/]+', '', u).split('?')[0]
            if path in ('/', '/index.html'): return await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=PAGE)
            if path == '/api/login': return await route.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'token': 't'}))
            for k, v in canned.items():
                if path == k or (k.endswith('*') and path.startswith(k[:-1])):
                    body = v
                    if isinstance(v, dict) and '_post' in v:
                        try: d = json.loads(route.request.post_data or '{}')
                        except Exception: d = {}
                        body = v['_post'].get(d.get('a'), v.get('_get', {'ok': True})) if route.request.method == 'POST' else v.get('_get', {'ok': True})
                    return await route.fulfill(status=200, content_type='application/json', body=json.dumps(body, ensure_ascii=False))
            if path.startswith('/api/'): return await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
            return await route.fulfill(status=404, body='')
        await pg.route('**/*', handle)
        await pg.goto('http://x.test/'); await pg.wait_for_timeout(400)
        try:
            await pg.fill('#pin', '1234'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
            if await pg.query_selector('#pin'):
                bt = await pg.query_selector('#pin ~ button, button.pill.acc');
                if bt: await bt.click()
        except Exception as ex: errs.append('login: ' + str(ex)[:200])
        await pg.wait_for_timeout(600)
        await pg.evaluate(f"location.hash = {json.dumps(hash_)}"); await pg.wait_for_timeout(wait_ms)
        r = None
        if js: r = await pg.evaluate(js); await pg.wait_for_timeout(500)
        await pg.screenshot(path=out, full_page=False)
        await b.close()
    return errs, r

if __name__ == '__main__':
    hash_, out = sys.argv[1], sys.argv[2]; canned = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else {}
    w = int(sys.argv[4]) if len(sys.argv) > 4 else 390; h = int(sys.argv[5]) if len(sys.argv) > 5 else 844
    errs, r = asyncio.run(main(hash_, out, canned, w, h))
    print('errors:', errs[:8]); print('r:', r)
