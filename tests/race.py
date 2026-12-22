"""친구 달리기: B(참가한 친구)의 점프와 번개가 방장 화면에서도 인정되는지, 둘 다 끝까지 가는지.
신호를 30~150ms 불규칙하게 늦추고, 달리는 자리가 속도로 설명되지 않게 옮겨진 거리도 잰다.
사용: python race.py [페이지]"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game

PAGE = sys.argv[1] if len(sys.argv) > 1 else 'test.html'
OUT = Path(__file__).parent / 'out'
src = (OUT / PAGE).read_text(encoding='utf-8')
mark = "o.angle=race()?target.angle:-sign(q)*Math.PI/2;pose.set(q.id,o)"
assert src.count(mark) == 1
(OUT / ('r-' + PAGE)).write_text(src.replace(mark, mark + ";if(race()&&localTime>300&&!q.done){const a=target.angle,f=(o.x-ox)*Math.sin(a)+(o.z-oz)*Math.cos(a);((window.logR??={})[q.id]??=[]).push([f,performance.now()/1000])}"), encoding='utf-8')
JIT = """window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()),16);/* 뒤에 깔린 화면도 똑같이 그리게 */

{const O=BroadcastChannel;let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
window.BroadcastChannel=class extends O{set onmessage(f){let last=0;super.onmessage=e=>{const d=e.data;if(d?.event!=='sport45')return f(e);const at=Math.max(last+1,performance.now()+30+120*rnd()**2);last=at;setTimeout(()=>f(e),at-performance.now())}}get onmessage(){return super.onmessage}}}"""
# 앞으로 간 거리가 직전 속도와 얼마나 다른지. 뒤로 = 뒤로 밀린 장면 수, 튐 = 한 장면에 25cm 넘게 어긋난 수
STAT = """()=>{const o={};for(const id in logR){const r=logR[id];let back=0,jump=0,sum=0,sec=0;for(let i=1;i<r.length;i++){if(i<2)continue;const f=r[i][0],d=r[i][1]-r[i-1][1],p=r[i-1][1]-r[i-2][1];if(d>.1||p>.1||p<.004)continue;const v=r[i-1][0]/p;sec+=d;const e=Math.abs(f-v*d);sum+=e;if(f<-.01)back++;if(e>.25)jump++}o[id[0]]={장면:r.length,뒤로:back,튐:jump,'초당 어긋남cm':Math.round(100*sum/sec)}}return o}"""

# 표시가 켜지면 누르는 자동 조작
PLAY = """()=>{window.n={hop:0,turbo:0};setInterval(()=>{const q=s=>document.querySelector(s),j=q('#jump53'),t=q('#turbo53');if(!__t.sport45.active())return;
 if(q('#beat45').classList.contains('ok45'))q('#go45').click();if(j.classList.contains('now53')&&!window.w){window.w=1;setTimeout(()=>window.w=0,700);n.hop++;j.click()}if(!t.disabled&&t.classList.contains('full53')){n.turbo++;t.click()}},25)}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 320, 'height': 560})
        await ctx.add_init_script(JIT + "localStorage.setItem('ct.quality38','eco');"); await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
        errs = []
        A = await open_game(ctx, 'A', errs, 'r-' + PAGE); B = await open_game(ctx, 'B', errs, 'r-' + PAGE)
        await B.evaluate("""()=>{window.st=null;new BroadcastChannel('bc:calitown:plaza:v1').onmessage=e=>{const d=e.data;if(d.event==='sport45'&&d.payload.state){st=d.payload.state;const p=st.players[1];if(p){window.seen??={good:0,trip:0,turbo:0};for(const [k,v] of [['good',p.good53],['trip',p.trip53],['turbo',p.turbo]])if(v&&v!==window['_'+k]){window['_'+k]=v;seen[k]++}}}}}""")
        await A.wait_for_timeout(5000)
        until = lambda q, f, ms=30000: q.wait_for_function(f, timeout=ms, polling=200)
        click = lambda q, s: q.evaluate("s=>document.querySelector(s).click()", s)
        await click(A, '#athMenu45'); await click(A, '#race45'); await click(A, '#create45')
        await until(B, "()=>!document.querySelector('#athMenu45').disabled"); await B.wait_for_timeout(2600)
        await click(B, '#athMenu45'); await until(B, "()=>document.querySelector('#accept45')"); await click(B, '#accept45')
        await until(A, "()=>{const s=document.querySelector('#start45');return s&&!s.disabled}"); await click(A, '#start45')
        await until(B, '()=>__t.sport45.active()')
        # 움직임 계산만 재려고 그리기는 뺀다 (그래픽 카드가 없는 시험용 컴퓨터는 두 화면을 못 따라간다)
        for q in (A, B): await q.evaluate('()=>{__t.R.render=()=>{}}'); await q.evaluate(PLAY)
        for q in (A, B): await until(q, "()=>document.querySelector('#results45,#again45')", 70000)
        print('B 누른 횟수', await B.evaluate('()=>n'), '방장이 인정한 결과', await B.evaluate('()=>seen'))
        for q in (A, B): print(await q.evaluate("()=>document.querySelector('dialog[open]').textContent"))
        print(PAGE, '방장 화면', await A.evaluate(STAT)); print(PAGE, '참가 화면', await B.evaluate(STAT))
        print('errors', errs); await b.close()
asyncio.run(main())
