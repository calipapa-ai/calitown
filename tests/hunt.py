"""보물찾기 대결: 혼자 연습(연습 친구 둘), 둘이 대결(같은 상자, 먼저 연 사람, 결과, 코인), 신호 수, 나가기.
사용: python hunt.py [solo|duo|leave]   한 판은 시험용으로 줄인다."""
import asyncio, sys, re
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
OUT = Path(__file__).parent / 'out'; src = (OUT / 'test.html').read_text(encoding='utf-8'); assert src.count("area:'plaza',duration:120") == 1
for k, sec in (('solo', 45), ('duo', 32)): (OUT / f'hunt-{k}.html').write_text(src.replace("area:'plaza',duration:120", f"area:'plaza',duration:{sec}"), encoding='utf-8')
COUNT = "{const O=BroadcastChannel,n=window.sent54={};window.BroadcastChannel=class extends O{postMessage(d){if(d?.event){const k=d.event+(d.payload?.type?':'+d.payload.type:'');n[k]=(n[k]||0)+1}return super.postMessage(d)}}};"
PICK = "t=>{const b=[...document.querySelectorAll('#room38 button')].find(b=>b.textContent===t&&!b.disabled);if(!b)return false;b.click();return true}"
# 가장 가까운(또는 정해 준) 상자 옆으로 옮겨 간다.
GO = "(i)=>{const r=__t.play38.room54,p=__t.people.get(__t.me.id),b=i==null?r.box.find(b=>!b.by):r.box[i];if(!b)return null;p.x=b.x+.8;p.z=b.z;return r.box.indexOf(b)}"
BOX = "()=>__t.play38.room54?.box.map(b=>b.x+','+b.z+','+b.g+','+b.by)"
RES = "()=>({title:document.querySelector('#room38 h2')?.textContent,rows:[...document.querySelectorAll('.rank54')].map(e=>e.innerText.replace(/\\s+/g,' ')),coin:[...document.querySelectorAll('#room38 small')].at(-1)?.textContent})"
async def pick(q, t, ms=20000): await q.wait_for_function(PICK, arg=t, timeout=ms, polling=150)
async def started(q): await q.wait_for_function("()=>document.body.classList.contains('chase38')&&document.querySelector('#count38').hidden", timeout=20000, polling=100)
async def done(q): await q.wait_for_function("()=>document.querySelector('#room38').open&&/놀이 끝/.test(document.querySelector('#room38').innerText)", timeout=70000, polling=200)
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        async def solo():
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + COUNT + init_script({'A': player('aaaaaaaaaa', '테스트')}))
            A = await open_game(ctx, 'A', errs, 'hunt-solo.html'); await A.wait_for_timeout(2500)
            await A.click('#bMenu'); await A.click('#fold53play'); await A.wait_for_timeout(250); await A.screenshot(path='tests/out/hunt-menu.png'); await A.click('#huntMenu54'); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/hunt-setup.png')
            await pick(A, '혼자 연습하기'); await started(A); base = await A.evaluate('()=>({...sent54})')
            box = await A.evaluate(BOX); assert len(box) == 10 and sum(x.split(',')[2] == '1' for x in box) == 2, box
            await A.wait_for_timeout(11000); print('도움 화살표', await A.evaluate("()=>!document.querySelector('#arrow54').hidden")); await A.screenshot(path='tests/out/hunt-1.png')
            gold = [i for i, x in enumerate(box) if x.split(',')[2] == '1'][0]
            await A.evaluate("i=>{const b=__t.play38.room54.box[i],p=__t.people.get(__t.me.id);p.x=b.x+1;p.z=b.z+6;__t.setCam(0,11)}", gold); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/hunt-2.png')
            await A.evaluate(GO, gold); await A.wait_for_timeout(900); await A.screenshot(path='tests/out/hunt-3.png')
            print('황금 상자 뒤', await A.evaluate("()=>document.querySelector('#score38').innerText"))
            await done(A); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/hunt-4.png'); r = await A.evaluate(RES); print('혼자 결과', r, errs)
            sent = await A.evaluate('()=>sent54'); print('혼자 할 때 놀이 신호', sent.get('tag38:state', 0)); assert not any(k.startswith('tag38') for k in sent)
            assert len(r['rows']) == 3 and '코인이 없어' in r['coin'] and not errs
            await pick(A, '마을로 돌아가기'); assert await A.evaluate("()=>!document.body.classList.contains('chase38')&&!__t.play38.room54")
        async def two():
            ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
            await ctx.add_init_script(NODRAW + COUNT + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
            A, B = [await open_game(ctx, k, errs, 'hunt-duo.html') for k in 'AB']; await A.wait_for_function('()=>__t.people.size===2', timeout=20000)
            await A.evaluate("()=>document.querySelector('#huntMenu54').click()"); await pick(A, '친구랑 대결 열기')
            await B.wait_for_function("()=>{const e=document.querySelector('#invite38');if(e.hidden||!/보물찾기 대결 참가/.test(e.textContent))return false;e.click();return true}", timeout=20000, polling=100)
            await pick(B, '참가하기'); await pick(A, '시작하기'); await asyncio.gather(started(A), started(B)); return A, B, errs
        async def duo():
            A, B, errs = await two(); money = await B.evaluate("()=>document.querySelector('#coins')?.textContent||''")
            x, y = await A.evaluate(BOX), await B.evaluate(BOX); assert x == y, (x, y); print('같은 상자', len(x))
            for q in (A, B): await q.evaluate('()=>{for(const k in sent54)delete sent54[k]}')
            # 둘이 동시에 같은 상자로: 한 사람만 가져가야 한다.
            await asyncio.gather(A.evaluate(GO, 0), B.evaluate(GO, 0)); await A.wait_for_timeout(1500)
            x, y = await A.evaluate(BOX), await B.evaluate(BOX); print('같이 간 상자', x[0], '|', y[0]); assert x == y and x[0].split(',')[3]
            for i in (1, 2, 3):
                t = await B.evaluate("i=>new Promise(ok=>{const r=__t.play38.room54,b=r.box[i],p=__t.people.get(__t.me.id),a=performance.now();p.x=b.x+.8;p.z=b.z;const h=setInterval(()=>{if(__t.play38.room54.box[i].by){clearInterval(h);ok(Math.round(performance.now()-a))}},5)})", i)
                print('참가한 친구가 여는 데', t, 'ms'); await B.wait_for_timeout(700)
            s = [await q.evaluate('()=>({...sent54})') for q in (A, B)]; print('보낸 신호', s)
            await asyncio.gather(done(A), done(B)); await A.wait_for_timeout(700); x, y = await A.evaluate(RES), await B.evaluate(RES); print('A', x); print('B', y, errs)
            n = lambda r: sorted(re.search(r'(\d+)점', t).group(1) for t in r['rows']); assert n(x) == n(y) and not errs and '코인 받았어' in x['coin'] and '코인 받았어' in y['coin']
        async def leave():
            A, B, errs = await two(); await A.evaluate("()=>document.querySelector('#score38 button').click()")
            await B.wait_for_function("()=>!document.body.classList.contains('chase38')", timeout=12000); print('방장이 나가면 친구도 끝', errs)
            await A.wait_for_timeout(500); assert not await B.evaluate("()=>!!__t.play38.room54"); assert not errs
        which = {'solo': [solo], 'duo': [duo], 'leave': [leave]}.get(sys.argv[1] if len(sys.argv) > 1 else '', [solo, duo, leave])
        for f in which: await f()
        await b.close(); print('errors []')
asyncio.run(main())
