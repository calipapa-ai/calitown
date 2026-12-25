-- 5.4 마을 주차장. 새 표 하나와 함수 하나만 더한다. calitown-ride54.sql 다음에 실행한다. 지금 있는 것은 바꾸지 않는다. 두 번 실행해도 괜찮다.
-- 값(5코인), 시간(10분), 칸 수(6)는 index.html 의 park54 와 같아야 한다.
create table if not exists living51.park54 (zone text not null, spot integer not null check (spot between 1 and 6), owner text not null unique, k text not null references living51.ride54(k), ends timestamptz not null, primary key (zone, spot));
alter table living51.park54 enable row level security;

-- p_op: see 보기, in 세우기(5코인), out 빼기. 시간이 지난 차는 저절로 빠진다.
create or replace function public.ct_park54(p_id text, p_secret text, p_op text, p_zone text, p_spot integer default null, p_k text default null, p_price integer default null) returns jsonb
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players;
begin
  r := public.ct_row(p_id, p_secret);
  if p_zone is null or p_zone !~ '^[0-9]{1,2}-[1-9][0-9]{0,8}$' then raise exception 'bad_request'; end if;
  if p_op = 'in' then
    if p_spot is null or p_spot not between 1 and 6 then raise exception 'bad_request'; end if;
    if p_price is distinct from 5 then raise exception 'changed51'; end if;
    select * into r from public.calitown_players where id = p_id for update;
    if not exists (select 1 from living51.garage54 where owner = p_id and k = p_k) then raise exception 'none54'; end if;
    delete from living51.park54 where ends <= now();
    if exists (select 1 from living51.park54 where owner = p_id) then raise exception 'parked54'; end if;
    if r.coins < 5 then raise exception 'no_coins'; end if;
    insert into living51.park54(zone, spot, owner, k, ends) values (p_zone, p_spot, p_id, p_k, now() + interval '10 minutes') on conflict do nothing;
    if not found then raise exception 'spot54'; end if;
    update public.calitown_players set coins = coins - 5, updated_at = now() where id = p_id returning * into r;
  elsif p_op = 'out' then
    delete from living51.park54 where owner = p_id;
  elsif p_op is distinct from 'see' then raise exception 'bad_request';
  end if;
  return jsonb_build_object('coins', r.coins,
    'mine', (select jsonb_build_object('z', zone, 's', spot, 'k', k, 'left', ceil(extract(epoch from ends - now()))::int) from living51.park54 where owner = p_id and ends > now()),
    'cars', coalesce((select jsonb_agg(jsonb_build_object('s', a.spot, 'o', a.owner, 'n', p.name, 'k', a.k, 'c', g.c, 'p', g.plate, 'left', ceil(extract(epoch from a.ends - now()))::int) order by a.spot)
      from living51.park54 a join living51.garage54 g on g.owner = a.owner and g.k = a.k join public.calitown_players p on p.id = a.owner where a.zone = p_zone and a.ends > now()), '[]'::jsonb));
end $$;
revoke all on function public.ct_park54(text, text, text, text, integer, text, integer) from public;
grant execute on function public.ct_park54(text, text, text, text, integer, text, integer) to anon, authenticated;
