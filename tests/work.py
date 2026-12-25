"""할아버지 마을 공사: 설계도 사기, 자리 정하기, 공사 시작, 친구에게 '내일 오렴', 다음 날 완성, 치우기(flow, next), 부딪힘과 다리와 터널과 길 찾기(body)를 확인한다."""
import asyncio, json, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
ROOT = Path(__file__).resolve().parent.parent
GO = "([x,z,ry])=>{const p=__t.people.get(__t.me.id);p.x=x;p.z=z;p.ry=ry;p.dx32=p.dz32=0}"
async def main(part):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');if(!localStorage.getItem('mock.day'))localStorage.setItem('mock.day','5');" + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(2000)
        async def said(p):  # 할아버지 말은 한 글자씩 나온다. 다 나올 때까지 기다린다.
            old, n = None, 0
            for _ in range(50):
                t = await p.inner_text('#tSay')
                n = n + 1 if t and t == old and t != '어디 보자…' else 0
                if n == 4: return t
                old = t; await p.wait_for_timeout(350)
            return old
        async def talk(p):
            await p.evaluate("()=>{if(!window.R0){window.R0=__t.R.render}__t.R.render=()=>{}}"); await p.evaluate(GO, [-4.2, 16, 3.14]); await p.wait_for_timeout(900); await p.click('#ctx'); first = await said(p)
            await p.click('#talk button:has-text("마을 공사 문의")'); t = await said(p); await p.evaluate('()=>{__t.R.render=R0}'); return first, t
        if part == 'flow':
            sql = (ROOT / 'calitown-work54.sql').read_text(encoding='utf-8'); assert 'coins - 500' in sql
            for k, _, w, d in await A.evaluate("()=>__t.work54.KINDS"): assert (f"when '{k}' then array[{w},{d}]" in sql) or (k == 'park' and f'else array[{w},{d}]' in sql), k
            print('크기와 값이 SQL과 같음')
            await A.evaluate("()=>{__t.my.house={zone:'0-1',lot:'h3'}}")
            print(await talk(A)); await A.screenshot(path='tests/out/work-menu.png'); await A.click('.works54 button:has-text("호수")'); await A.wait_for_timeout(1500); await A.click('#talk button:has-text("설계도 받기")'); await A.wait_for_timeout(1800); assert (await A.inner_text('#coins')).strip() == '500'
            await A.click('#talk button:has-text("자리 정하러")'); await A.wait_for_timeout(600); assert await A.locator('#place54 .go54').is_disabled(); print('길 위:', await A.inner_text('#place54 p'))
            spot = await A.evaluate("()=>{let q=null,bd=1e9;for(let x=-60;x<61;x+=2)for(let z=-90;z<0;z+=2){const d=Math.hypot(x,z+50);if(d<bd&&__t.work54.fits({k:'lake',x,z,r:0})===true){bd=d;q=[x,z]}}return q}")
            await A.evaluate(GO, [spot[0], spot[1] + 8, 3.14]); await A.evaluate("()=>__t.setCam(0,22)"); await A.wait_for_timeout(1200); await A.screenshot(path='tests/out/work-place.png'); print(spot, await A.inner_text('#place54 p')); assert not await A.locator('#place54 .go54').is_disabled()
            await A.click('#place54 .go54'); await A.wait_for_timeout(1500); assert await A.evaluate("()=>__t.work54.mine.st==='set'&&__t.work54.shown.size===1&&!__t.work54.placing"); await A.screenshot(path='tests/out/work-set.png')
            print(await talk(A)); await A.click('#talk button:has-text("다 했어요")'); await A.wait_for_timeout(900); t = await said(A); print(t); assert '내일 오렴' in t; await A.click('#talk button:has-text("네!")')
        elif part == 'next':
            await A.evaluate("()=>{__t.my.house={zone:'0-1',lot:'h3'};localStorage.setItem('mock.work54',JSON.stringify([{id:1,zone:'0-1',o:'aaaaaaaaaa',n:'테스트',k:'lake',x:2,z:-50,r:0,st:'build',built:5}]));__t.work54.see(0)}")
            B = await open_game(ctx, 'B', errs); await B.bring_to_front(); await B.evaluate("()=>{__t.my.house={zone:'0-1',lot:'h4'}}"); await B.wait_for_timeout(3500); assert await B.evaluate("()=>[...__t.work54.shown.values()][0].w.s") == 'build'
            t = await talk(B); print('친구에게:', t); assert '공사 중' in t[1] and '내일 오렴' in t[1]
            await A.bring_to_front(); await A.evaluate("()=>{localStorage.setItem('mock.day','6');__t.work54.see(0)}"); await A.wait_for_timeout(1500); assert await A.evaluate("()=>[...__t.work54.shown.values()][0].w.s") == 'done'
            t = await talk(A); print('다음 날:', t); assert '다 완성했단다' in t[0] and '또 뭐 도와줄까' in t[0]
            await A.click('.foot54 button:has-text("치우기")'); await A.wait_for_timeout(300); await A.click('#talk button:has-text("호수 치우기")'); await A.wait_for_timeout(300); await A.click('#talk button:has-text("네, 치워")'); await A.wait_for_timeout(1200); assert await A.evaluate("()=>__t.work54.shown.size===0"); print('치우기 됨')
        else:
            sp = await A.evaluate("()=>{const f=(k,r,cz)=>{let q=null,bd=1e9;for(let x=-90;x<91;x+=2)for(let z=-95;z<0;z+=2){const d=Math.hypot(x-cz,z+60);if(d<bd&&__t.work54.fits({k,x,z,r})===true){bd=d;q={k,x,z,r}}}return q};return[f('river',1,-30),f('tunnel',1,40),f('lake',0,8)]}"); R, T, L = sp; print(sp)
            W = [{**w, 'id': i + 1, 'zone': '0-1', 'o': 'aaaaaaaaaa', 'n': '테스트', 'st': 'build', 'built': 1} for i, w in enumerate(sp)]
            await A.evaluate("w=>{localStorage.setItem('mock.work54',JSON.stringify(w));__t.work54.see(0)}", W); await A.wait_for_timeout(1200)
            async def walk(x, z, ry, key, ms):
                await A.evaluate("()=>__t.setCam(0,18)"); await A.evaluate(GO, [x, z, ry]); await A.wait_for_timeout(200); await A.keyboard.down(key); await A.wait_for_timeout(ms); await A.keyboard.up(key); return await A.evaluate("()=>{const p=__t.people.get(__t.me.id);return[p.x,p.z,p.g.position.y]}")
            await A.evaluate("()=>{window.R0=__t.R.render;__t.R.render=()=>{}}")
            p = await walk(R['x'] - 6, R['z'], 1.57, 'ArrowRight', 2600); print('강에 막힘', p); assert p[0] < R['x'] - 2
            p = await walk(L['x'] - 11, L['z'], 1.57, 'ArrowRight', 3000); print('호수에 막힘', p); assert p[0] < L['x'] - 5
            p = await walk(T['x'] - 7, T['z'], 1.57, 'ArrowRight', 2600); print('터널 지나감', p); assert p[0] > T['x'] + 5
            assert await A.evaluate("w=>__t.work54.fits(w)", {'k': 'bridge', 'x': R['x'], 'z': R['z'] + 3, 'r': 1}) is True; assert await A.evaluate("w=>__t.work54.fits(w)", {'k': 'bridge', 'x': R['x'] + 1, 'z': R['z'] + 3, 'r': 1}) is not True
            W.append({**W[0], 'k': 'bridge', 'z': R['z'] + 3, 'id': 9}); await A.evaluate("w=>{localStorage.setItem('mock.work54',JSON.stringify(w));__t.work54.see(0)}", W); await A.wait_for_timeout(1200)
            await A.evaluate("()=>{window.TOP=0;setInterval(()=>{TOP=Math.max(TOP,__t.people.get(__t.me.id).g.position.y)},20)}"); p = await walk(R['x'] - 7, R['z'] + 3, 1.57, 'ArrowRight', 2600); top = await A.evaluate('()=>TOP'); print('다리 건너감', p, round(top, 2)); assert p[0] > R['x'] + 5 and 1 < top < 1.6
            r = await A.evaluate("([a,b])=>{const q=__t.nav54.find(a,b,1.15);return q&&Math.round(q.length)}", [{'x': R['x'] - 9, 'z': R['z'] + 3}, {'x': R['x'] + 9, 'z': R['z'] + 3}]); print('길 찾기 강 건너기', r); assert r and r < 45
            await A.evaluate("()=>{__t.R.render=R0;__t.setCam(1.2,18)}"); await A.evaluate(GO, [T['x'] + 7, T['z'] + 1, 1.57]); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/work-tunnel.png')
            await A.evaluate("()=>__t.setCam(.5,18)"); await A.evaluate(GO, [T['x'] + .5, T['z'], 1.57]); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/work-tunnel2.png')
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'flow'))
