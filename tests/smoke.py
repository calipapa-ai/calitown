"""혼자 접속해서 뜨는지, 에러가 없는지, 버스 타고 다른 동네 갔다 오는지 확인하고 스크린샷을 남긴다."""
import asyncio, sys
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 412, 'height': 880})
        await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트')}))
        errs = []
        A = await open_game(ctx, 'A', errs)
        await A.wait_for_timeout(9000)
        await A.screenshot(path='tests/out/smoke-plaza.png')
        print('zone', await A.evaluate('()=>__t.zone'), 'people', await A.evaluate('()=>__t.people.size'))
        await A.evaluate("()=>{__t.ride('0-2');setTimeout(()=>__t.busRide37.skip(),1500)}"); await A.wait_for_timeout(10000)
        print('after bus', await A.evaluate('()=>__t.zone'))
        await A.evaluate("()=>{__t.ride('0-1');setTimeout(()=>__t.busRide37.skip(),1500)}"); await A.wait_for_timeout(10000)
        await A.screenshot(path='tests/out/smoke-back.png')
        print('errors', errs)
        await b.close()
        sys.exit(1 if errs else 0)
asyncio.run(main())
