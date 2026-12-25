"""버스 여행: 1분 동안 마을 길, 터널, 바다, 숲을 지나는지(full), 바로 내리기와 연결이 끊겼을 때(skip) 확인하고 스크린샷을 남긴다."""
import asyncio, sys, time
from playwright.async_api import async_playwright
from common import *
async def main(part):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + init_script({'A': player('aaaaaaaaaa', '테스트')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(2500); look = A.locator('#ride37 button').first; quick = A.locator('#ride37 button').last
        if part == 'full':
            t0 = time.time(); await A.evaluate("()=>{__t.ride('0-6')}"); inside = False
            for at, name, want in ((4, 'town', 0), (15, 'tunnel', 0), (19, 'tunnel-in', 1), (26, 'sea', 0), (31, 'sea-in', 1), (36, 'forest', 0), (41, 'forest-in', 1), (47, 'tunnel2', 0), (55, 'arrive', 0)):
                if inside != bool(want): await look.click(); inside = bool(want)
                await A.wait_for_timeout(max(0, int((t0 + at - time.time()) * 1000))); await A.screenshot(path=f'tests/out/bus-{name}.png')
            await A.wait_for_function("()=>!document.querySelector('#ride37').classList.contains('on')", timeout=30000); took = time.time() - t0; print('걸린 시간', round(took)); assert 52 < took < 75
        else:
            t0 = time.time(); await A.evaluate("()=>{__t.ride('0-6')}"); await A.wait_for_timeout(1500); await quick.click(); await A.wait_for_function("()=>!document.querySelector('#ride37').classList.contains('on')", timeout=20000); print('바로 내리기', round(time.time() - t0, 1)); assert time.time() - t0 < 12
        await A.wait_for_timeout(1500); r = await A.evaluate("()=>{const p=__t.people.get(__t.me.id);return [__t.zone,Math.round(p.x),Math.round(p.z),p.g.visible,document.body.classList.contains('riding37')]}"); print(r); assert r[0] == '0-6' and 9 < r[1] < 14 and r[3] and not r[4]; await A.screenshot(path='tests/out/bus-end.png')
        if part == 'skip':
            await A.evaluate("()=>{window.__fail54=true;__t.ride('0-2')}"); await A.wait_for_timeout(1200); await quick.click(); await A.wait_for_timeout(5000); r = await A.evaluate("()=>[__t.zone,document.body.classList.contains('riding37'),__t.people.get(__t.me.id).g.visible]"); print('연결이 끊기면', r); assert r == ['0-6', False, True]
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'full'))
