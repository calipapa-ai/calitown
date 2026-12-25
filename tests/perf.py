"""꽉 찬 동네(마을 공사 12개, 주차한 차 6대)와 빈 동네의 무게를 잰다(full). 느린 기계라 시간은 서로 비교만 한다."""
import asyncio, json, sys
from playwright.async_api import async_playwright
from common import *
PROBE = """async()=>{const raf=window.requestAnimationFrame,T=[];const R=__t.R,r0=R.render;let calls=0,tri=0,rt=0,n=0;
 R.render=function(a,b){const t=performance.now();const v=r0.call(R,a,b);rt+=performance.now()-t;calls+=R.info.render.calls;tri+=R.info.render.triangles;n++;return v};
 window.requestAnimationFrame=f=>raf.call(window,t=>{const s=performance.now();f(t);T.push(performance.now()-s)});
 await new Promise(f=>setTimeout(f,3000));window.requestAnimationFrame=raf;R.render=r0;T.sort((a,b)=>a-b);
 return{calls:Math.round(calls/n),tri:Math.round(tri/n/1000)+'k',frameMs:+T[T.length>>1].toFixed(1),p90:+T[Math.floor(T.length*.9)].toFixed(1),renderMs:+(rt/n).toFixed(1),n}}"""
async def main(part):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 390, 'height': 780}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','normal');localStorage.setItem('mock.day','5');" + init_script({'A': player('aaaaaaaaaa', '테스트')}))
        A = await open_game(ctx, 'A', errs); await A.wait_for_timeout(3000)
        works = await A.evaluate("""()=>{const out=[],Z=Object.fromEntries(__t.work54.KINDS.map(v=>[v[0],v])),hit=(a,b)=>Math.abs(a.x-b.x)*2<Z[a.k][2]+Z[b.k][2]+2&&Math.abs(a.z-b.z)*2<Z[a.k][3]+Z[b.k][3]+2;
          for(const k of ['river','lake','park','tunnel','signal','bridge','lake','park','river','park','lake','tunnel']){let best=null,bd=1e9;for(let x=-90;x<=90;x+=2)for(let z=-90;z<=60;z+=2){const w={k,x,z,r:0};if(out.some(o=>hit(o,w)))continue;const d=Math.hypot(x,z+50);if(d<bd&&__t.work54.fits(w)===true){bd=d;best=w}}if(best)out.push({...best,id:out.length+1,zone:'0-1',o:'aaaaaaaaaa',n:'테스트',st:'build',built:1})}return out}""")
        spots = [[0, 14, 0], [56, 16, 3.14], [0, -36, 3.14]]
        async def tour(tag):
            for x, z, ry in spots:
                await A.evaluate("([x,z,ry])=>{const p=__t.people.get(__t.me.id);p.x=x;p.z=z;p.ry=ry;__t.setCam(0,20)}", [x, z, ry]); await A.wait_for_timeout(1500); print(tag, (x, z), await A.evaluate(PROBE), flush=True)
        await tour('빈 동네')
        cars = [{'z': '0-1', 's': s, 'o': 'p%d' % s, 'n': '친구', 'k': 'car', 'c': '#3f8cf0', 'p': '12캘%d' % s, 'ends': 4e12} for s in range(1, 7)]
        await A.evaluate("([w,c])=>{localStorage.setItem('mock.work54',JSON.stringify(w));localStorage.setItem('mock.park54',JSON.stringify(c))}", [works, cars])
        t = await A.evaluate("""async()=>{const L=[];let last=performance.now(),on=true;(function f(){const n=performance.now();L.push(n-last);last=n;if(on)setTimeout(f,0)})();__t.work54.see(0);__t.park54.see(0);await new Promise(f=>setTimeout(f,2500));on=false;const s=performance.now();for(const o of [...__t.work54.shown.values()])o.key='';__t.work54.draw();return{'가장 긴 멈춤ms':Math.round(Math.max(...L)),'다시 그리기ms':Math.round(performance.now()-s),works:__t.work54.shown.size,cars:__t.park54.shown.size}}"""); print(t)
        await tour('꽉 찬 동네')
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 'full'))
