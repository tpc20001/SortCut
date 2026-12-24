"""🚦 效能調度頁：沒設定／連上／連不到，手機和寬螢幕（先跑 tsc.py 產生 sched_view.json）."""
import os, sys, json, asyncio, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import pw
from playwright.async_api import async_playwright
async def main():
    V = json.load(open('/tmp/b2t/sched_view.json', encoding='utf-8')); errs = []; off = dict(V, on=False, has_key=False, linked=False, central=None, mine=[], app='', url=''); bad = dict(V, linked=False, central=None, why='連不到中央（1060 的 TikLive 沒開、或這台的 Tailscale 沒連）'); X = {'v': V}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (390, 1200):
            ctx = await b.new_context(viewport={'width': w, 'height': 900}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            async def handle(route):
                path = re.sub(r'^https?://[^/]+', '', route.request.url).split('?')[0]
                if path == '/': return await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=pw.PAGE)
                body = {'/api/login': {'ok': True, 'token': 't'}, '/api/sched': X['v']}.get(path, {'ok': True}); return await route.fulfill(status=200, content_type='application/json', body=json.dumps(body, ensure_ascii=False))
            await pg.route('**/*', handle); await pg.goto('http://x.test/'); await pg.wait_for_timeout(400); await pg.fill('#pin', '1234'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(600)
            for n, v in (('on', V), ('off', off), ('bad', bad)):
                X['v'] = v; await pg.evaluate("location.hash='tool/who'"); await pg.wait_for_timeout(200); await pg.evaluate("location.hash='tool/disp'"); await pg.wait_for_timeout(700); await pg.screenshot(path=f'/tmp/b2t/sc_{w}_{n}.png')
        print('errs', errs); await b.close()
asyncio.run(main())
