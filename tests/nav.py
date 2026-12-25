"""길 찾기: 말 알아듣기(words), 길이 벽과 강을 안 지나는지(paths), 화면과 도착(walk), 터널로 다른 동네 가기(tunnel)를 확인한다."""
import asyncio, sys
from playwright.async_api import async_playwright
from common import *
OWN = "localStorage.setItem('ride54.aaaaaaaaaa',JSON.stringify({own:[{k:'car',c:'#e8475f',p:'12캘3456'}],last:'car'}));"
PLACES = "window.__places54=[{id:'zz',name:'유리',house:{lot:'0-2:h3',style:'tri'},shop:{lot:'0-2:s2',name:'유리 옷가게'}},{id:'yy',name:'보리',house:{lot:'h5'},shop:null}];"
async def words(A):
    ask = lambda t: A.evaluate("async t=>{const g=__t.nav54.guess(t),m=g.r.rest?await __t.nav54.names(g.r):[];return [[...g.out,...m].map(v=>v.zone+'/'+(v.lot||v.place)),g.say]}", t)
    for t, want in [('광장', ['0-1/plaza']), ('3호', ['0-1/h3']), ('명지2동 3호', ['0-2/h3']), ('부산 해운대동 가게 2호', ['0-6/s2']), ('해운대 2호 가게', ['0-6/s2']), ('명지2동', ['0-2/plaza']), ('교동 1번', ['1-3/h1', '8-4/h1']),
                    ('서울 명동 학교', ['2-1/school']), ('광명동', ['11-4/plaza']), ('우리 집', []), ('유리 옷가게', ['0-2/s2']), ('유리네 집', ['0-2/h3']), ('유리', ['0-2/s2', '0-2/h3']), ('보리', ['0-1/h5']), ('명지1동 유리', []), ('2동 7호', ['0-2/h7']), ('명지', ['0-1/plaza', '0-2/plaza']), ('ㅋㅋㅋ', []), ('<b>', [])]:
        got = (await ask(t))[0]; print('맞음' if got == want else '틀림', t, got); assert got == want, want
    got = await ask('해운대동 30호'); print(got); assert not got[0] and '12호까지' in got[1][0]
    assert not (await ask('명지1동 40호'))[1] and (await ask('명지1동 41호'))[1]
async def paths(A):
    # 여러 곳에서 모든 땅까지. 자동차 크기로 밀려나는 점이 있으면 막힌 길이다.
    r = await A.evaluate("""async()=>{const T=__t,out={},from=[[0,12],[37,15],[-60,80],[105,22.5],[-105,22.5],[-34,24]],goals=[];for(const k in T.LOTS){const l=T.LOTS[k],d=l.kind==='shop'?5.6:5;goals.push([k,l.x+Math.sin(l.ry)*d,l.z+Math.cos(l.ry)*d])}goals.push(['터널',113.7,22.5],['터널왼쪽',-113.7,22.5],['강건너',150,0]);
      const bad=[],ms=[];let n=0;for(const [i,f] of from.entries())for(const [j,g] of goals.entries()){if((i+j)%3)continue;const t0=performance.now(),p=T.nav54.find({x:f[0],z:f[1]},{x:g[1],z:g[2]},1.15);ms.push(performance.now()-t0);n++;if(!p){bad.push([f,g[0],'길 없음']);continue}
       let hit=0,gap=0;for(let q=3;q<p.length-3;q++){const c={id:'q',x:p[q].x,z:p[q].z,ride54:{k:'car'}};T.land(c,p[q-1].x,p[q-1].z);if(Math.abs(Math.abs(c.z-22.5)-1.75)>.01)hit=Math.max(hit,Math.hypot(c.x-p[q].x,c.z-p[q].z));gap=Math.max(gap,Math.hypot(p[q].x-p[q-1].x,p[q].z-p[q-1].z))}if(hit>.8||gap>1.6)bad.push([f,g[0],+hit.toFixed(2),+gap.toFixed(2)])}
      return{n,bad,평균:Math.round(ms.reduce((a,b)=>a+b)/n),최대:Math.round(Math.max(...ms)),땅:goals.length}}""")
    print(r); assert not r['bad']
async def walk(A):
    await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=1;p.z=18;__t.setCam(0,16)}"); await A.evaluate("()=>document.querySelector('#navMenu54').click()"); await A.wait_for_timeout(500); await A.screenshot(path='tests/out/nav0.png')
    await A.locator('#nav54d input').fill('유리'); await A.wait_for_timeout(1200); await A.screenshot(path='tests/out/nav1.png'); assert await A.locator('#nav54d .rows54 button').count() == 2
    await A.locator('#nav54d input').fill('탈것'); await A.wait_for_timeout(900); await A.locator('#nav54d .rows54 button').first.click(); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/nav2.png')
    print(await A.inner_text('#nav54')); assert 'm 남았어' in await A.inner_text('#nav54')
    await A.evaluate("()=>{const n=__t.nav54,p=__t.people.get(__t.me.id),q=n.path[20];p.x=q.x;p.z=q.z}"); await A.wait_for_timeout(700); print(at := await A.evaluate("()=>__t.nav54.at")); assert 15 < at < 25
    await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=-20;p.z=40}"); await A.wait_for_timeout(2500); far = await A.evaluate("()=>{const n=__t.nav54,p=__t.people.get(__t.me.id);return Math.hypot(n.path[n.at].x-p.x,n.path[n.at].z-p.z)}"); print('벗어나면 다시 찾기', round(far, 1)); assert far < 4; await A.screenshot(path='tests/out/nav3.png')
    await A.evaluate("()=>{const n=__t.nav54,p=__t.people.get(__t.me.id),q=n.path[n.path.length-1];p.x=q.x;p.z=q.z}"); await A.wait_for_timeout(700); assert await A.evaluate("()=>!__t.nav54.target") and '도착' in await A.inner_text('#toast') and not await A.locator('#nav54').is_visible()
    await A.evaluate("()=>__t.nav54.start({zone:'0-2',lot:'h3',name:'x'})"); await A.wait_for_timeout(800); print(await A.inner_text('#nav54')); assert '정류장' in await A.inner_text('#nav54')
async def tunnel(A, ctx, errs):
    B = await open_game(ctx, 'B', errs); await A.bring_to_front()
    await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=100;p.z=22.5;p.ry=1.57;__t.setCam(-1.3,14);__t.ride54.on({k:'car',c:'#e8475f',p:'12캘3456'});__t.nav54.start({zone:'0-2',lot:'h3',name:'유리네 집'})}"); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/nav4.png'); print(await A.inner_text('#nav54')); assert '터널' in await A.inner_text('#nav54')
    await A.evaluate("()=>__t.setCam(0,14)"); await A.keyboard.down('ArrowRight'); await A.wait_for_function("()=>document.querySelector('#veil54').classList.contains('on')", timeout=15000); await A.keyboard.up('ArrowRight'); await A.wait_for_timeout(900); await A.screenshot(path='tests/out/nav5.png')
    await A.wait_for_function("()=>!__t.nav54.crossing", timeout=20000); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/nav6.png')
    r = await A.evaluate("()=>{const p=__t.people.get(__t.me.id);return [__t.zone,Math.round(p.x),p.ride54?.k,__t.nav54.target?.lot,__t.nav54.path.length]}"); print('건너간 뒤', r); assert r[0] == '0-2' and r[1] < -95 and r[2:4] == ['car', 'h3'] and r[4] > 60; print(await A.inner_text('#nav54'))
    await B.bring_to_front(); await B.wait_for_timeout(3500); print('presence', await A.evaluate('()=>window.__ptl')); seen = await B.evaluate("()=>__t.people.get('aaaaaaaaaa')?.ride54"); print('그 동네 친구가 본 것', seen); assert seen and seen['k'] == 'car'
    await A.bring_to_front(); await A.evaluate("()=>{__t.nav54.stop();const p=__t.people.get(__t.me.id);p.x=-100}"); await A.wait_for_timeout(500); await A.evaluate("()=>{const p=__t.people.get(__t.me.id);p.x=-113.5;p.z=22.5}"); await A.wait_for_timeout(1200); await A.screenshot(path='tests/out/nav7.png'); assert await A.locator('#nav54d').is_visible()
    await A.locator('#nav54d .chips54 button', has_text='해운대동').click(); await A.wait_for_timeout(500); await A.wait_for_function("()=>!__t.nav54.crossing", timeout=20000); r = await A.evaluate("()=>[__t.zone,Math.round(__t.people.get(__t.me.id).x)]"); print(r); assert r[0] == '0-6' and r[1] > 95
async def main(part):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');" + PLACES + (OWN if part == 'tunnel' else '') + init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '친구', zone='0-2')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(2000)
        await (tunnel(A, ctx, errs) if part == 'tunnel' else globals()[part](A)); print('errors', errs); assert not errs; await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'words'))
