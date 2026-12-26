"""폰 알림: 들어올 때 서버를 한 번만 부르는지, 창을 오가도 10분 안에는 다시 안 부르는지, 파일에 열쇠가 없는지 확인한다."""
import asyncio, re
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
ROOT = Path(__file__).resolve().parent.parent
async def main():
    for f in ('calitown-bell54.sql', 'index.html'): assert not re.search(r'\d{8,}:[\w-]{30,}', (ROOT / f).read_text(encoding='utf-8')), f
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script(NODRAW + init_script({'A': player('aaaaaaaaaa', '테스트')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(2500); n = await A.evaluate('()=>window.__bell'); print('부른 수', n); assert n == 1
        await A.evaluate("()=>document.dispatchEvent(new Event('visibilitychange'))"); await A.wait_for_timeout(2500); assert await A.evaluate('()=>window.__bell') == 1
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main())
