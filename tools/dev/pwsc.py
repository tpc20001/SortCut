"""🚦 效能調度頁：沒設定／連上／連不到，手機和寬螢幕（先跑 tsc.py 產生 sched_view.json）."""
import os, sys, json, asyncio, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import pw
from playwright.async_api import async_playwright
async def main():
    V = json.load(open('/tmp/b2t/sched_view.json', encoding='utf-8')); errs = []; off = dict(V, on=False, has_key=False, mode='off', tip='效能調度：還沒設定中央網址和金鑰', dot='#6b7280', mine=[], open='', url=''); bad = dict(V, mode='fallback', dot='#ef4444', tip='效能調度：連不到中央（保底，照原本的方式跑）（連不到中央（URLError））'); X = {'v': V}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (390, 1200):
            ctx = await b.new_context(viewport={'width': w, 'height': 900}); pg = await ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            async def handle(route):
                path = re.sub(r'^https?://[^/]+', '', route.request.url).split('?')[0]
                if path == '/': return await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=pw.PAGE)
                body = {'/api/login': {'ok': True, 'token': 't'}, '/api/sched': X['v'], '/api/dispatch/btn': {'mode': X['v']['mode'], 'tip': X['v']['tip'], 'url': X['v']['open'], 'dot': X['v']['dot']}, '/api/yield': {'ok': True, 'th_on': False, 'th_gpu': 75, 'alert': None, 'heat': {'why': '可以轉', 'sens': {'板子｜VRM': 61.2}}, 'heat_cpu': 80, 'heat_board_max': 85, 'heat_board': 'auto'}}.get(path, {'ok': True}); return await route.fulfill(status=200, content_type='application/json', body=json.dumps(body, ensure_ascii=False))
            await pg.route('**/*', handle); await pg.goto('http://x.test/'); await pg.wait_for_timeout(400); await pg.fill('#pin', '1234'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(600)
            for n, v in (('on', V), ('off', off), ('bad', bad)):
                X['v'] = v; await pg.evaluate("location.hash='tool/who'"); await pg.wait_for_timeout(200); await pg.evaluate("location.hash='tool/disp'"); await pg.wait_for_timeout(5300 if n != 'off' else 700); await pg.screenshot(path=f'/tmp/b2t/sc_{w}_{n}.png')
            await pg.evaluate("location.hash='tool/heat'"); await pg.wait_for_timeout(900); await pg.screenshot(path=f'/tmp/b2t/sc_{w}_heat.png'); assert await pg.locator('#lvb').count() == 0 and await pg.locator('header #dsp').count() == 1
        print('errs', errs); await b.close()
asyncio.run(main())
