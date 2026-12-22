"""친구 3명이 같은 동네에서 만나는 상황.
- A가 걷는 동안 B 화면에 보이는 A 위치 오차
- 각자 보낸 위치 메시지 수(초당), presence 호출 횟수
- B가 옷을 빠르게 8번 바꿀 때 presence 호출이 30초에 4번 이하인지, 마지막 옷이 A에게 보이는지
- 어디서든 채팅이 닿는지
"""
import asyncio, sys
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game

P = {'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이'), 'C': player('cccccccccc', '빠비', '10-1')}

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 360, 'height': 640})
        await ctx.add_init_script(init_script(P))
        errs, pg = [], {}
        for k in 'ABC':
            pg[k] = await open_game(ctx, k, errs)
        A, B, C = pg['A'], pg['B'], pg['C']
        await A.bring_to_front(); await A.wait_for_timeout(8000)
        for x in pg.values():
            await x.evaluate('()=>{window.__tx=0;window.__pt=0;window.__ptl=[]}')
        await A.evaluate("""()=>{const p=__t.people.get(__t.me.id);let a=0;window.__walk=setInterval(()=>{a+=0.0085;p.x=Math.cos(a)*12;p.z=Math.sin(a)*12+4;p.ry=a+1.57},16)}""")
        err = []
        for _ in range(24):
            await A.wait_for_timeout(500)
            ta = await A.evaluate('()=>{const p=__t.people.get(__t.me.id);return [p.x,p.z]}')
            vb = await B.evaluate("()=>{const p=__t.people.get('aaaaaaaaaa');return p?[p.x,p.z]:null}")
            if vb:
                err.append(((ta[0]-vb[0])**2 + (ta[1]-vb[1])**2) ** .5)
        await A.evaluate('()=>clearInterval(window.__walk)')
        err.sort()
        print('A 위치 오차(B 화면, m): median', round(err[len(err)//2], 2), 'p90', round(err[int(len(err)*.9)], 2))
        print('A sent mv/s', round(await A.evaluate('()=>window.__tx') / 12, 1))
        await B.evaluate('()=>{window.__pt=0;window.__ptl=[]}')
        for i in range(8):
            await B.evaluate("()=>{__t.me.top=['#ff0000','#00ff00','#0000ff','#ffff00'][Math.floor(Math.random()*4)];wearUpdate()}")
            await B.wait_for_timeout(400)
        await B.wait_for_timeout(3000)
        n = await B.evaluate('()=>window.__pt')
        print('옷 8번 바꾼 뒤 presence 호출', n, '(4 이하여야 해)')
        await B.wait_for_timeout(32000)
        same = await A.evaluate("()=>__t.people.get('bbbbbbbbbb')?.look.top") == await B.evaluate('()=>__t.me.top')
        print('마지막 옷이 A에게 보임', same)
        await C.evaluate("()=>{document.getElementById('msg').value='다산동에서 안녕';document.getElementById('say').requestSubmit()}")
        await A.wait_for_timeout(1500)
        log = await A.evaluate("()=>[...document.querySelectorAll('#log p:not(.sys)')].map(p=>p.textContent)")
        heard = any('다산동에서 안녕' in t for t in log)
        print('다른 동네 채팅 도착', heard)
        print('errors', errs)
        await b.close()
        sys.exit(0 if (not errs and n <= 4 and same and heard) else 1)
asyncio.run(main())
