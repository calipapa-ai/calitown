"""얼음판 깨기: 혼자 연습 한 판, 친구 둘이 한 판을 끝까지 하고 등수가 두 화면에서 같은지 본다.
운동 게임 신호를 30~150ms 불규칙하게 늦추고, 참가한 화면에서 빨간 얼음이 보인 뒤 깨질 때까지 피할 시간이 얼마나 되는지 잰다."""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
JIT = """window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()),16);
{const O=BroadcastChannel;let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
window.BroadcastChannel=class extends O{set onmessage(f){let last=0;super.onmessage=e=>{const d=e.data;if(d?.event!=='sport45')return f(e);if(d.payload.state)window.st54=d.payload.state;const at=Math.max(last+1,performance.now()+30+120*rnd()**2);last=at;setTimeout(()=>{f(e)},at-performance.now())}}get onmessage(){return super.onmessage}}}"""
# 지그재그로 걸어서 밟은 얼음을 되도록 다시 밟지 않는다.
WALK = "()=>{let i=0;const tall=innerHeight>innerWidth,K=tall?[['KeyW',2300],['KeyD',250],['KeyS',2300],['KeyD',250]]:[['KeyD',2300],['KeyS',250],['KeyA',2300],['KeyS',250]],up=0;const f=()=>{['KeyD','KeyA','KeyS','KeyW'].forEach(c=>dispatchEvent(new KeyboardEvent('keyup',{code:c})));const [c,ms]=K[(i+++up)%4];dispatchEvent(new KeyboardEvent('keydown',{code:c}));setTimeout(f,ms)};f()}"
HUD = "()=>document.querySelector('#head45 b').textContent+' / '+document.querySelector('#head45 strong').textContent"
RESULT = "()=>({title:document.querySelector('#ath45 h2').textContent,rows:[...document.querySelectorAll('#rank45 div')].map(d=>d.textContent),coin:document.querySelector('#results45').textContent})"
async def click(q, s, ms=20000):
    await q.wait_for_function("s=>{const e=document.querySelector(s);if(!e||e.disabled)return false;e.click();return true}", arg=s, timeout=ms, polling=200)
# 화면에 실제로 보인 얼음판(view54)으로 시간을 재려고 한 줄을 넣은 페이지를 만들어 쓴다.
OUT = Path(__file__).parent / 'out'; src = (OUT / 'test.html').read_text(encoding='utf-8'); assert src.count('return visual.view54=g\n') == 1
(OUT / 'ice-test.html').write_text(src.replace('return visual.view54=g\n', "{const w=window.warn54??={},o=window.gap54??=[];for(let k=0;k<180;k++){if(g[k]==='2')w[k]??=now;else if(g[k]==='3'&&w[k]){o.push(now-w[k]);delete w[k]}}}return visual.view54=g\n"), encoding='utf-8')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        async def solo():
            ctx = await b.new_context(viewport={'width': 844, 'height': 390}); errs = []
            await ctx.add_init_script(JIT + init_script({'A': player('aaaaaaaaaa', '테스트')}))
            A = await open_game(ctx, 'A', errs, 'ice-test.html'); await A.wait_for_timeout(2500)
            await click(A, '#athMenu45'); await click(A, '#ice45'); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/ice-menu.png'); await click(A, '#solo45')
            await A.wait_for_timeout(3300); await A.evaluate(WALK); await A.wait_for_timeout(4500); await A.screenshot(path='tests/out/ice-solo.png'); print('혼자 중간', await A.evaluate(HUD))
            await A.wait_for_selector('#results45', timeout=70000); r = await A.evaluate(RESULT); print('혼자 결과', r, errs)
            assert len(r['rows']) == 3 and '코인이 없어' in r['coin'] and not errs and await A.evaluate("()=>!document.body.classList.contains('field45')")
        async def duo():
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script(JIT + NODRAW + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
            A, B = [await open_game(ctx, k, errs, 'ice-test.html') for k in 'AB']; await A.wait_for_timeout(4000)
            await click(A, '#athMenu45'); await click(A, '#ice45'); await A.wait_for_timeout(200); await A.screenshot(path='tests/out/ice-menu2.png'); await click(A, '#create45'); await B.wait_for_timeout(2600)
            await click(B, '#athMenu45'); await click(B, '#accept45')
            await A.wait_for_function("()=>document.querySelectorAll('#rank45 div').length===2", timeout=9000, polling=100); await click(A, '#start45')
            await B.wait_for_function('()=>__t.sport45.active()', timeout=9000, polling=100); await B.wait_for_timeout(3300)
            for q in (A, B): await q.evaluate(WALK)
            await B.wait_for_timeout(3500); await B.screenshot(path='tests/out/ice-B.png');
            print('둘이 중간', *[await q.evaluate(HUD) for q in (A, B)], sep=' | ')
            await asyncio.gather(*[q.wait_for_selector('#results45', timeout=80000) for q in (A, B)]); await A.wait_for_timeout(600)
            R = [await q.evaluate(RESULT) for q in (A, B)]; print(*R, errs, sep='\n')
            gap = await B.evaluate("()=>{const s=gap54.sort((a,b)=>a-b);return{칸:s.length,제일짧음:Math.round(s[0]),보통:Math.round(s[s.length>>1])}}"); print('참가 화면에서 피할 시간(ms)', gap)
            n = lambda r: [t.replace(' (나)', '') for t in r['rows']]
            assert n(R[0]) == n(R[1]) and gap['제일짧음'] > 650 and not errs
            await B.screenshot(path='tests/out/ice-end.png')
        which = {'solo': [solo], 'duo': [duo]}.get(sys.argv[1] if len(sys.argv) > 1 else '', [solo, duo])
        await asyncio.gather(*[f() for f in which]); await b.close(); print('errors []')
asyncio.run(main())
