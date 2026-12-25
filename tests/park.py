"""주차장과 신호등: 세우기(5코인), 친구 화면, 꽉 참, 다시 타기, 멀리서 부르기, 시간이 끝나면 사라지기(park), 신호등 색과 안내(signal)를 확인한다."""
import asyncio, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
ROOT = Path(__file__).resolve().parent.parent
GO = "([x,z,ry])=>{const p=__t.people.get(__t.me.id);p.x=x;p.z=z;p.ry=ry;p.dx32=p.dz32=0}"
async def main(part):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        own = "for(const i of ['aaaaaaaaaa','bbbbbbbbbb'])localStorage.setItem('ride54.'+i,JSON.stringify({own:[{k:'moto',c:'#4fc38a',p:'34캘리'},{k:'car',c:i[0]==='a'?'#e8475f':'#3f8cf0',p:'12캘3456'}],last:'car'}));"
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + own + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(2500); car = {'k': 'car', 'c': '#e8475f', 'p': '12캘3456'}; ctxbtn = lambda: A.locator('#ctx')
        if part == 'signal':
            r = await A.evaluate("()=>[0,14,16,19,29,31].map(t=>__t.signal54.phase(t*1000))"); print(r); assert r == ['go', 'go', 'slow', 'stop', 'stop', 'go']
            assert await A.evaluate("()=>[...Array(20)].every((_,i)=>__t.signal54.phase((i*120+33)*1000)==='go')"); print('마을버스가 지날 때는 늘 초록')
            await A.evaluate("v=>{__t.ride54.on(v);__t.setCam(1.2,17);window.D0=Date.now}", car)
            for name, t in (('go', 5), ('stop', 22)):
                await A.evaluate("t=>{Date.now=()=>1800000000000-1800000000000%30000+t*1000}", t); await A.evaluate(GO, [8, 22.5, -1.57]); await A.wait_for_timeout(2500); await A.screenshot(path=f'tests/out/sig-{name}.png')
            await A.wait_for_timeout(500); await A.evaluate("t=>{Date.now=()=>1800000000000-1800000000000%30000+t*1000}", 3); await A.evaluate(GO, [3.0, 22.5, -1.57]); await A.wait_for_timeout(500); t = await A.inner_text('#toast'); print(t); assert '잘 지켰어' in t
            await A.evaluate("t=>{Date.now=()=>1800000000000-1800000000000%30000+t*1000}", 20); await A.evaluate(GO, [8, 22.5, -1.57]); await A.wait_for_timeout(15500); await A.evaluate(GO, [5, 22.5, -1.57]); await A.wait_for_timeout(200); await A.evaluate(GO, [2.6, 22.5, -1.57]); await A.wait_for_timeout(400); t = await A.inner_text('#toast'); print(t); assert '빨간불' in t
        else:
            sql = (ROOT / 'calitown-park54.sql').read_text(encoding='utf-8'); assert "coins - 5" in sql and "10 minutes" in sql
            await A.evaluate("()=>__t.setCam(0,17)"); await A.evaluate("v=>__t.ride54.on(v)", car); await A.evaluate(GO, [54.4, 14, 3.14]); await A.wait_for_timeout(2500); print(await A.inner_text('#ctx')); assert '3번 칸' in await A.inner_text('#ctx'); await A.screenshot(path='tests/out/park0.png')
            await A.click('#ctx'); await A.wait_for_timeout(1500); assert (await A.inner_text('#coins')).strip() == '995' and await A.evaluate("()=>!__t.ride54.riding&&__t.park54.shown.size===1"); await A.screenshot(path='tests/out/park1.png'); await A.wait_for_timeout(1500)
            assert '내 차 타기' in await A.inner_text('#ctx'); print(await A.inner_text('#ctx'))
            await A.evaluate("v=>__t.ride54.on(v)", car); assert await A.evaluate("()=>!__t.ride54.riding"); await A.evaluate(GO, [0, 14, 0]); await A.wait_for_timeout(300); await A.click('#ride54'); await A.wait_for_timeout(300); assert await A.evaluate("()=>__t.ride54.riding.k") == 'moto'; await A.click('#ride54')
            B = await open_game(ctx, 'B', errs); await B.bring_to_front(); await B.wait_for_timeout(5000); assert await B.evaluate("()=>[...__t.park54.shown.values()].map(o=>o.r.p+o.r.s).join()") == '12캘34563'; print('나중에 온 친구에게도 보임')
            await B.evaluate("()=>__t.setCam(0,17)"); await B.evaluate("v=>__t.ride54.on(v)", {**car, 'c': '#3f8cf0'}); await B.evaluate(GO, [54.4, 14.5, 3.14]); await B.wait_for_timeout(2000); t = await B.inner_text('#ctx'); print(t); assert '번 칸' in t and '3번' not in t; await B.click('#ctx'); await B.wait_for_timeout(1500); await B.screenshot(path='tests/out/park2.png'); assert await B.evaluate("()=>__t.park54.shown.size") == 2
            await A.bring_to_front(); await A.wait_for_timeout(2500); assert await A.evaluate("()=>__t.park54.shown.size") == 2; print('친구가 세운 차가 바로 보임')
            await A.evaluate("()=>__t.ride54.open()"); await A.wait_for_timeout(900); await A.locator('#ride54d .list54 button', has_text='자동차').click(); assert '3번 칸' in await A.inner_text('#ride54d .say54'); await A.locator('#ride54d .acts54 button', has_text='부르기').click(); await A.wait_for_timeout(1200); assert await A.evaluate("()=>__t.ride54.riding?.k==='car'&&__t.park54.shown.size===1"); print('부르기 됨')
            await A.evaluate("()=>{window.__park54s=3}"); await A.evaluate(GO, [48, 14, 3.14]); await A.wait_for_timeout(1500); await A.click('#ctx'); await A.wait_for_timeout(700); assert await A.evaluate("()=>__t.park54.shown.size") == 2; await A.wait_for_timeout(4500); assert await A.evaluate("()=>__t.park54.shown.size===1&&!__t.park54.mine"); print('시간이 끝나면 사라짐')
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'park'))
