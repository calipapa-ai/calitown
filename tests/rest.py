"""조이스틱이나 방향키를 오래 누르고 있을 때 30장면으로 떨어지지 않는지, 정말 안 만질 때만 쉬는지 본다. 쉬는 시간 25초를 3초로 줄여서 잰다.
사용: python rest.py [페이지]"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
OUT = Path(__file__).parent / 'out'; PAGE = sys.argv[1] if len(sys.argv) > 1 else 'test.html'
src = (OUT / PAGE).read_text(encoding='utf-8'); assert src.count('now-input52>25000') == 1
(OUT / ('rest-' + PAGE)).write_text(src.replace('now-input52>25000', 'now-input52>3000').replace('sport45.draw(dt);R.render(S,cam);', 'sport45.draw(dt);window.n54=(window.n54||0)+1;'), encoding='utf-8')
# 시험 컴퓨터의 그리기 속도와 상관없게, 실제로 그리지는 않고 그리려고 한 횟수만 센다.
COUNT = "ms=>new Promise(ok=>{const a=window.n54;setTimeout(()=>ok(Math.round((window.n54-a)*1000/ms)),ms)})"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 160, 'height': 220}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + init_script({'A': player('aaaaaaaaaa', '테스트')}))
        A = await open_game(ctx, 'A', errs, 'rest-' + PAGE); await A.wait_for_timeout(9000)
        await A.keyboard.down('ArrowRight'); await A.wait_for_timeout(4500); held = await A.evaluate(COUNT, 4000); await A.keyboard.up('ArrowRight')
        await A.wait_for_timeout(4500); rest = await A.evaluate(COUNT, 4000)
        print(PAGE, '누르고 있을 때', held, '안 만질 때', rest, errs); await b.close()
        assert held > 38 and rest <= 33 and not errs; print('errors []')
asyncio.run(main())
