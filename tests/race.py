"""친구 달리기: B(참가한 친구)의 점프와 번개가 방장 화면에서도 인정되는지, 둘 다 끝까지 가는지.
사용: python race.py"""
import asyncio
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game

# 표시가 켜지면 누르는 자동 조작
PLAY = """()=>{window.n={hop:0,turbo:0};setInterval(()=>{const q=s=>document.querySelector(s),j=q('#jump53'),t=q('#turbo53');if(!__t.sport45.active())return;
 if(q('#beat45').classList.contains('ok45'))q('#go45').click();if(j.classList.contains('now53')&&!window.w){window.w=1;setTimeout(()=>window.w=0,700);n.hop++;j.click()}if(!t.disabled&&t.classList.contains('full53')){n.turbo++;t.click()}},25)}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 320, 'height': 560})
        await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
        errs = []
        A = await open_game(ctx, 'A', errs); B = await open_game(ctx, 'B', errs)
        await B.evaluate("""()=>{window.st=null;new BroadcastChannel('bc:calitown:plaza:v1').onmessage=e=>{const d=e.data;if(d.event==='sport45'&&d.payload.state){st=d.payload.state;const p=st.players[1];if(p){window.seen??={good:0,trip:0,turbo:0};for(const [k,v] of [['good',p.good53],['trip',p.trip53],['turbo',p.turbo]])if(v&&v!==window['_'+k]){window['_'+k]=v;seen[k]++}}}}}""")
        await A.wait_for_timeout(5000)
        until = lambda q, f, ms=30000: q.wait_for_function(f, timeout=ms, polling=200)
        click = lambda q, s: q.evaluate("s=>document.querySelector(s).click()", s)
        await click(A, '#athMenu45'); await click(A, '#race45'); await click(A, '#create45')
        await until(B, "()=>!document.querySelector('#athMenu45').disabled"); await B.wait_for_timeout(2600)
        await click(B, '#athMenu45'); await until(B, "()=>document.querySelector('#accept45')"); await click(B, '#accept45')
        await until(A, "()=>{const s=document.querySelector('#start45');return s&&!s.disabled}"); await click(A, '#start45')
        await until(B, '()=>__t.sport45.active()')
        for q in (A, B): await q.evaluate(PLAY)
        for q in (A, B): await until(q, "()=>document.querySelector('#results45,#again45')", 70000)
        print('B 누른 횟수', await B.evaluate('()=>n'), '방장이 인정한 결과', await B.evaluate('()=>seen'))
        for q in (A, B): print(await q.evaluate("()=>document.querySelector('dialog[open]').textContent"))
        print('errors', errs); await b.close()
asyncio.run(main())
