"""가짜 친구 15명이 들어와 걷고, 30명이 들락날락하고, 옷을 바꾸고, 다 나간 뒤 메모리가 처음과 비슷한지 본다.
geo(형상), tex(텍스처), prog(셰이더) 수가 계속 늘면 어딘가 dispose가 빠진 거야."""
import asyncio, json
from playwright.async_api import async_playwright
from common import ARGS, BASE, player, init_script, open_game

STAT = """()=>{const m=__t.R.info.memory;return {people:__t.people.size,geo:m.geometries,tex:m.textures,prog:__t.R.info.programs.length,
heapMB:Math.round(performance.memory.usedJSHeapSize/1e6)}}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 412, 'height': 880})
        await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트')}))
        drv = await ctx.new_page(); await drv.goto(BASE + 'driver.html')
        errs = []
        A = await open_game(ctx, 'A', errs)
        await A.bring_to_front(); await A.wait_for_timeout(9000)
        async def stat(tag):
            await A.evaluate('()=>window.gc&&gc()')
            print(tag, json.dumps(await A.evaluate(STAT)), flush=True)
        await stat('처음')
        await drv.evaluate('()=>start(15,9)'); await A.wait_for_timeout(15000); await stat('15명')
        for _ in range(6):
            await drv.evaluate('()=>churn(5)'); await A.wait_for_timeout(2500)
        await A.wait_for_timeout(5000); await stat('30명 들락날락 뒤')
        for _ in range(4):
            await drv.evaluate('()=>restyle()'); await A.wait_for_timeout(3000)
        await stat('옷 4번 바꾼 뒤')
        await drv.evaluate('()=>{stop();for(const q of [...peers])leave(q)}'); await A.wait_for_timeout(6000); await stat('다 나간 뒤')
        print('errors', errs)
        await b.close()
asyncio.run(main())
