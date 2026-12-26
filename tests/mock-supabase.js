// 테스트용 가짜 Supabase. 실제 서버 대신 같은 브라우저의 BroadcastChannel로 탭끼리 실시간 메시지를 주고받아.
// window.__tx: 내가 보낸 broadcast 수, window.__rx[event]: 받은 수, window.__pt/__ptl: presence(track) 호출 기록.
window.supabase={createClient:()=>({rpc:async(fn,a)=>{
  // window.__home54={coins,house,rev,stairs,items}: 집이 있는 사람으로 시험할 때 쓴다 (tests/stairs.py).
  const H=window.__home54;if(H){const st=()=>({data:{coins:H.coins,bag:[],house:H.house,shop:null,pets:[]},error:null}),copy=v=>JSON.parse(JSON.stringify(v));
   if(['ct_join','ct_me','ct_house','ct_wear'].includes(fn))return st();
   // window.__town54: 다른 사람들의 집 목록 (tests/flat.py)
   if(fn==='ct_flat54'){const all=(window.__town54||[]).filter(t=>t.house.lot===a.p_lot);if(a.p_op==='join'&&all.some(t=>t.house.apt54.f===a.p_floor))return{data:null,error:{message:'taken54'}};
    H.house={lot:a.p_lot,zone:a.p_zone,style:'apt',...(a.p_op==='build'?{wall:a.p_wall,roof:a.p_roof,apt54:{n:a.p_name,f:1,by:H.id}}:{wall:all[0].house.wall,roof:all[0].house.roof,apt54:{...all[0].house.apt54,f:a.p_floor}})};return st()}
   if(fn==='ct_block'&&window.__town54)return{data:copy([...(H.house?[{id:H.id,name:'테스트',house:H.house,shop:null,pets:[]}]:[]),...window.__town54]),error:null};
   if(fn==='ct_block')return{data:copy([{id:a.p_id||H.id,name:'테스트',house:H.house,shop:null,pets:[]}].map(v=>({...v,id:H.id}))),error:null};
   if(fn==='ct_stairs54'){if(H.stairs)return{data:null,error:{message:'up54'}};H.coins-=a.p_price;H.stairs=true;H.rev++;H.house={...H.house,up54:true,style:'two'};return st()}
   if(fn==='ct_living51'){if(a.p_op==='save'){H.rev++;H.items=H.items.map(o=>({...o,x:null,z:null,t:0,up:0,...a.p_data.p.find(q=>q.id===o.id)}))}return{data:copy({rev:H.rev,wall:0,floor:0,stairs:H.stairs,coins:H.coins,deals:[],items:H.items}),error:null}}}
  // 주차장은 localStorage에 두어 탭끼리 같이 본다. window.__park54s: 주차 시간(초)
  if(fn==='ct_park54'){const T=Date.now(),bad=m=>({data:null,error:{message:m}}),own=JSON.parse(localStorage.getItem('ride54.'+a.p_id)||'{}').own||[],C=window.__ride54=window.__ride54||{coins:1000,items:own};let all=JSON.parse(localStorage.getItem('mock.park54')||'[]').filter(v=>v.ends>T);
   if(a.p_op==='in'){if(a.p_price!==5)return bad('changed51');const w=own.find(v=>v.k===a.p_k);if(!w)return bad('none54');if(all.some(v=>v.o===a.p_id))return bad('parked54');if(C.coins<5)return bad('no_coins');if(all.some(v=>v.z===a.p_zone&&v.s===a.p_spot))return bad('spot54');C.coins-=5;all.push({z:a.p_zone,s:a.p_spot,o:a.p_id,n:'테스트',...w,ends:T+(window.__park54s||600)*1000})}
   if(a.p_op==='out')all=all.filter(v=>v.o!==a.p_id);localStorage.setItem('mock.park54',JSON.stringify(all));const L=v=>({...v,left:Math.ceil((v.ends-T)/1000)}),m=all.find(v=>v.o===a.p_id);return{data:{coins:C.coins,mine:m?L(m):null,cars:all.filter(v=>v.z===a.p_zone).map(L)},error:null}}
  // 마을 공사도 탭끼리 같이 본다. localStorage 'mock.day' 만큼 날짜를 민다.
  if(fn==='ct_work54'){const T=+(localStorage.getItem('mock.day')||0),bad=m=>({data:null,error:{message:m}}),C=window.__work54=window.__work54||{coins:+(localStorage.getItem('mock.coins')||1000)};let all=JSON.parse(localStorage.getItem('mock.work54')||'[]');const busy=all.some(w=>w.zone===a.p_zone&&w.st==='build'&&w.built>=T),mineOf=()=>all.find(w=>w.o===a.p_id&&(w.st!=='build'||w.built>=T))||null,own=mineOf();
   if(a.p_op==='order'){if(a.p_price!==500)return bad('changed51');if(own)return bad('mine54');if(busy)return bad('busy54');if(C.coins<500)return bad('no_coins');C.coins-=500;all.push({id:all.length+1,zone:a.p_zone,o:a.p_id,n:a.p_id[0]==='a'?'테스트':'친구',k:a.p_k,st:'plan'})}
   if(a.p_op==='set'){if(!own||own.st==='build')return bad('none54');Object.assign(own,{st:'set',x:a.p_x,z:a.p_z,r:a.p_r})}
   if(a.p_op==='start'){if(own?.st!=='set')return bad('none54');if(busy)return bad('busy54');own.st='build';own.built=T}
   if(a.p_op==='remove')all=all.filter(w=>w.id!==a.p_n);
   localStorage.setItem('mock.work54',JSON.stringify(all));return{data:{coins:C.coins,mine:mineOf(),full:false,works:all.filter(w=>w.zone===a.p_zone&&w.x!=null).map(w=>({...w,s:w.st==='set'?'set':w.built<T?'done':'build'}))},error:null}}
  if(fn==='ct_bell54'){window.__bell=(window.__bell||0)+1;return window.__bellFail?{data:null,error:{message:'x'}}:{data:null,error:null}}
  if(fn==='ct_ride54'){const C=window.__ride54=window.__ride54||{coins:1000,items:JSON.parse(localStorage.getItem('ride54.'+a.p_id)||'{}').own||[]},o=C.items.find(v=>v.k===a.p_k);if(a.p_k){if(!/^[0-9가-힣]{0,8}$/.test(a.p_plate||''))return{data:null,error:{message:'plate54'}};if(a.p_price==null){if(!o)return{data:null,error:{message:'none54'}};o.c=a.p_c;o.p=a.p_plate||''}else{if(o)return{data:null,error:{message:'have54'}};if(C.coins<a.p_price)return{data:null,error:{message:'no_coins'}};C.coins-=a.p_price;C.items.push({k:a.p_k,c:a.p_c,p:a.p_plate||''})}}return{data:JSON.parse(JSON.stringify(C)),error:null}}
  if(fn==='ct_closet54'){const C=window.__closet54=window.__closet54||{coins:1000,items:[]};if(a.p_k){if(C.items.includes(a.p_k))return{data:null,error:{message:'have54'}};if(C.coins<a.p_price)return{data:null,error:{message:'no_coins'}};C.coins-=a.p_price;C.items.push(a.p_k)}return{data:JSON.parse(JSON.stringify(C)),error:null}}
  if(fn==='ct_mail31')return{data:{state:'ok',mail:[],blocks:[]},error:null};
  if(fn==='ct_block'&&window.__fail54){return{data:null,error:{message:'끊김'}}}
  if(fn==='ct_places'&&window.__places54)return{data:window.__places54.filter(t=>t.name.includes(a.q)||t.shop?.name.includes(a.q)),error:null};
  if(fn==='ct_living51')return{data:{rev:0,wall:0,floor:0,coins:1000,deals:[],items:[]},error:null};if(fn==='ct_town'||fn==='ct_block'||fn==='ct_places')return{data:[],error:null};
  if(['ct_join','ct_house','ct_shop','ct_me','ct_wear'].includes(fn))return{data:{coins:1000,bag:[],house:null,shop:null,pets:[]},error:null};
  if(fn==='ct_earn')return{data:{coins:1000,bag:[],house:null,shop:null,pets:[]},error:null};
  return{data:null,error:{message:'x'}}},
 channel:(name,cfg)=>{const bc=new BroadcastChannel('bc:'+name);const hs=[];let mine=null;const st={};const key=cfg?.config?.presence?.key;
  window.__rx=window.__rx||{};
  const sync=()=>hs.filter(h=>h[0]==='presence').forEach(h=>h[2]());
  const c={on:(type,f,cb)=>{hs.push([type,f,cb]);return c},subscribe:cb=>{bc.postMessage({hello:1});cb&&setTimeout(()=>cb('SUBSCRIBED'),30);return c},
   track:async row=>{window.__pt=(window.__pt||0)+1;(window.__ptl=window.__ptl||[]).push(name.slice(-12)+'@'+Math.round(performance.now()/1000));mine=row;st[key]=[row];bc.postMessage({pres:row,key});sync();return 'ok'},untrack:async()=>'ok',
   send:async m=>{window.__tx=(window.__tx||0)+1;if(m.event==='mv')window.__mv=(window.__mv||0)+1;bc.postMessage({event:m.event,payload:m.payload});return 'ok'},presenceState:()=>st};
  bc.onmessage=e=>{const d=e.data;if(d.hello){if(mine)bc.postMessage({pres:mine,key});return}
   if(d.pres){st[d.key]=[d.pres];sync();return}
   if(d.unpres){delete st[d.unpres];sync();return}
   window.__rx[d.event]=(window.__rx[d.event]||0)+1;
   hs.filter(h=>h[0]==='broadcast'&&h[1].event===d.event).forEach(h=>h[2]({payload:d.payload}))};
  c._close=()=>bc.close();return c},removeChannel:c=>{try{c._close()}catch{}}})}
