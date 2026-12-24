"""화면 밖 배경을 안 그리는지, 그러면서 화면에 보여야 할 배경이 사라지지 않는지 본다. 드로콜 수도 잰다.
사용: python view.py [페이지]"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
from common import *
OUT = Path(__file__).parent / 'out'; PAGE = sys.argv[1] if len(sys.argv) > 1 else 'test.html'
src = (OUT / PAGE).read_text(encoding='utf-8'); HOOK = 'const u=water38.uniforms;u.t.value=t;'; END = 'sport45.draw(dt);R.render(S,cam);'
assert src.count(HOOK) == 1 and src.count(END) == 1
(OUT / ('view-' + PAGE)).write_text(src.replace(HOOK, 'window.w54=wild;' + HOOK).replace(END, 'sport45.draw(dt);window.after54?.();if(window.go54){R.render(S,cam);window.calls54=R.info.render.calls}window.f54=(window.f54||0)+1;'), encoding='utf-8')
CHECK = """async([x,z,a])=>{const n=()=>new Promise(ok=>{const f=window.f54;const t=setInterval(()=>{if(window.f54>f+1){clearInterval(t);ok()}},4)});
 const {cam,people,me,setCam}=__t,set=(p,a)=>{setCam(a,13);const u=people.get(me.id);u.x=p[0];u.z=p[1];u.dx32=u.dz32=0};set([x,z],a);const u=people.get(me.id);let shown=0,lost=[],near=0;
 // 카메라가 부드럽게 따라오므로 자리 잡을 때까지 기다린 뒤, 그 순간의 카메라로 검사한다.
 for(let i=0;i<9;i++){await n();set([x,z],a)}
 await new Promise(ok=>{window.after54=()=>{window.after54=null;cam.updateMatrixWorld();const m=new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse),q=new THREE.Matrix4(),v=new THREE.Vector3(),fr=new THREE.Frustum().setFromProjectionMatrix(m);
  const R=[42,58,85][2];
  for(const w of w54){if(w.ins.visible){shown++;continue}
   if(Math.abs(w.x-u.x)>=R||Math.abs(w.z-u.z)>=R)continue;
   const c=cam.position,U=u.x-c.x,V=u.z-c.z;
   if(w.k==='tree'&&w.list.some(([a,b])=>{const dx=a-c.x,dz=b-c.z,r=(U*dx+V*dz)/(U*U+V*V+.01);return r>0&&r<1&&Math.hypot(dx-r*U,dz-r*V)<1.24}))continue;
   near++;const P=w.ins.geometry.attributes.position;let hit=false;
   for(let i=0;i<w.ins.count&&!hit;i++){w.ins.getMatrixAt(i,q);for(let j=0;j<P.count;j+=3){if(fr.containsPoint(v.fromBufferAttribute(P,j).applyMatrix4(q))){hit=true;break}}}
   if(hit)lost.push(w.k)}ok()}});return{shown,off:near,lost}}"""
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(args=ARGS); ctx = await b.new_context(viewport={'width': 200, 'height': 420}); errs = []
        await ctx.add_init_script("localStorage.setItem('ct.quality38','high');" + init_script({'A': player('aaaaaaaaaa', '테스트')}))
        A = await open_game(ctx, 'A', errs, 'view-' + PAGE); await A.wait_for_function('()=>window.w54&&w54.length>50', timeout=40000); await A.wait_for_timeout(3000)
        spots = [(0, 6), (20, 30), (0, 60), (-40, 50), (60, 0), (-60, 5), (108, 66), (140, 3), (90, 40), (30, 90)]
        shown = off = 0; lost = []; draws = []
        for i, (x, z) in enumerate(spots):
            for a in ((0, 1.57, 3.14, 4.71) if i % 2 == 0 else (.8, 2.4, 3.9, 5.5)):
                r = await A.evaluate(CHECK, [x, z, a]); shown += r['shown']; off += r['off']; lost += r['lost']
            if i < 4:
                draws.append(await A.evaluate("()=>new Promise(ok=>{window.calls54=0;window.go54=true;const t=setInterval(()=>{if(window.calls54){clearInterval(t);window.go54=false;ok(window.calls54)}},20)})"))
        print(PAGE, '40곳에서 그린 묶음', shown, '화면 밖이라 뺀 묶음', off, '잘못 사라진 것', lost, '드로콜', draws, errs); await b.close()
        assert not lost and not errs; print('errors []')
asyncio.run(main())
