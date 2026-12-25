"""탈것 상점: 가게 단추, 사기, 색과 번호판, 타고 달리기, 내리기, 친구 눈에 보이는지, 코인이 모자랄 때, SQL 값이 맞는지 확인한다."""
import asyncio, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
ROOT = Path(__file__).resolve().parent.parent
async def shop(part):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(1500)
        goods = await A.evaluate('()=>__t.RIDES54.map(v=>[v[0],v[2]])'); sql = (ROOT / 'calitown-ride54.sql').read_text(encoding='utf-8')
        assert {k: int(v) for k, v in re.findall(r"\('(\w+)', (\d+)\)", sql)} == dict(map(tuple, goods)); print('값이 SQL과 같음', goods)
        put = lambda x, z, ry=0: A.evaluate("([x,z,ry])=>{const p=__t.people.get(__t.me.id);p.x=x;p.z=z;p.ry=ry;p.dx32=p.dz32=0}", [x, z, ry])
        box = A.locator('#ride54d'); buy = box.locator('.acts54 button', has_text='사기'); at = lambda: A.evaluate("()=>{const p=__t.people.get(__t.me.id);return [p.x,p.z,p.ride54&&p.ride54.k]}")
        async def go(k, ms):
            await A.keyboard.down(k); t = A.evaluate("ms=>new Promise(f=>{const p=__t.people.get(__t.me.id);let x=p.x,z=p.z,best=0,t0=performance.now(),last=t0;(function s(n){const d=Math.hypot(p.x-x,p.z-z),dt=(n-last)/1000;if(dt>.1){best=Math.max(best,d/dt);x=p.x;z=p.z;last=n}n-t0>ms?f(best):requestAnimationFrame(s)})(t0)})", ms); v = await t; await A.keyboard.up(k); return v
        if part == 'shop':
            assert not await A.locator('#ride54').is_visible()
            await put(37, 15.2); await A.evaluate('()=>__t.setCam(0,14)'); await A.wait_for_timeout(2500); assert await A.inner_text('#ctx') == '탈것 구경하기'; await A.screenshot(path='tests/out/ride0.png')
            await A.click('#ctx'); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/ride1.png'); assert await box.locator('.list54 button').count() == 3
            await box.locator('.list54 button', has_text='자동차').click(); await box.locator('.colors54 button').nth(4).click(); await box.locator('input').fill('12캘3456<b>!'); await A.wait_for_timeout(700)
            await A.screenshot(path='tests/out/ride2.png'); await buy.click(); await A.wait_for_timeout(1500); print(await box.locator('.say54').inner_text()); assert (await A.inner_text('#coins')).strip() == '600'
            assert await box.locator('.acts54 button', has_text='바꾸기').is_disabled(); await box.locator('.colors54 button').nth(6).click(); await box.locator('.acts54 button', has_text='바꾸기').click(); await A.wait_for_timeout(700)
            row = await A.evaluate("()=>__t.ride54.mine()&&JSON.parse(localStorage.getItem('ride54.'+__t.me.id)).own"); print(row); assert row == [{'k': 'car', 'c': '#ff9fc0', 'p': '12캘3456'}] and (await A.inner_text('#coins')).strip() == '600'
            await box.locator('.acts54 button', has_text='돌아가기').click(); await box.locator('.list54 button', has_text='오토바이').click(); await buy.click(); await A.wait_for_timeout(600)
            await box.locator('.acts54 button', has_text='돌아가기').click(); await box.locator('.list54 button', has_text='자전거').click(); assert await box.locator('input').count() == 0; await buy.click(); await A.wait_for_timeout(600); await A.screenshot(path='tests/out/ride3.png')
            assert (await A.inner_text('#coins')).strip() == '250'; await box.locator('.acts54 button', has_text='돌아가기').click(); await box.locator('.list54 button', has_text='자동차').click(); await A.wait_for_timeout(500); await A.screenshot(path='tests/out/ride6.png'); await box.locator('header button').click()
        else:
            own = [{'k': 'bike', 'c': '#ff9a3d', 'p': ''}, {'k': 'moto', 'c': '#4fc38a', 'p': '34캘리'}, {'k': 'car', 'c': '#3f8cf0', 'p': '12캘3456'}]
            await A.evaluate("own=>{const k='ride54.'+__t.me.id;localStorage.setItem(k,JSON.stringify({own,last:'car'}))}", own); await A.reload(wait_until='commit'); await A.wait_for_function('()=>window.__t'); await A.wait_for_timeout(1500)
            # 그리느라 느려지면 빠르기를 못 잰다. 재는 동안만 그리기를 끈다.
            await A.evaluate('()=>{window.R0=__t.R.render;__t.R.render=()=>{}}')
            await put(-20, 22.5); await A.wait_for_timeout(300); walk = await go('ArrowRight', 1500); print('걷기', round(walk, 1)); top = {}
            for v in own:
                await put(-40, 22.5, 1.57); await A.evaluate("v=>__t.ride54.on(v)", v); await A.wait_for_timeout(400); top[v['k']] = await go('ArrowRight', 2600); await A.evaluate('()=>{__t.R.render=R0}'); await A.wait_for_timeout(500); await A.screenshot(path=f"tests/out/ride-{v['k']}.png"); assert (await at())[2] == v['k']; await A.evaluate("()=>__t.ride54.off(true)"); await A.evaluate('()=>{__t.R.render=()=>{}}')
            await A.evaluate('()=>{__t.R.render=R0}')
            print('빠르기', {k: round(v, 1) for k, v in top.items()}); assert walk < top['bike'] < top['moto'] < top['car'] < 18
            await put(0, 22.5, 0); await A.locator('#ride54').click(); await A.wait_for_timeout(400); assert (await at())[2] == 'car' and await A.inner_text('#ride54') == '내리기' and '빵빵' in await A.inner_text('#bJump')
            await A.click('#bJump'); assert await A.evaluate("()=>__t.people.get(__t.me.id).y") == 0
            await go('ArrowUp', 900); await go('ArrowRight', 700); await A.wait_for_timeout(500); await A.screenshot(path='tests/out/ride4.png')
            B = await open_game(ctx, 'B', errs); await B.bring_to_front(); await B.wait_for_timeout(6000); seen = await B.evaluate("()=>{const p=__t.people.get('aaaaaaaaaa');return [p.ride54,__t.ride54.cars.has('aaaaaaaaaa')]}"); print('친구가 본 탈것', seen); assert seen[0] == own[2] and seen[1]
            await B.evaluate("()=>{const a=__t.people.get('aaaaaaaaaa'),p=__t.people.get(__t.me.id);p.x=a.x+3;p.z=a.z+5;__t.setCam(0,16)}"); await B.wait_for_timeout(2500); await B.screenshot(path='tests/out/ride5.png')
            await A.bring_to_front(); off = await A.evaluate('''async()=>{const p=__t.people.get(__t.me.id),w=()=>new Promise(f=>setTimeout(f,500)),v=__t.ride54.riding,out=[];p.sit=true;await w();out.push(!p.ride54);p.sit=false;__t.ride54.on(v);await w();out.push(!!p.ride54);__t.enterRoom('pet');await w();out.push(!p.ride54&&!__t.ride54.cars.size&&getComputedStyle(document.querySelector('#ride54')).display==='none');__t.exitRoom();await w();__t.ride54.on(v);await w();out.push(!!p.ride54);return out}'''); print('저절로 내리기', off); assert all(off)
            await A.locator('#ride54').click(); await A.wait_for_timeout(500); assert (await at())[2] is None and '점프' in await A.inner_text('#bJump')
            await B.bring_to_front(); await B.wait_for_timeout(1500); assert await B.evaluate("()=>!__t.people.get('aaaaaaaaaa').ride54&&!__t.ride54.cars.size")
        print('errors', errs); assert not errs; await b.close()
asyncio.run(shop(sys.argv[1] if len(sys.argv) > 1 else 'shop'))
