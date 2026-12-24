"""땅 색칠하기: 혼자 연습 한 판, 친구 둘이 한 판을 끝까지 하고 두 화면의 땅 수와 등수가 같은지 본다.
운동 게임 신호는 30~150ms 불규칙하게 늦춘다. 화면 사진은 out/paint-*.png"""
import asyncio, re, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
JIT = """window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()),16);
{const O=BroadcastChannel;let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
window.BroadcastChannel=class extends O{set onmessage(f){let last=0;super.onmessage=e=>{const d=e.data;if(d?.event!=='sport45')return f(e);if(d.payload.state)window.st54=d.payload.state;const at=Math.max(last+1,performance.now()+30+120*rnd()**2);last=at;setTimeout(()=>f(e),at-performance.now())}}get onmessage(){return super.onmessage}}}"""
WALK = "()=>{let i=0;const K=['KeyD','KeyS','KeyA','KeyS','KeyD','KeyW','KeyA','KeyW'];window.walk54=setInterval(()=>{K.forEach(c=>dispatchEvent(new KeyboardEvent('keyup',{code:c})));dispatchEvent(new KeyboardEvent('keydown',{code:K[i++%8]}))},900)}"
HUD = "()=>document.querySelector('#head45 b').textContent+' / '+document.querySelector('#head45 strong').textContent"
RESULT = "()=>({title:document.querySelector('#ath45 h2').textContent,rows:[...document.querySelectorAll('#rank45 div')].map(d=>d.textContent),coin:document.querySelector('#results45').textContent})"
async def click(q, s, ms=20000):
    await q.wait_for_function("s=>{const e=document.querySelector(s);if(!e||e.disabled)return false;e.click();return true}", arg=s, timeout=ms, polling=200)
# 시험이 빨리 끝나게 한 판을 25초로 줄인 페이지를 만들어 쓴다.
OUT = Path(__file__).parent / 'out'; src = (OUT / 'test.html').read_text(encoding='utf-8'); assert src.count('TIME54=60000') == 1
(OUT / 'paint-test.html').write_text(src.replace('TIME54=60000', 'TIME54=25000'), encoding='utf-8')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        async def solo():
            ctx = await b.new_context(viewport={'width': 844, 'height': 390}); errs = []
            await ctx.add_init_script(JIT + init_script({'A': player('aaaaaaaaaa', '테스트')}))
            A = await open_game(ctx, 'A', errs, 'paint-test.html'); await A.wait_for_timeout(2500)
            await click(A, '#athMenu45'); await click(A, '#paint45'); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/paint-menu.png'); await click(A, '#solo45')
            await A.wait_for_timeout(3500); await A.evaluate(WALK); await A.wait_for_timeout(12000); await A.screenshot(path='tests/out/paint-solo.png'); print('혼자 중간', await A.evaluate(HUD))
            await A.wait_for_selector('#results45', timeout=70000); r = await A.evaluate(RESULT); print('혼자 결과', r, errs)
            assert len(r['rows']) == 3 and '코인이 없어' in r['coin'] and not errs
            assert await A.evaluate("()=>!document.body.classList.contains('field45')")
        async def duo():
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script(JIT + NODRAW + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
            A = await open_game(ctx, 'A', errs, 'paint-test.html'); B = await open_game(ctx, 'B', errs, 'paint-test.html'); await A.wait_for_timeout(4000)
            await click(A, '#athMenu45'); await click(A, '#paint45'); await A.wait_for_timeout(200); await A.screenshot(path='tests/out/paint-menu2.png'); await click(A, '#create45')
            await B.wait_for_timeout(2600); await click(B, '#athMenu45'); await click(B, '#accept45'); await A.wait_for_timeout(1500); await click(A, '#start45')
            await B.wait_for_function('()=>__t.sport45.active()', timeout=9000, polling=100); await B.wait_for_timeout(3600)
            for q in (A, B): await q.evaluate(WALK)
            await B.wait_for_timeout(10000); await B.screenshot(path='tests/out/paint-B.png')
            a, c = await asyncio.gather(A.evaluate(HUD), B.evaluate(HUD)); print('둘이 중간', a, '|', c, '| 신호 간격', await B.evaluate('()=>window.st54?.q53'))
            await asyncio.gather(*[q.wait_for_selector('#results45', timeout=70000) for q in (A, B)]); await A.wait_for_timeout(600)
            x, y = await A.evaluate(RESULT), await B.evaluate(RESULT); print('A', x); print('B', y, errs)
            n = lambda r: [re.search(r'(\d+)칸', t).group(1) for t in r['rows']]
            assert n(x) == n(y) and min(map(int, n(x))) > 5 and '코인 받았어' in x['coin'] + y['coin'] and not errs
            await B.screenshot(path='tests/out/paint-end.png')
        which = {'solo': [solo], 'duo': [duo]}.get(sys.argv[1] if len(sys.argv) > 1 else '', [solo, duo])
        await asyncio.gather(*[f() for f in which]); await b.close(); print('errors []')
asyncio.run(main())
