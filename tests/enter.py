"""첫 화면의 소개 영상 확인: 건너뛰기, 끝까지 보기, 다시 열기, 새로고침, 영상을 못 불러올 때.
사용: python enter.py [webm 폴더]  (mp4를 못 읽는 시험용 브라우저라면 같은 이름의 webm 폴더를 준다)"""
import asyncio, sys, mimetypes
from pathlib import Path
from playwright.async_api import async_playwright
from common import *

INTRO = Path(__file__).resolve().parent.parent / 'intro'
WEBM = Path(sys.argv[1]) if len(sys.argv) > 1 else None
OUT = Path(__file__).parent / 'out'
AUDIO = "window.ctxs=[];const AC=window.AudioContext;window.AudioContext=class extends AC{constructor(...a){super(...a);ctxs.push(this)}};"

async def serve(route):
    f = INTRO / (route.request.url.split('/intro/')[1].split('?')[0] or 'index.html')
    if WEBM and f.suffix == '.mp4':
        return await route.fulfill(body=(WEBM / (f.stem + '.webm')).read_bytes(), content_type='video/webm')
    await route.fulfill(body=f.read_bytes(), content_type=mimetypes.guess_type(f.name)[0])

async def visit(b, size, who=None, broken=False, tail=''):
    ctx = await b.new_context(viewport=size, has_touch=True)
    await ctx.route('**/intro/**', (lambda r: r.abort()) if broken else serve)
    await ctx.add_init_script(AUDIO + init_script({'A': player('aaaaaaaaaa', '테스트')}).replace("sessionStorage.setItem('ct.enter54','1');", ''))
    p = await ctx.new_page(); errs = []
    p.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await p.goto(BASE + 'test.html' + ('?u=A' if who else '') + tail, wait_until='commit')
    await p.wait_for_function('()=>window.__t', timeout=60000)
    return p, errs

ON = '()=>enter54.on'
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        phone = {'width': 390, 'height': 844}

        async def skip():
            p, errs = await visit(b, phone, 'A'); f = p.frame_locator('#enter54 iframe')
            await f.locator('#leave').wait_for(); await p.wait_for_timeout(1500); await p.screenshot(path=OUT / 'enter0.png')
            await f.locator('#skip').click(); await p.wait_for_timeout(1200); await p.screenshot(path=OUT / 'enter1.png')
            assert await p.evaluate(ON)
            await f.locator('#leave').click(); await p.wait_for_function('()=>!enter54.on'); await p.wait_for_timeout(5000)
            await p.screenshot(path=OUT / 'enter2.png')
            print('건너뛰기: 마을 음악', await p.evaluate("()=>ctxs.map(c=>c.state)"), '남은 영상', await p.locator('iframe[title*=소개]').count())
            await p.reload(wait_until='commit'); await p.wait_for_function('()=>window.__t', timeout=60000); again = await p.evaluate(ON); assert not again
            await p.evaluate("()=>document.querySelector('#filmMenu53').click()"); await f.locator('#start').wait_for(); assert await p.evaluate(ON)
            print('건너뛰기: 새로고침 때 안 나옴, 메뉴로 다시 열림', errs); assert not errs

        async def whole():
            p, errs = await visit(b, {'width': 1280, 'height': 760}); f = p.frame_locator('#enter54 iframe')
            await f.locator('#start').click(); await p.wait_for_timeout(800); await p.screenshot(path=OUT / 'enter3.png')
            while await f.locator('#skip').is_visible(): await f.locator('#skip').click(); await p.wait_for_timeout(250)
            assert not await f.locator('#leave').is_visible()
            await f.locator('a.go').click(); await p.wait_for_function('()=>!enter54.on'); await p.locator('#make').wait_for(state='visible')
            await p.click('#film53'); await f.locator('#start').wait_for(); assert p.url.count('test.html')
            print('끝까지: 처음 온 사람은 옷장으로, 옷장 버튼으로 다시 열림', errs); assert not errs

        async def broken():
            p, errs = await visit(b, phone, 'A', True); await p.click('#enter54 > button'); assert not await p.evaluate(ON)
            q, e2 = await visit(b, phone, 'A', tail='#ct-take=%5B%5D'); assert not await q.evaluate(ON)
            print('영상이 안 와도 건너뛰기 됨, 캘리랩에서 쿠폰 들고 오면 바로 마을', errs + e2); assert not errs + e2

        await asyncio.gather(skip(), whole(), broken())
        await b.close()
asyncio.run(main())
