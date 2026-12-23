import os
import sys, json, asyncio, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'app'))
import pw
from playwright.async_api import async_playwright
async def main():
    canned = json.load(open('/tmp/b2t/st_who.json', encoding='utf-8')); errs = []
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
        await pg.evaluate("location.hash='#tool/who'"); await pg.wait_for_timeout(2600)
        h = await pg.query_selector('.whoC[data-k="b2"] [data-h]'); await h.scroll_into_view_if_needed(); bx = await h.bounding_box()
        await pg.mouse.move(bx['x'] + bx['width'] * 0.7, bx['y'] + 25); await pg.wait_for_timeout(300)
        tip = await pg.evaluate("document.querySelector('.whoTip')?.innerText"); print('tip:', tip)
        await pg.screenshot(path='/tmp/b2t/sh_who_tip.png', clip={'x': 0, 'y': max(0, bx['y'] - 330), 'width': 390, 'height': 420})
        # 表格
        await pg.evaluate("document.querySelector('#whoR details').open=true"); n = await pg.evaluate("document.querySelectorAll('#whoTb tr').length"); print('table rows:', n)
        # 第二次更新後卡片還在（沒有重畫整塊）
        k1 = await pg.evaluate("document.querySelectorAll('.whoC').length"); await pg.wait_for_timeout(2300); k2 = await pg.evaluate("document.querySelectorAll('.whoC').length"); print('cards', k1, k2)
        await b.close()
    print('errs', [e for e in errs if 'map' not in e])
asyncio.run(main())
