"""이층집: 할아버지에게 증축, 계단을 걸어서 오르내리기, 2층 꾸미기, 다른 사람 화면에서 2층이 보이는지 확인한다."""
import asyncio, json, sys
from playwright.async_api import async_playwright
from common import *
BASE8 = [['bed',1,1,0],['sofa',1,7,0],['books',10,0,0],['table',7,5,0],['chair',6,5,3],['chair',9,5,1],['rug',6,4,0],['pot',12,8,0]]
ITEMS = [{'id': f'i{n}', 'k': k, 'x': x, 'z': z, 't': t, 'up': 0} for n, (k, x, z, t) in enumerate(BASE8)] + \
        [{'id': 'u1', 'k': 'canopy', 'x': 1, 'z': 1, 't': 0, 'up': 1}, {'id': 'u2', 'k': 'tent', 'x': 6, 'z': 1, 't': 0, 'up': 1}, {'id': 'u3', 'k': 'starrug', 'x': 5, 'z': 5, 't': 0, 'up': 1}, {'id': 'u4', 'k': 'moon', 'x': None, 'z': None, 't': 0, 'up': 0}]
def home(stairs, coins=2000):
    h = {'lot': '0-1:h3', 'style': 'two' if stairs else 'tri', 'wall': '#ffe9c9', 'roof': '#ff8fb1'}
    if stairs: h['up54'] = True
    return 'window.__home54=' + json.dumps({'id': 'aaaaaaaaaa', 'coins': coins, 'house': h, 'rev': 1, 'stairs': stairs, 'items': ITEMS if stairs else ITEMS[:8]}) + ';'
WHERE = "()=>{const p=__t.people.get(__t.me.id),r=__t.room;return r?{up:!!r.up,x:+(p.x-r.ox).toFixed(2),z:+(p.z-r.oz).toFixed(2),y:+p.g.position.y.toFixed(2)}:null}"

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        async def start(stairs, coins=2000, mode='eco'):
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script(f"localStorage.setItem('ct.quality38','{mode}');" + home(stairs, coins) + init_script({'A': player('aaaaaaaaaa', '테스트')}))
            A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(3500); return A, errs

        async def build():
            A, errs = await start(False)
            await A.evaluate("()=>__t.talkMain()"); await A.locator('#talk button', has_text='이층집 증축').click(); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/stairs0.png')
            await A.locator('#talk button', has_text='1,500코인으로').click(); await A.wait_for_timeout(1800)
            assert (await A.inner_text('#coins')).strip() == '500'
            await A.evaluate("()=>__t.enterRoom('h3')"); await A.wait_for_timeout(800); assert await A.evaluate("()=>__t.room.stair")
            await A.evaluate("()=>{__t.exitRoom()}"); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/stairs1.png')
            print('증축: 코인 2000 → 500, 계단 생김', errs); assert not errs
            P, e2 = await start(False, 300); await P.evaluate("()=>__t.talkMain()"); await P.locator('#talk button', has_text='이층집 증축').click(); await P.wait_for_timeout(700)
            assert await P.locator('#talk button', has_text='증축하기').count() == 0; print('코인이 모자라면 못 함', e2); assert not e2

        async def walk():
            A, errs = await start(True); await A.evaluate("()=>__t.enterRoom('h3')"); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/stairs2.png')
            # 옆에서는 못 올라간다
            await A.evaluate("()=>{const p=__t.people.get(__t.me.id),r=__t.room;p.x=r.ox+4.2;p.z=r.oz-1}"); await A.keyboard.down('ArrowRight'); await A.wait_for_timeout(1500); await A.keyboard.up('ArrowRight')
            w = await A.evaluate(WHERE); assert not w['up'] and w['x'] < 4.7 and w['y'] < .1, w
            # 앞에서 걸어 올라간다
            await A.evaluate("()=>{const p=__t.people.get(__t.me.id),r=__t.room;p.x=r.ox+6;p.z=r.oz+2.1}"); await A.wait_for_timeout(400); assert await A.inner_text('#ctx') == '2층으로 올라가기'
            await A.keyboard.down('ArrowUp'); top = 0
            for i in range(60):
                await A.wait_for_timeout(60); w = await A.evaluate(WHERE)
                if w['up']: break
                if w['y'] > 1.2 and top < 1.2: await A.screenshot(path='tests/out/stairs3.png')
                top = max(top, w['y'])
            await A.keyboard.up('ArrowUp'); print('올라간 높이', top, w); assert w['up'] and top > 2.5
            await A.wait_for_timeout(1300); await A.screenshot(path='tests/out/stairs4.png'); assert await A.inner_text('#ctx') == '1층으로 내려가기'
            await A.evaluate("()=>{const p=__t.people.get(__t.me.id),r=__t.room;p.x=r.ox+3;p.z=r.oz}"); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/stairs7.png')
            await A.evaluate("()=>{const p=__t.people.get(__t.me.id),r=__t.room;p.x=r.ox+6;p.z=r.oz-4.3}"); await A.wait_for_timeout(500)
            # 단추로 내려온다
            await A.click('#ctx')
            for i in range(80):
                await A.wait_for_timeout(60); w = await A.evaluate(WHERE)
                if not w['up']: break
            assert not w['up'], w; print('단추로 내려옴', w)
            # 조금 떨어진 곳에서 단추로 다시 올라간다
            await A.evaluate("()=>{const p=__t.people.get(__t.me.id),r=__t.room;p.x=r.ox+3.8;p.z=r.oz+2.4}"); await A.wait_for_timeout(500); await A.click('#ctx')
            for i in range(90):
                await A.wait_for_timeout(60); w = await A.evaluate(WHERE)
                if w['up']: break
            assert w['up'], w; await A.evaluate("()=>__t.exitRoom()"); await A.wait_for_timeout(300); assert await A.evaluate('()=>!__t.room'); print('단추로 올라감, 2층에서 바로 밖으로 나가기', errs); assert not errs

        async def edit():
            A, errs = await start(True); await A.evaluate("()=>document.querySelector('#decorate51').click()"); await A.wait_for_selector('#board51'); await A.wait_for_timeout(500); await A.screenshot(path='tests/out/stairs5.png')
            await A.locator('#living51 button', has_text='2층').click(); await A.wait_for_timeout(400)
            await A.locator('#living51 .rack51 .tile51', has_text='달님 조명').click(); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/stairs6.png')
            await A.locator('#living51 button', has_text='배치 저장').click(); await A.wait_for_timeout(600)
            it = await A.evaluate("()=>window.__home54.items"); up = [i['k'] for i in it if i['up'] == 1 and i['x'] is not None]; print('2층 가구', up, errs); assert 'moon' in up and len(up) == 4 and len([i for i in it if i['x'] is not None and not i['up']]) == 8 and not errs
        async def visit():
            # 친구가 같은 집에 들어와서 2층에서 만난다
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script("localStorage.setItem('ct.quality38','eco');" + home(True) + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구')}))
            A = await open_game(ctx, 'A', errs); B = await open_game(ctx, 'B', errs); await A.wait_for_timeout(3000)
            for q in (A, B): await q.evaluate("()=>__t.enterRoom('h3')")
            await A.wait_for_timeout(700); assert await B.evaluate('()=>__t.room.stair')
            assert await B.locator('#ctx', has_text='꾸미기').count() == 0
            put = "([x,z])=>{const p=__t.people.get(__t.me.id),r=__t.room;p.x=r.ox+x;p.z=r.oz+z}"
            seen = "()=>{const p=__t.people.get('bbbbbbbbbb');return p&&{x:p.g.position.x,y:p.g.position.y,z:p.g.position.z,v:p.g.visible}}"
            await B.bring_to_front(); await B.evaluate(put, [6, 2.1]); await B.keyboard.down('ArrowUp')
            for i in range(80):
                await B.wait_for_timeout(60)
                if (await B.evaluate(WHERE))['up']: break
            await B.keyboard.up('ArrowUp'); assert (await B.evaluate(WHERE))['up']; mine = await B.evaluate("()=>{const g=__t.people.get(__t.me.id).g.position;return{x:g.x,y:g.y,z:g.z}}")
            await A.bring_to_front(); await A.evaluate(put, [6, 2.1]); await A.keyboard.down('ArrowUp')
            for i in range(80):
                await A.wait_for_timeout(60)
                if (await A.evaluate(WHERE))['up']: break
            await A.keyboard.up('ArrowUp'); await A.evaluate(put, [3, -3]); await A.wait_for_timeout(1500)
            s = await A.evaluate(seen); await A.screenshot(path='tests/out/stairs8.png'); print('A가 본 친구', s, '친구 실제 자리', mine, errs)
            assert s and s['v'] and abs(s['y'] - 4.5) < .2 and abs(s['x'] - mine['x']) < 1 and abs(s['z'] - mine['z']) < 1 and not errs
        await asyncio.gather(build(), walk(), edit(), visit()); await b.close(); print('errors []')
asyncio.run(main())
