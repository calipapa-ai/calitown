-- 5.4 할아버지 마을 공사. 새 표 하나와 함수 둘만 더한다. 지금 있는 것은 바꾸지 않는다. 두 번 실행해도 괜찮다.
-- 값(500코인), 크기, 한 동네 12개는 index.html 의 work54 와 같아야 한다. 하루는 한국 시간 자정에 바뀐다.
-- st: plan 설계도만 있음, set 자리를 정함, build 공사 시작(built = 시작한 날, 다음 날이면 완성)
create table if not exists living51.work54 (id bigint generated always as identity primary key, zone text not null, owner text not null, k text not null check (k in ('river','bridge','tunnel','signal','lake','park')),
  st text not null default 'plan' check (st in ('plan','set','build')), x integer, z integer, r integer, built date, made timestamptz not null default now());
create index if not exists work54_zone on living51.work54(zone);
create index if not exists work54_owner on living51.work54(owner);
alter table living51.work54 enable row level security;

create or replace function living51.size54(p_k text, p_r integer) returns integer[] language sql immutable set search_path = pg_catalog as $$
  select case when p_r % 2 = 1 then array[s[2], s[1]] else s end from (select case p_k when 'river' then array[20,7] when 'bridge' then array[11,9] when 'tunnel' then array[11,8] when 'signal' then array[2,2] when 'lake' then array[16,12] else array[14,12] end s) q
$$;
revoke all on function living51.size54(text, integer) from public;

-- p_op: see 보기, order 설계도 받기(500코인), set 자리 고정, start 다 했어요, remove 치우기(코인은 안 돌려준다)
create or replace function public.ct_work54(p_id text, p_secret text, p_op text, p_zone text, p_k text default null, p_x integer default null, p_z integer default null, p_r integer default null, p_n bigint default null, p_price integer default null) returns jsonb
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players; w living51.work54; today date := (now() at time zone 'Asia/Seoul')::date; a integer[]; lot text;
begin
  r := public.ct_row(p_id, p_secret);
  if p_zone is null or p_zone !~ '^[0-9]{1,2}-[1-9][0-9]{0,8}$' then raise exception 'bad_request'; end if;
  if p_op is null or p_op not in ('see','order','set','start','remove') then raise exception 'bad_request'; end if;
  if p_op <> 'see' then
    perform pg_advisory_xact_lock(hashtext('work54:' || p_zone));
    select * into r from public.calitown_players where id = p_id for update;
  end if;
  if p_op = 'order' then
    if p_k is null or p_k not in ('river','bridge','tunnel','signal','lake','park') then raise exception 'bad_request'; end if;
    if p_price is distinct from 500 then raise exception 'changed51'; end if;
    lot := r.house->>'lot';
    if lot is null or (case when position(':' in lot) > 0 then split_part(lot, ':', 1) else '0-1' end) <> p_zone then raise exception 'live54'; end if;
    if exists (select 1 from living51.work54 where owner = p_id and (st <> 'build' or built >= today)) then raise exception 'mine54'; end if;
    if exists (select 1 from living51.work54 where zone = p_zone and st = 'build' and built >= today) then raise exception 'busy54'; end if;
    if (select count(*) from living51.work54 where zone = p_zone) >= 12 then raise exception 'full54'; end if;
    if r.coins < 500 then raise exception 'no_coins'; end if;
    insert into living51.work54(zone, owner, k) values (p_zone, p_id, p_k);
    update public.calitown_players set coins = coins - 500, updated_at = now() where id = p_id returning * into r;
  elsif p_op = 'set' then
    select * into w from living51.work54 where owner = p_id and zone = p_zone and st in ('plan','set') for update;
    if not found then raise exception 'none54'; end if;
    if p_x is null or p_z is null or p_r is null or p_r not between 0 and 3 or abs(p_x) > 170 or abs(p_z) > 170 then raise exception 'bad_request'; end if;
    a := living51.size54(w.k, p_r);
    -- 다리는 강과 같은 방향으로 강 한가운데에만 겹칠 수 있다.
    if exists (select 1 from living51.work54 o cross join lateral (select living51.size54(o.k, o.r) b) q where o.zone = p_zone and o.id <> w.id and o.x is not null
        and abs(o.x - p_x) * 2 < a[1] + b[1] and abs(o.z - p_z) * 2 < a[2] + b[2]
        and not (least(o.k, w.k) = 'bridge' and greatest(o.k, w.k) = 'river' and o.r % 2 = p_r % 2
          and case when p_r % 2 = 0 then o.z = p_z and abs(o.x - p_x) <= 7 else o.x = p_x and abs(o.z - p_z) <= 7 end)) then raise exception 'spot54'; end if;
    update living51.work54 set st = 'set', x = p_x, z = p_z, r = p_r where id = w.id;
  elsif p_op = 'start' then
    select * into w from living51.work54 where owner = p_id and zone = p_zone and st = 'set' for update;
    if not found then raise exception 'none54'; end if;
    if exists (select 1 from living51.work54 where zone = p_zone and st = 'build' and built >= today) then raise exception 'busy54'; end if;
    update living51.work54 set st = 'build', built = today where id = w.id;
  elsif p_op = 'remove' then
    delete from living51.work54 where id = p_n and owner = p_id and zone = p_zone and st = 'build' and built < today;
    if not found then raise exception 'none54'; end if;
  end if;
  return jsonb_build_object('coins', r.coins,
    'mine', (select jsonb_build_object('id', id, 'zone', zone, 'k', k, 'st', st, 'x', x, 'z', z, 'r', r54) from (select id, zone, k, st, x, z, work54.r as r54 from living51.work54 where owner = p_id and (st <> 'build' or built >= today) order by id limit 1) m),
    'full', (select count(*) >= 12 from living51.work54 where zone = p_zone),
    'works', coalesce((select jsonb_agg(jsonb_build_object('id', o.id, 'o', o.owner, 'n', p.name, 'k', o.k, 'x', o.x, 'z', o.z, 'r', o.r, 's', case when o.st = 'set' then 'set' when o.built < today then 'done' else 'build' end) order by o.id)
      from living51.work54 o join public.calitown_players p on p.id = o.owner where o.zone = p_zone and o.x is not null), '[]'::jsonb));
end $$;
revoke all on function public.ct_work54(text, text, text, text, text, integer, integer, integer, bigint, integer) from public;
grant execute on function public.ct_work54(text, text, text, text, text, integer, integer, integer, bigint, integer) to anon, authenticated;
