-- 5.4 탈것 상점. 새 표 두 개와 함수 하나만 더한다. 지금 있는 집, 가구, 코인은 바꾸지 않는다. 두 번 실행해도 괜찮다.
-- 값은 index.html 의 RIDES54 와 같아야 한다.
create table if not exists living51.ride54 (k text primary key, price integer not null check (price > 0));
create table if not exists living51.garage54 (owner text not null, k text not null references living51.ride54(k), c text not null, plate text not null default '', made timestamptz not null default now(), primary key (owner, k));
alter table living51.ride54 enable row level security;
alter table living51.garage54 enable row level security;
insert into living51.ride54 (k, price) values
  ('bike', 100),
  ('moto', 250),
  ('car', 400)
on conflict (k) do update set price = excluded.price;

-- p_k 가 없으면 가진 것만 알려 준다. p_price 가 있으면 사고, 없으면 가진 것의 색과 번호판만 바꾼다(공짜).
create or replace function public.ct_ride54(p_id text, p_secret text, p_k text default null, p_c text default null, p_plate text default null, p_price integer default null) returns jsonb
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players; cost int; num54 text := coalesce(p_plate, '');
begin
  r := public.ct_row(p_id, p_secret);
  if p_k is not null then
    if p_c is null or p_c !~ '^#[0-9a-f]{6}$' or num54 !~ '^[0-9가-힣]{0,8}$' then raise exception 'plate54'; end if;
    select * into r from public.calitown_players where id = p_id for update;
    if p_price is null then
      update living51.garage54 set c = p_c, plate = num54 where owner = p_id and k = p_k;
      if not found then raise exception 'none54'; end if;
    else
      select price into cost from living51.ride54 where k = p_k;
      if cost is null or cost is distinct from p_price then raise exception 'changed51'; end if;
      if exists (select 1 from living51.garage54 where owner = p_id and k = p_k) then raise exception 'have54'; end if;
      if r.coins < cost then raise exception 'no_coins'; end if;
      update public.calitown_players set coins = coins - cost, updated_at = now() where id = p_id returning * into r;
      insert into living51.garage54(owner, k, c, plate) values (p_id, p_k, p_c, num54);
    end if;
  end if;
  return jsonb_build_object('coins', r.coins, 'items', coalesce((select jsonb_agg(jsonb_build_object('k', k, 'c', c, 'p', plate) order by made, k) from living51.garage54 where owner = p_id), '[]'::jsonb));
end $$;
revoke all on function public.ct_ride54(text, text, text, text, text, integer) from public;
grant execute on function public.ct_ride54(text, text, text, text, text, integer) to anon, authenticated;
