"""배구에서 참가한 기기(B)의 공이 얼마나 매끈한지. 신호를 30~150ms 불규칙하게 늦춰서 잰다.
사용: python volley.py [페이지]   밀림 = 자기 속도로 설명되지 않게 옮겨진 거리(신호에 끌려간 양). 한 번에 하나만 돌릴 것"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game
PAGE = sys.argv[1] if len(sys.argv) > 1 else 'test.html'
OUT = Path(__file__).parent / 'out'
src = (OUT / PAGE).read_text(encoding='utf-8')
mark = "visual.orb46.position.set(x,y,0);"
assert src.count(mark) == 1
mark2 = '  pose.set(q.id,o)\n }\n'
assert src.count(mark2) == 1
src = src.replace(mark2, "  pose.set(q.id,o);(window.log54??={});(log54[q.id]??=[]).push([performance.now(),o.x,stop?1:0,o.x-ox-(local?o.vel:vx)*dt])\n }\n")
(OUT / ('v-' + PAGE)).write_text(src.replace(mark, mark + "(window.log53??=[]).push([performance.now(),x,y,host()?b.vx:visual.flow53.vx,b.vy,b.serve===null?1:0,dt]);"), encoding='utf-8')
JIT = """window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()),16);/* 뒤에 깔린 화면도 똑같이 그리게 */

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
        async def click(q, s):
            await until(q, "()=>{const e=document.querySelector('%s');if(!e||e.disabled)return false;e.click();return true}" % s)
        await click(A, '#athMenu45'); await click(A, '#volley45'); await click(A, '#create45')
        await until(B, "()=>!document.querySelector('#athMenu45').disabled"); await B.wait_for_timeout(2600)
        await click(B, '#athMenu45'); await until(B, "()=>document.querySelector('#accept45')"); await click(B, '#accept45')
        await until(A, "()=>{const s=document.querySelector('#start45');return s&&!s.disabled}"); await click(A, '#start45')
        await until(B, '()=>__t.sport45.active()'); await B.wait_for_timeout(3500)
        for q, ME in ((A, 'aaaaaaaaaa'), (B, 'bbbbbbbbbb')): await q.evaluate("()=>{const ME='" + ME + "';log53.length=0;for(const k in log54)log54[k].length=0;let was='';setInterval(()=>{const c=log53[log53.length-1],me=(log54[ME]||[]).slice(-1)[0];if(!c||!me)return;const side=Math.sign(me[1]),dy=Math.max(0,c[2]-3),dt=(c[4]+Math.sqrt(c[4]*c[4]+40*dy))/20;let x=c[1]+c[3]*dt;if(Math.abs(x)>10.25)x=Math.sign(x)*(20.5-Math.abs(x));const goal=c[5]&&x*side>0?x+side*.4:side*5.5,d=goal-me[1],k=Math.abs(d)<.4?'':d>0?'KeyD':'KeyA';if(k!==was){if(was)dispatchEvent(new KeyboardEvent('keyup',{code:was}));if(k)dispatchEvent(new KeyboardEvent('keydown',{code:k}));was=k}},50)}")
        await B.wait_for_timeout(25000); print('랠리', await B.evaluate("()=>document.querySelector('#tip45').textContent"))
        STAT = """r=>{const s=r.map(Math.abs).sort((x,y)=>x-y),at=k=>Math.round(1000*(s[Math.floor(s.length*k)]||0))/10;return {장면:s.length,'초당 밀림cm':Math.round(100*s.reduce((x,y)=>x+y,0)/SEC),p95cm:at(.95),p99cm:at(.99),'15cm 넘게':s.filter(x=>x>.15).length}}"""
        for n, q in (('방장 A', A), ('참가 B', B)):
            out = await q.evaluate("""()=>{const f=(STAT),r=[];let sec=0;
              for(let i=1;i<log53.length;i++){const a=log53[i-1],c=log53[i],t=c[6];if(!a[5]||!c[5])continue;sec+=t;r.push(Math.min(Math.abs(c[1]-a[1]-a[3]*t),Math.abs(c[1]-a[1]-c[3]*t)))}
              const o={공:f(r,sec)};for(const id in log54){const L=log54[id];o[id===ME53?'내 캐릭터':'상대']=f(L.filter((v,i)=>i&&!v[2]&&!L[i-1][2]&&Math.abs(v[1])>1.2&&Math.abs(v[1])<9.5).map(v=>v[3]),sec)}return o}""".replace('STAT', STAT.replace('r=>', '(r,SEC)=>')).replace('ME53', "'aaaaaaaaaa'" if n[-1] == 'A' else "'bbbbbbbbbb'"))
            for k, v in out.items(): print(PAGE, n, k, v)
        print('errors', errs); await b.close()
asyncio.run(main())
