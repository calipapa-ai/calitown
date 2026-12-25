"""보물찾기: 코인 줍기, 상자 열기, 하루 한도, 저장, 걸어서 갈 수 있는 자리인지 확인한다."""
import asyncio, sys
from playwright.async_api import async_playwright
from common import *

# 분수 앞에서 걸어서 닿는 곳을 1m 칸으로 채운 뒤, 보물이 나올 수 있는 자리가 모두 그 안(1.5m)에 드는지 본다.
REACH = """()=>{const T=__t,R=T.radius,k=(x,z)=>x+','+z,seen=new Set(),q=[[0,10]];seen.add(k(0,10));
 while(q.length){const [x,z]=q.pop();for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const u=x+a,v=z+b;if(seen.has(k(u,v))||Math.hypot(u,v)>R)continue;
  const p={id:'probe',x:u,z:v};T.land(p,x,z);if(Math.hypot(p.x-u,p.z-v)<.5){seen.add(k(u,v));q.push([u,v])}}}
 let n=0,bad=[];for(let i=0;i<4000;i++){const w=Math.random()*6.283,d=Math.sqrt(Math.random())*R,x=Math.sin(w)*d,z=Math.cos(w)*d;if(!T.treasure54.free(x,z))continue;n++;
  let ok=false;for(let a=-1;a<=1&&!ok;a++)for(let b=-1;b<=1;b++)if(seen.has(k(Math.round(x)+a,Math.round(z)+b))){ok=true;break}if(!ok)bad.push([Math.round(x),Math.round(z)])}
 return {갈수있는칸:seen.size,자리:n,못가는자리:bad.length,예:bad.slice(0,6)}}"""
GRAB = "()=>{const o=__t.treasure54.spots.find(o=>!o.t),p=__t.people.get(__t.me.id);if(o){p.x=o.x;p.z=o.z}return !!o}"

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 390, 'height': 700})
        await ctx.add_init_script("localStorage.setItem('ct.quality38','eco');" + init_script({'A': player('aaaaaaaaaa', '테스트')}))
        errs = []; A = await open_game(ctx, 'A', errs)
        await A.wait_for_function('()=>__t.treasure54.spots.length>=8', timeout=30000)
        for zone in ('0-1', '0-3'):
            if zone != '0-1':
                await A.evaluate(f"()=>{{__t.ride('{zone}');setTimeout(()=>__t.busRide37.skip(),1500)}}"); await A.wait_for_function(f"()=>__t.zone==='{zone}'", timeout=30000); await A.wait_for_timeout(2500)
            r = await A.evaluate(REACH); print(zone, r); assert r['자리'] > 300 and not r['못가는자리']
        await A.wait_for_function('()=>__t.treasure54.spots.length>=6', timeout=30000)
        await A.evaluate("()=>{const o=__t.treasure54.spots[0],p=__t.people.get(__t.me.id);p.x=o.x;p.z=o.z+3}"); await A.wait_for_timeout(1500); await A.screenshot(path='tests/out/treasure0.png')
        await A.evaluate(GRAB); await A.wait_for_function('()=>__t.treasure54.got.n>=1'); await A.screenshot(path='tests/out/treasure1.png')
        await A.wait_for_function('()=>__t.treasure54.chest', timeout=30000)
        await A.click('#bMenu'); await A.click('#fold53play'); await A.click('#treasure54'); await A.wait_for_timeout(300); await A.screenshot(path='tests/out/treasure2.png'); await A.click('#shX')
        await A.evaluate("()=>{const o=__t.treasure54.chest,p=__t.people.get(__t.me.id);p.x=o.x;p.z=o.z+1.6;__t.setCam(Math.PI*.8,11)}"); await A.wait_for_timeout(2500); await A.screenshot(path='tests/out/treasure3.png')
        assert await A.inner_text('#ctx') == '보물 상자 열기'; await A.click('#ctx'); await A.wait_for_timeout(700); await A.screenshot(path='tests/out/treasure4.png')
        g = await A.evaluate('()=>__t.treasure54.got'); assert g['c'] == 1; print('상자', g)
        await A.evaluate("()=>{const k='treasure54.'+__t.me.id,v=JSON.parse(localStorage[k]);v.n=29;localStorage[k]=JSON.stringify(v)}")
        for _ in range(3): await A.evaluate(GRAB); await A.wait_for_timeout(700)
        g = await A.evaluate('()=>__t.treasure54.got'); print('한도', g); assert g['n'] == 30
        await A.wait_for_function('()=>__t.treasure54.got.owe===0', timeout=30000); print('저장 끝')
        await A.evaluate("()=>{const k='treasure54.'+__t.me.id,v=JSON.parse(localStorage[k]);v.d='2020-01-01';v.owe=7;localStorage[k]=JSON.stringify(v)}")
        await A.reload(wait_until='commit'); await A.wait_for_function('()=>window.__t?.treasure54', timeout=60000)
        g = await A.evaluate('()=>__t.treasure54.got'); print('다음 날', g); assert g['n'] == 0 and g['c'] == 0 and g['sum'] == 0
        print('errors', errs); await b.close(); sys.exit(1 if errs else 0)
asyncio.run(main())
