"""의상샵: 가게 앞 단추, 입어 보기, 사기, 벗기, 코인이 모자랄 때, 옷장에 나오는지, 친구 눈에도 보이는지, SQL 값이 맞는지 확인한다."""
import asyncio, re
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
ROOT = Path(__file__).resolve().parent.parent
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구')}))
        A = await open_game(ctx, 'A', errs); B = await open_game(ctx, 'B', errs); await A.bring_to_front(); await A.wait_for_timeout(2500)
        goods = await A.evaluate('()=>__t.DRESS54.map(v=>[v[1],v[2]])'); sql = (ROOT / 'calitown-dress54.sql').read_text(encoding='utf-8')
        assert {k: int(v) for k, v in re.findall(r"\('(\w+)', (\d+)\)", sql)} == dict(map(tuple, goods)); print('값이 SQL과 같음', len(goods))
        await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=10.5;p.z=-11}"); await A.keyboard.down('ArrowUp'); await A.wait_for_timeout(250); await A.keyboard.up('ArrowUp'); await A.wait_for_timeout(2200); await A.screenshot(path='tests/out/dress0.png')
        assert await A.inner_text('#ctx') == '의상샵 구경하기'; await A.click('#ctx'); await A.wait_for_timeout(2500); await A.screenshot(path='tests/out/dress1.png')
        shop = A.locator('#dress54d'); assert await shop.locator('.grid54 button').count() == 12
        for n, name in ((2, '천사 날개'), (3, '공주 드레스'), (4, '황금 왕관')):
            await shop.locator('.grid54 button', has_text=name).click(); await A.wait_for_timeout(300); await shop.locator('.acts54 button', has_text='사기').click(); await A.wait_for_timeout(500)
            await A.screenshot(path=f'tests/out/dress{n}.png'); assert await shop.locator('.acts54 button', has_text='벗기').count() == 1; await shop.locator('.acts54 button', has_text='돌아가기').click(); await A.wait_for_timeout(300)
        assert (await A.inner_text('#coins')).strip() == '100'
        await shop.locator('.grid54 button', has_text='우주복').click(); assert await shop.locator('.acts54 button', has_text='사기').is_disabled()
        await shop.locator('header button').click(); await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=10.5;p.z=-11;p.ry=Math.PI}"); await A.wait_for_timeout(2500); await A.screenshot(path='tests/out/dress5.png')
        await B.bring_to_front(); await B.wait_for_timeout(5000); look = await B.evaluate("()=>{const l=__t.people.get('aaaaaaaaaa').look;return [l.back54,l.fit,l.hat]}"); print('친구가 본 옷', look); assert look == ['angel', 'princess', 'crown']
        await A.bring_to_front(); await A.evaluate("()=>document.querySelector('#bLook').click()"); await A.wait_for_timeout(500); await A.locator('#parts button', has_text='등').last.click(); await A.wait_for_timeout(600); await A.screenshot(path='tests/out/dress6.png')
        t = await A.inner_text('#choices'); print('옷장 등 칸', t.split()); assert '천사 날개' in t and '용 날개' not in t and '4가지 더' in t
        await A.locator('#choices button', has_text='없음').click(); await A.click('#go'); await A.wait_for_timeout(500); assert await A.evaluate("()=>__t.me.back54") == 'none'
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main())
