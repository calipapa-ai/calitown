-- 5.4 이층집. 칸을 더하고 함수 규칙을 고친다. 지금 있는 가구, 집, 코인은 바꾸지 않는다. 두 번 실행해도 괜찮다.
alter table living51.profile add column if not exists stairs boolean not null default false;
alter table living51.piece add column if not exists up integer not null default 0;

-- 계단과 그 앞은 비워 둔다 (index.html 의 taken54 와 같은 규칙).
create or replace function living51.stair54(u integer, x integer, z integer, w integer, d integer) returns boolean
language sql immutable as $$
  select (x + w > 12 and z < 7 and z + d > 2) or (u = 0 and x + w > 11 and z < 8 and z + d > 7) or (u = 1 and x + w > 11 and z < 2)
$$;

-- ct_living51: 층(up)을 읽고 저장한다. 찾는 글이 정확히 있을 때만 고치고, 하나라도 없으면 전부 멈춘다.
do $patch$
declare src text := pg_get_functiondef('public.ct_living51(text,text,text,jsonb)'::regprocedure); pair text[];
begin
  if position('stair54' in src) > 0 then return; end if;
  foreach pair slice 1 in array array[
    ['xx int;', 'uu int; xx int;'],
    ['''floor'',f.floor,''items'',', '''floor'',f.floor,''stairs'',f.stairs,''items'','],
    ['''floor'',f.floor,''coins'',', '''floor'',f.floor,''stairs'',f.stairs,''coins'','],
    ['''t'',t) order by id)', '''t'',t,''up'',up) order by id)'],
    ['''t'',t) order by made,id)', '''t'',t,''up'',up) order by made,id)'],
    ['jsonb_array_length(p_data->''p'')>36', 'jsonb_array_length(p_data->''p'')>(case when f.stairs then 72 else 36 end)'],
    ['set x=null,z=null,t=0 where', 'set x=null,z=null,t=0,up=0 where'],
    ['tt:=(v->>''t'')::int;', 'tt:=(v->>''t'')::int;uu:=coalesce((v->>''up'')::int,0);'],
    ['or (not c.rug and xx<9', 'or uu not in (0,1) or (uu=1 and not f.stairs) or (f.stairs and living51.stair54(uu,xx,zz,ww,dd)) or (uu=0 and not c.rug and xx<9'],
    ['and i.x<xx+ww', 'and i.up=uu and i.x<xx+ww'],
    ['set x=xx,z=zz,t=tt where', 'set x=xx,z=zz,t=tt,up=uu where']
  ] loop
    if (length(src) - length(replace(src, pair[1], ''))) <> length(pair[1]) then raise exception 'patch54: % ', pair[1]; end if;
    src := replace(src, pair[1], pair[2]);
  end loop;
  execute src;
end $patch$;

-- 증축: 1,500코인. 계단 자리에 있던 가구만 보관함으로 옮긴다.
create or replace function public.ct_stairs54(p_id text, p_secret text, p_price integer) returns jsonb
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players; cost constant int := 1500;
begin
  r := public.ct_row(p_id, p_secret);
  insert into living51.profile(owner) values (p_id) on conflict do nothing;
  if found then
    insert into living51.piece(owner, k, x, z, t) values (p_id,'bed',1,1,0),(p_id,'sofa',1,7,0),(p_id,'books',10,0,0),(p_id,'table',7,5,0),
      (p_id,'chair',6,5,3),(p_id,'chair',9,5,1),(p_id,'rug',6,4,0),(p_id,'pot',12,8,0);
  end if;
  perform 1 from living51.profile where owner = p_id for update;
  select * into r from public.calitown_players where id = p_id for update;
  if r.house is null then raise exception 'no_house'; end if;
  if (select stairs from living51.profile where owner = p_id) then raise exception 'up54'; end if;
  if p_price is distinct from cost then raise exception 'changed51'; end if;
  if r.coins < cost then raise exception 'no_coins'; end if;
  update living51.profile set stairs = true, rev = rev + 1 where owner = p_id;
  update living51.piece i set x = null, z = null, t = 0, up = 0 from living51.catalog c
    where i.owner = p_id and i.k = c.k and i.x is not null
      and living51.stair54(i.up, i.x, i.z, case when i.t % 2 = 0 then c.w else c.d end, case when i.t % 2 = 0 then c.d else c.w end);
  update public.calitown_players set coins = coins - cost, updated_at = now(),
    house = r.house || '{"up54":true}'::jsonb || case when coalesce(r.house->>'style','') in ('two','apt','2층 집','별빛 아파트') then '{}'::jsonb else '{"style":"two"}'::jsonb end
    where id = p_id returning * into r;
  return public.ct_state(r);
end $$;
revoke all on function public.ct_stairs54(text, text, integer) from public;
grant execute on function public.ct_stairs54(text, text, integer) to anon, authenticated;
