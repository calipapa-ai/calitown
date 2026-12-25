"""네 명이 같은 동네에서 차를 타고 달린다. 친구 차가 뒤로 가거나 덜컹거리는지, 얼마나 늦게 보이는지, 신호를 얼마나 보내는지 잰다.
그리기는 꺼서 60장면으로 돌린다. 인터넷은 0.06~0.14초 늦는 것으로 한다(jitter 를 붙이면 가끔 0.3초). walk 를 붙이면 걸어 다닌다."""
import asyncio, sys
from playwright.async_api import async_playwright
from common import *
N = {'A': '테스트', 'B': '코돌이', 'C': '친구', 'D': '나비'}
P = {k: player(k.lower() * 10, n) for k, n in N.items()}
JIT = '''window.requestAnimationFrame=f=>setTimeout(()=>f(performance.now()),16);/* 뒤에 깔린 화면도 똑같이 돌린다 */
{const O=BroadcastChannel;let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
window.BroadcastChannel=class extends O{set onmessage(f){let last=0;super.onmessage=e=>{const d=e.data;if(d?.event!=='mv')return f(e);const at=Math.max(last+1,performance.now()+60+80*rnd()+(BAD&&rnd()<.08?250:0));last=at;setTimeout(()=>f(e),at-performance.now())}}get onmessage(){return super.onmessage}}}'''.replace('BAD', '1' if 'jitter' in sys.argv else '0')
PAGE = next((a for a in sys.argv[1:] if a.endswith('.html')), 'test.html')
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 320, 'height': 560}); errs = []
        await ctx.add_init_script(NODRAW + JIT + "localStorage.setItem('ct.quality38','normal');" + init_script(P))
        pg = {k: await open_game(ctx, k, errs, PAGE) for k in 'ABCD'}
        for i, p in enumerate(pg.values()):
            await p.evaluate("""i=>{__t.R.render=()=>{};if(!WALK)__t.ride54.on({k:'car',c:'#e8475f',p:'캘리'+i});const p=__t.people.get(__t.me.id);window.__tx=0;
              // 큰길(z=22.5)에서 앞뒤로 달린다. 진짜 키보드처럼 속도가 부드럽게 바뀐다.
              const W=60,z=20.9+i*1.05;let t=i*1.7,last=performance.now();window.LOG=[];window.CLK=()=>performance.timeOrigin+performance.now();
              setInterval(()=>{const n=performance.now(),dt=(n-last)/1000;last=n;t+=dt;const a=t*(WALK?6.5:15)/W;p.x=Math.sin(a)*W;p.z=z;p.ry=Math.cos(a)>0?1.57:-1.57;p.dx32=p.dz32=0;},16);
              const seen={};(function f(){const now=CLK();for(const q of __t.people.values())LOG.push([now,q.id[0],+q.x.toFixed(3),q.ride54?1:0]);requestAnimationFrame(f)})()}""".replace('WALK', '1' if 'walk' in sys.argv else '0'), i)
        await pg['A'].wait_for_timeout(3500)
        for p in pg.values(): await p.evaluate("()=>{LOG.length=0;window.__tx=0}")
        await pg['A'].wait_for_timeout(10000)
        logs = {k: await p.evaluate("()=>LOG") for k, p in pg.items()}; tx = {k: await p.evaluate("()=>window.__tx") for k, p in pg.items()}
        import bisect
        real = {k: [(r[0], r[2]) for r in v if r[1] == k.lower()] for k, v in logs.items()}
        tot = []
        for k, v in logs.items():
            out = {}
            for o in 'ABCD':
                if o == k: continue
                r = [x for x in v if x[1] == o.lower()]; T = [t for t, _ in real[o]]; X = [x for _, x in real[o]]; back = 0; err = []; rough = []
                for a, c in zip(r, r[1:]):
                    dt = max(.004, (c[0] - a[0]) / 1000); sp = (c[2] - a[2]) / dt; i = min(len(T) - 1, bisect.bisect(T, c[0])); j = max(0, i - 6); rv = (X[i] - X[j]) / max(.01, (T[i] - T[j]) / 1000)
                    err.append(abs(X[i] - c[2]))
                    if dt < .05 and abs(rv) > 6 and sp * rv < -1: back += 1
                # 0.05초 동안의 빠르기가 진짜 차와 얼마나 다른지. 크면 덜컹거리는 것이다.
                for q in range(3, len(r)):
                    a, c = r[q - 3], r[q]; i = min(len(T) - 1, bisect.bisect(T, c[0] - 80)); j = max(0, i - 14)
                    if i > j: rough.append(abs((c[2] - a[2]) / max(.004, (c[0] - a[0]) / 1000) - (X[i] - X[j]) / max(.004, (T[i] - T[j]) / 1000)))
                rough.sort(); err.sort(); out[o] = {'장면': len(r), '차 탐': all(x[3] for x in r), '덜컹m/s': round(rough[len(rough) // 2], 1), '심할때': round(rough[int(len(rough) * .95)], 1), '뒤로': back, '어긋남m': round(err[len(err) // 2], 2), '최대': round(err[int(len(err) * .98)], 2)}
            tot.append(out)
            print(k, '보낸 신호/초', round(tx[k] / 10, 1), out)
        L = [v for o in tot for v in o.values()]; print('평균', PAGE, {k: round(sum(v[k] for v in L) / len(L), 2) for k in ('덜컹m/s', '심할때', '뒤로', '어긋남m', '최대')})
        print('errors', errs); assert not errs; await b.close()
asyncio.run(main())
