"""운동 게임과 술래잡기 신호까지 합친 전송량이 한도 안인지, 게임이 끝까지 잘 되는지.
A 방장, B 진짜 친구(화면 조작), 나머지는 가짜 친구. 사용: python games.py ball 8 [페이지]   종류: ball volley race tail"""
import asyncio, sys
from playwright.async_api import async_playwright
from common import ARGS, BASE, player, init_script, open_game
KIND, N = sys.argv[1], int(sys.argv[2])
PAGE = sys.argv[3] if len(sys.argv) > 3 else 'test.html'

# 가짜 친구: 참가하고, 방장이 정한 간격(q53.g, 없으면 91ms)으로 조작을 보낸다. 모든 메시지를 종류별로 센다.
DRIVER = """([n,kind])=>{const bc=new BroadcastChannel('bc:calitown:plaza:v1'),count=window.count={},ids=[];let key='',host='',seq=1,g=91,joined=false;window.last=null;
 const look=i=>({name:'친구'+i,hair:'short',hairC:'#5c382b',skin:'#ffe0c8',top:'#2f7cf6',bot:'#24305a',hat:'none',pets:[]});
 for(let i=0;i<n;i++)ids.push('fake'+String(i).padStart(6,'0'));
 const hello=()=>ids.forEach((id,i)=>bc.postMessage({pres:{id,look:look(i),x:i*2-4,z:6,r:0,s:false},key:id}));hello();
 const out=(event,payload)=>{count[event]=(count[event]||0)+1;bc.postMessage({event,payload})};
 bc.onmessage=e=>{const d=e.data;if(d.hello)return hello();if(!d.event)return;const p=d.payload;
  const k=d.event==='sport45'?'sport:'+p.type:d.event==='tag38'?'tag:'+p.type:d.event;count[k]=(count[k]||0)+1;
  if(d.event==='sport45'&&p.state){window.last=p.state;g=p.state.q53?.g||91;
   if(p.type==='open'&&!joined&&window.go){joined=true;key=p.key;host=p.host;ids.forEach(id=>out('sport45',{type:'join',v:45,zone:'0-1',from:id,key,host,n:++seq}))}
   if(p.type==='state'&&p.state.live&&!window.sending&&kind!=='race'){window.sending=true;ids.forEach((id,i)=>{let a=i;const f=()=>{a+=.5;if(window.sending)out('sport45',{type:'axis',v:45,zone:'0-1',from:id,key,host,n:++seq,x:0,z:Math.sin(a)});setTimeout(f,g)};f()})}}
  if(d.event==='tag38'&&p.type==='open'&&!joined&&window.go){joined=true;ids.forEach(id=>out('tag38',{type:'join',v:38,zone:'0-1',from:id,roomId:p.roomId,host:p.host,stamp:Date.now(),seq:++seq}))}};}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=ARGS)
        ctx = await b.new_context(viewport={'width': 360, 'height': 640})
        await ctx.add_init_script(init_script({'A': player('aaaaaaaaaa', '테스트'), 'B': player('bbbbbbbbbb', '코돌이')}))
        errs = []
        D = await ctx.new_page(); await D.goto(BASE + 'driver.html'); await D.evaluate(DRIVER, [N - 2, KIND])
        A = await open_game(ctx, 'A', errs, PAGE); B = await open_game(ctx, 'B', errs, PAGE)
        await A.wait_for_timeout(6000)
        await D.evaluate('()=>{window.go=true}')
        click = lambda pg, q: pg.evaluate("q=>{const e=document.querySelector(q);if(!e||e.disabled)throw Error('없음 '+q);e.click()}", q)
        async def until(pg, js, ms=12000):
            await pg.wait_for_function(js, timeout=ms, polling=100)
        if KIND == 'tail':
            await click(A, '#tagMenu38')
            await A.evaluate("()=>{const b=[...document.querySelectorAll('dialog[open] button')].find(b=>/만들|열기|시작/.test(b.textContent));if(!b)throw Error([...document.querySelectorAll('dialog[open] button')].map(b=>b.textContent).join('|'));b.click()}")
            await until(B, "()=>[...document.querySelectorAll('button')].some(b=>/꼬리잡기 참가/.test(b.textContent)&&!b.hidden)")
            await B.evaluate("()=>[...document.querySelectorAll('button')].find(b=>/꼬리잡기 참가/.test(b.textContent)).click()")
            await B.wait_for_timeout(300)
            await B.evaluate("()=>[...document.querySelectorAll('dialog[open] button')].find(b=>b.textContent==='참가하기')?.click()")
            await A.wait_for_timeout(1500)
            await A.evaluate("()=>[...document.querySelectorAll('dialog[open] button')].find(b=>/시작/.test(b.textContent)).click()")
            await until(A, "()=>document.body.classList.contains('chase38')"); await until(B, "()=>document.body.classList.contains('chase38')")
        else:
            await click(A, '#athMenu45'); await click(A, '#' + KIND + '45'); await click(A, '#create45')
            await until(B, "()=>!document.querySelector('#athMenu45').disabled"); await B.wait_for_timeout(2600)
            await click(B, '#athMenu45'); await until(B, "()=>document.querySelector('#accept45')"); await click(B, '#accept45')
            await until(A, "()=>document.querySelector('#start45')&&!document.querySelector('#start45').disabled")
            await A.wait_for_timeout(800); await click(A, '#start45')
            await until(B, '()=>__t.sport45.active()')
        # B 는 방향키로 계속 움직임
        await B.evaluate("""()=>{let i=0;const K=['KeyD','KeyA','KeyW','KeyS'];setInterval(()=>{K.forEach(c=>dispatchEvent(new KeyboardEvent('keyup',{code:c})));dispatchEvent(new KeyboardEvent('keydown',{code:K[i++%4]}))},700)}""")
        if KIND == 'race':
            await B.evaluate("()=>setInterval(()=>document.querySelector('#go45')?.click(),950)")
        await A.wait_for_timeout(4500)
        await D.evaluate("()=>{for(const k in count)delete count[k]}")
        await A.wait_for_timeout(9000)
        c = await D.evaluate('()=>({...count})')
        total = sum(v for k, v in c.items() if k != 'mv') * N / 9
        walk = c.get('mv', 0) * N / 9
        await A.screenshot(path='tests/out/game-%s-%d-A.png' % (KIND, N)); await B.screenshot(path='tests/out/game-%s-%d-B.png' % (KIND, N))
        last = await D.evaluate("()=>last&&{t:Math.round(last.t),q:last.q53,players:last.players.length,moved:last.players[1]&&[last.players[1].x,last.players[1].z]}")
        load = await A.evaluate("()=>__t.share53?.mine?.()")
        print(KIND, N, '명 | 놀이', round(total), '걷기', round(walk), '합계/초', round(total + walk), '| 예상', load and round(load), '|', c, '|', last)
        live = await B.evaluate("k=>k==='tail'?document.body.classList.contains('chase38'):__t.sport45.active()||!!document.querySelector('#results45,#again45')", KIND)
        print('친구 화면에서 진행 중', live, 'errors', errs)
        await b.close()
        sys.exit(0 if live and not errs and total + walk <= 105 else 1)
asyncio.run(main())
