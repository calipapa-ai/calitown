"""배구에서 참가한 기기(B)의 공이 얼마나 매끈한지. 신호를 30~150ms 불규칙하게 늦춰서 잰다.
사용: python volley.py [페이지]   튐 = 한 프레임 사이에 공이 속도로 설명되지 않게 움직인 거리(m)"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'test.html'
OUT = Path(__file__).parent / 'out'
src = (OUT / PAGE).read_text(encoding='utf-8')
mark = "visual.orb46.position.set(x,y,0);"
assert src.count(mark) == 1
(OUT / ('v-' + PAGE)).write_text(src.replace(mark, mark + "(window.log53??=[]).push([performance.now(),x,y,b.vx,b.vy,b.serve===null?1:0]);"), encoding='utf-8')
JIT = """
{const O=BroadcastChannel;let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
window.BroadcastChannel=class extends O{set onmessage(f){let last=0;super.onmessage=e=>{const d=e.data;if(d?.event!=='sport45')return f(e);const at=Math.max(last+1,performance.now()+30+120*rnd()**2);last=at;setTimeout(()=>f(e),at-performance.now())}}get onmessage(){return super.onmessage}}}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 320, 'height': 480})
        await ctx.add_init_script(JIT); await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
        errs = []; A = await open_game(ctx, 'A', errs, 'v-' + PAGE); B = await open_game(ctx, 'B', errs, 'v-' + PAGE)
        await A.wait_for_timeout(5000)
        until = lambda q, f, ms=20000: q.wait_for_function(f, timeout=ms, polling=200)
        click = lambda q, s: q.evaluate("s=>document.querySelector(s).click()", s)
        await click(A, '#athMenu45'); await click(A, '#volley45'); await click(A, '#create45')
        await until(B, "()=>!document.querySelector('#athMenu45').disabled"); await B.wait_for_timeout(2600)
        await click(B, '#athMenu45'); await until(B, "()=>document.querySelector('#accept45')"); await click(B, '#accept45')
        await until(A, "()=>{const s=document.querySelector('#start45');return s&&!s.disabled}"); await click(A, '#start45')
        await until(B, '()=>__t.sport45.active()'); await B.wait_for_timeout(3500)
        for q in (A, B): await q.evaluate("()=>{log53.length=0}")
        await B.wait_for_timeout(22000)
        for n, q in (('방장 A', A), ('참가 B', B)):
            print(PAGE, n, await q.evaluate("""()=>{const r=[],d=[];for(let i=1;i<log53.length;i++){const a=log53[i-1],c=log53[i],t=(c[0]-a[0])/1000;if(!a[5]||!c[5]||t>.2)continue;d.push(t*1000);
              const e=Math.min(Math.abs(c[1]-a[1]-a[3]*t),Math.abs(c[1]-a[1]-c[3]*t));r.push(e)}r.sort((x,y)=>x-y);d.sort((x,y)=>x-y);const at=(v,k)=>+(v[Math.floor(v.length*k)]||0).toFixed(3);
              return {장면:r.length,'프레임ms':at(d,.5),'튐 평균':+(r.reduce((x,y)=>x+y,0)/r.length).toFixed(3),p90:at(r,.9),p99:at(r,.99),'0.3m 넘게 튐':r.filter(x=>x>.3).length}}"""))
        print('errors', errs); await b.close()
asyncio.run(main())
