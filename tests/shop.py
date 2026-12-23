"""코코 리빙: 매일 5가지씩 바뀌는 상점, 모든 물건이 돌아가며 나오는지, 새 가구 모델과 SQL 목록이 맞는지, 동물 가게 그림을 확인한다."""
import asyncio, sys, re, json
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
ROOT = Path(__file__).resolve().parent.parent

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        async def day(n, shots=False):
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script("localStorage.setItem('ct.quality38','eco');const N=Date.now.bind(Date);Date.now=()=>N()+%d*864e5;" % n + init_script({'A': player('aaaaaaaaaa', '테스트')}))
            A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(2000)
            await A.evaluate("()=>document.querySelector('#store51').click()"); await A.wait_for_selector('#living51 .grid51 .tile51')
            names = await A.locator('#living51 .grid51 .tile51 strong').all_inner_texts()
            fresh = await A.locator('#living51 .grid51 .tile51 small', has_text='새로 왔어').count()
            if shots:
                await A.screenshot(path='tests/out/shop0.png'); await A.click('#close51')
                cat = await A.evaluate('()=>__t.catalog51'); sql = ''.join((ROOT / f).read_text(encoding='utf-8') for f in ('calitown-furniture54.sql', 'calitown-pup54.sql'))
                rows = {m[0]: tuple(map(int, m[1:4])) for m in re.findall(r"\('(\w+)', (\d+), (\d+), (\d+), \w+\)", sql)}
                new = {v[0]: tuple(v[2:5]) for v in cat[24:]}; assert new == rows, (new, rows)
                await A.evaluate("()=>{__t.enterRoom('pet')}"); await A.wait_for_timeout(2500); await A.screenshot(path='tests/out/shop1.png')
                await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x-=0;p.z-=5}"); await A.wait_for_timeout(1500)
                if await A.locator('#ctx.on').count(): await A.click('#ctx'); await A.wait_for_timeout(400); await A.locator('#talk button', has_text='데려가기').first.click(); await A.wait_for_timeout(600); assert await A.locator('#talk button', has_text='구름 강아지').count() == 1; await A.screenshot(path='tests/out/shop2.png')
            await ctx.close(); assert not errs, errs; return names, fresh
        got = await asyncio.gather(day(0, True), day(1), day(2)); seen = [set(g[0]) for g in got]
        print('하루 물건', [len(s) for s in seen], '새 물건', [g[1] for g in got], '날마다 바뀐 수', len(seen[1] - seen[0]), len(seen[2] - seen[1]))
        assert all(len(s) == 15 + 7 and sum('구름 강아지' in n or n == '레몬 주스 기계' for n in s) == 7 for s in seen) and len(seen[1] - seen[0]) == 5 and got[1][1] == 5
        print('errors []'); await b.close()
asyncio.run(main())
