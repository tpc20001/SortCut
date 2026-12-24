import os
import sys, json, asyncio, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import pw
from playwright.async_api import async_playwright
async def main():
    canned = json.load(open('/tmp/b2t/st_who.json', encoding='utf-8')); errs = []; canned['/api/perf'] = {'ok': True, 'time': '10:50', 'cpu': 55, 'ram': 40, 'ram_total': 64e9, 'ram_used': 26e9, 'gpu': {'name': 'RTX 3060', 'util': 70, 'enc': 40, 'dec': 30, 'mem': 8000, 'mem_t': 12288, 'temp': 66}, 'hist': {}, 'jobs': {'th': 1, 'cv': 0, 'cut': 0}, 'disks': [{'label': 'F: 資料', 'media': 'HDD', 'busy': 20, 'total': 4e12, 'free': 1e12}, {'label': 'C: 系統', 'media': 'SSD', 'busy': 3, 'total': 1e12, 'free': 5e11}]}
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={'width': 390, 'height': 900}, device_scale_factor=2); pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        async def handle(route):
            path = re.sub(r'^https?://[^/]+', '', route.request.url).split('?')[0]
            if path == '/': return await route.fulfill(status=200, content_type='text/html; charset=utf-8', body=pw.PAGE)
            if path == '/api/login': return await route.fulfill(status=200, content_type='application/json', body='{"ok":true,"token":"t"}')
            if path in canned: return await route.fulfill(status=200, content_type='application/json', body=json.dumps(canned[path], ensure_ascii=False))
            return await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
        await pg.route('**/*', handle); await pg.goto('http://x.test/'); await pg.wait_for_timeout(400)
        await pg.fill('#pin', '1234'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(800)
        await pg.evaluate("sysPopOpen('pf')"); await pg.evaluate("document.querySelector('.sysPopW').style.height='88%'"); await pg.wait_for_timeout(2600)
        await pg.evaluate("document.querySelector('.pfW').scrollIntoView({block:'end'})"); await pg.wait_for_timeout(200)
        await pg.screenshot(path='/tmp/b2t/sh_pfw.png'); print('errs', errs); await b.close()
asyncio.run(main())
