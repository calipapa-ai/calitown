"""다른 동네에 친구가 많을 때도 프로젝트 전체 전송량이 한도 안인지.
1) 여러 인원 분포로 전체 메시지 수 계산  2) 가짜 친구 목록을 넣고 실제로 걸으며 보낸 'mv' 수 확인  3) 장소 소식 간격"""
import asyncio, sys
from playwright.async_api import async_playwright
from common import ARGS, player, init_script, open_game

CASES = [[2], [5], [10], [2, 8], [5, 5, 5], [3, 3, 3, 3], [1, 1, 1, 12], [15], [20, 5]]
LIMIT = 16  # Free 요금제에서 지키기로 한 전체 인원. 그보다 많으면 숫자만 보여 주고 실패로 치지 않는다(알려진 한계).
# 이 탭이 각 동네에 있다고 보고 간격을 물어본 뒤, 모두 동시에 움직일 때 초당 메시지를 더한다.
CALC = """cases=>cases.map(c=>{let total=0;const gaps=[];c.forEach((n,i)=>{
 const rows=[];c.forEach((k,j)=>{if(j!==i)for(let q=0;q<k;q++)rows.push({id:'f'+j+'_'+q,zone:'20-'+(j+1)})});
 __t.share53.roster(rows);const g=n===1?2000:__t.share53.gap(n);gaps.push(Math.round(g));total+=n*n*1000/g});
 return {c,gaps,total:Math.round(total)}})"""
WALK = """()=>{const p=__t.people.get(__t.me.id);let a=0;window.__walk=setInterval(()=>{a+=.0085;p.x=Math.cos(a)*12;p.z=Math.sin(a)*12+4;p.ry=a+1.57},16)}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 360, 'height': 640})
        await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
        errs, ok = [], True
        A = await open_game(ctx, 'A', errs); B = await open_game(ctx, 'B', errs)
        await A.bring_to_front(); await A.wait_for_timeout(7000)
        for r in await A.evaluate(CALC, CASES):
            good = r['total'] <= 101
            known = sum(r['c']) > LIMIT
            ok &= good or known
            print('동네별 인원', r['c'], '간격(ms)', r['gaps'], '전체 메시지/초', r['total'], 'OK' if good else '넘침(알려진 한계)' if known else '넘침')
        # 다른 곳에서 놀이가 열려 있을 때: 놀이 몫 + 줄어든 걷기 몫이 전체 한도 안인지
        for games in ([], [45], [70], [12], [35, 35]):
            r = await A.evaluate('''gs=>{__t.share53.roster(gs.map((g,i)=>({id:'g'+i,zone:'20-'+(i+1),g})));
              const p=__t.share53.plan(2,2,false);return {walk:__t.share53.walk(),cost:Math.round(p.cost),h:Math.round(p.h)}}''', games)
            total = sum(games) + r['walk']
            ok &= total <= 100
            print('다른 놀이', games, '걷기 몫', r['walk'], '합계', total, '| 이때 1대1을 새로 열면', r['cost'], '개, 간격', r['h'])
        print('동네 인원', await A.evaluate('()=>__t.people.size'))
        await A.evaluate(WALK)
        async def rate(k):
            # 진짜 친구 목록이 덮어쓰지 않게 계속 넣어 준다
            await A.evaluate("""k=>{clearInterval(window.__fake);const rows=[];for(let i=0;i<k;i++)rows.push({id:'z'+i,zone:'20-1'});
              const f=()=>__t.share53.roster(rows);f();window.__fake=setInterval(f,50);window.__mv=0}""", k)
            await A.wait_for_timeout(6000)
            return round(await A.evaluate('()=>window.__mv') / 6, 2), round(await A.evaluate('()=>__t.moveGap52()')), round(await A.evaluate('()=>__t.share53.areaGap()'))
        quiet, busy = await rate(0), await rate(12)
        print('다른 동네 0명: 초당 mv, 간격, 장소간격', quiet)
        print('다른 동네 12명: 초당 mv, 간격, 장소간격', busy)
        ok &= busy[0] < quiet[0] and busy[0] <= 1000 / busy[1] + .4
        print('errors', errs)
        await b.close()
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
