"""아파트: 할아버지에게 새로 짓기(이름 정하기), 친구 아파트 들러 보고 입주하기, 층마다 다른 방, 나가서 새 집 짓기를 확인한다."""
import asyncio, json
from playwright.async_api import async_playwright
from common import *
def who(i, name, f, n='무지개 아파트', lot='h3'): return {'id': i, 'name': name, 'shop': None, 'pets': [{'k': 'cloudpup', 'c': '#a9d4f7', 'n': '몽이', 'out': False}] if f == 1 else [], 'house': {'lot': lot, 'zone': '0-1', 'style': 'apt', 'wall': '#ffe6ee', 'roof': '#9a7bf0', 'apt54': {'n': n, 'f': f, 'by': 'bbbbbbbbbb'}}}
def setup(town, house=None): return 'window.__town54=' + json.dumps(town) + ';window.__home54=' + json.dumps({'id': 'aaaaaaaaaa', 'coins': 500, 'house': house, 'rev': 1, 'stairs': False, 'items': [{'id': 'i0', 'k': 'pupsofa', 'x': 2, 'z': 2, 't': 0, 'up': 0}]}) + ';'
ROOM = "()=>{const r=__t.room,p=__t.people.get(__t.me.id);return r&&{flat:r.flat,owner:r.owner,ox:r.ox,oz:r.oz,y:+p.g.position.y.toFixed(2),in:Math.abs(p.x-r.ox)<7&&Math.abs(p.z-r.oz)<6}}"
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        async def start(town, house=None):
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script("localStorage.setItem('ct.quality38','eco');" + setup(town, house) + init_script({'A': player('aaaaaaaaaa', '테스트')}))
            A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(3000); return A, errs
        async def build():
            A, errs = await start([who('cccccccccc', '다른집', 1, '해님', 'h5')], {'lot': 'h2', 'zone': '0-1', 'style': 'tri', 'wall': '#fff1dc', 'roof': '#2f7cf6'})
            await A.evaluate("()=>__t.talkMain()"); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/flat0.png')
            await A.locator('#talk button', has_text='아파트 짓기').click(); await A.wait_for_timeout(200); assert await A.locator('#talk button', has_text='해님').count() == 1
            await A.locator('#talk button', has_text='새 아파트 짓기').click(); await A.fill('#ftN', '별빛 마을'); await A.click('#ftGo'); await A.wait_for_timeout(800); await A.screenshot(path='tests/out/flat1.png')
            await A.click('#hGo'); await A.locator('#talk button', has_text='새 땅에 짓기').click(); await A.wait_for_timeout(200)
            assert await A.locator('#talk [data-lot="h5"]').is_disabled(); await A.locator('#talk [data-lot="h1"]').click(); await A.wait_for_timeout(1500)
            h = await A.evaluate('()=>window.__home54.house'); print('지음', h['lot'], h['apt54'], errs); assert h['apt54'] == {'n': '별빛 마을', 'f': 1, 'by': 'aaaaaaaaaa'} and h['lot'] == 'h1' and not errs
        async def join():
            A, errs = await start([who('bbbbbbbbbb', '하늘', 1), who('cccccccccc', '바다', 3)])
            await A.evaluate("()=>__t.talkMain()"); await A.locator('#talk button', has_text='아파트 짓기').click(); await A.locator('#talk button', has_text='무지개 아파트').click(); await A.wait_for_timeout(1200); await A.screenshot(path='tests/out/flat2.png')
            await A.locator('#sheet .flat54', has_text='바다').locator('button').click(); await A.wait_for_timeout(1500); r3 = await A.evaluate(ROOM); print('3층 방', r3); assert r3['flat'] == 3 and r3['owner'] == 'cccccccccc' and r3['in'] and r3['y'] == 0
            await A.evaluate("()=>__t.exitRoom()"); await A.wait_for_timeout(600); await A.wait_for_function("()=>document.querySelector('#ctx').textContent.includes('둘러보기')", timeout=9000); await A.click('#ctx'); await A.wait_for_timeout(300)
            await A.locator('#sheet .flat54', has_text='하늘').locator('button').click(); await A.wait_for_timeout(1500); r1 = await A.evaluate(ROOM); assert r1['flat'] == 1 and (r1['ox'], r1['oz']) != (r3['ox'], r3['oz']); await A.screenshot(path='tests/out/flat3.png')
            await A.evaluate("()=>__t.exitRoom()"); await A.wait_for_timeout(900); await A.click('#ctx'); await A.locator('#sheet .flat54', has_text='4층').locator('button').click(); await A.wait_for_timeout(2500)
            r4 = await A.evaluate(ROOM); print('4층 입주', r4); assert r4['flat'] == 4 and r4['owner'] == 'aaaaaaaaaa' and await A.locator('#toast').inner_text() != ''; await A.screenshot(path='tests/out/flat4.png')
            await A.evaluate("()=>{__t.exitRoom();const p=__t.people.get(__t.me.id);p.z-=9}"); await A.wait_for_timeout(2500); await A.screenshot(path='tests/out/flat5.png')
            await A.evaluate("()=>document.querySelector('#bHome').click()"); await A.wait_for_timeout(2500); assert (await A.evaluate(ROOM) or {}).get('flat') == 4; print('우리 집 단추로 4층', errs)
            await A.evaluate("()=>{__t.exitRoom();__t.talkMain()}"); await A.locator('#talk button', has_text='집 이주').click(); assert await A.locator('#talk button', has_text='새 집을 지어서').count() == 1
            assert not errs
        async def full():
            A, errs = await start([who('bbbbbbbbbb', '하늘', 1), who('cccccccccc', '바다', 3), who('dddddddddd', '구름', 2), who('eeeeeeeeee', '노을', 4)], {'lot': 'h2', 'zone': '0-1', 'style': 'tri', 'wall': '#fff1dc', 'roof': '#2f7cf6'})
            await A.evaluate("()=>__t.talkMain()"); await A.locator('#talk button', has_text='아파트 짓기').click(); assert await A.locator('#talk button', has_text='무지개').count() == 0
            await A.evaluate("()=>{document.querySelector('#talk').hidden=true;const p=__t.people.get(__t.me.id);p.x=12;p.z=28}"); await A.evaluate("()=>document.dispatchEvent(new Event('x'))"); await A.keyboard.down('ArrowDown'); await A.wait_for_timeout(200); await A.keyboard.up('ArrowDown'); await A.wait_for_timeout(2500); await A.screenshot(path='tests/out/flat6.png'); print('네 집 다 차면 목록에 없음', errs); assert not errs
        async def meet():
            town = [who('cccccccccc', '바다', 3), who('dddddddddd', '구름', 1)]; ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script("localStorage.setItem('ct.quality38','eco');" + setup(town) + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구')}))
            A = await open_game(ctx, 'A', errs); B = await open_game(ctx, 'B', errs); await A.wait_for_timeout(3000)
            for q in (A, B): await q.bring_to_front(); await q.evaluate("()=>__t.enterRoom('h3',3)"); await q.wait_for_timeout(500)
            await B.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=__t.room.ox-2;p.z=__t.room.oz}"); await B.keyboard.down('ArrowLeft'); await B.wait_for_timeout(400); await B.keyboard.up('ArrowLeft'); await B.wait_for_timeout(700)
            me = await B.evaluate("()=>{const p=__t.people.get(__t.me.id);return[p.x,p.z]}"); await A.bring_to_front(); await A.wait_for_timeout(1500)
            it = await A.evaluate("()=>{const p=__t.people.get('bbbbbbbbbb');return[p.g.position.x,p.g.position.z,p.g.position.y,p.g.visible]}"); print('3층에서 만남', it, me, errs)
            assert abs(it[0] - me[0]) < 1 and abs(it[1] - me[1]) < 1 and abs(it[2]) < .3 and it[3] and not errs
            await A.evaluate("()=>{__t.exitRoom();__t.enterRoom('h3',1)}"); await A.wait_for_timeout(500); assert (await A.evaluate(ROOM))['flat'] == 1
        await asyncio.gather(build(), join(), full(), meet()); await b.close(); print('errors []')
asyncio.run(main())
