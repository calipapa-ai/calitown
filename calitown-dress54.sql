-- 5.4 의상샵. 새 표 두 개와 함수 하나만 더한다. 지금 있는 집, 가구, 코인은 바꾸지 않는다. 두 번 실행해도 괜찮다.
-- 값은 index.html 의 DRESS54 와 같아야 한다.
create table if not exists living51.dress54 (k text primary key, price integer not null check (price > 0));
create table if not exists living51.closet54 (owner text not null, k text not null references living51.dress54(k), made timestamptz not null default now(), primary key (owner, k));
alter table living51.dress54 enable row level security;
alter table living51.closet54 enable row level security;
insert into living51.dress54 (k, price) values
  ('angel', 300),
  ('fairy', 250),
  ('dragon', 280),
  ('cape', 150),
  ('balloon', 120),
  ('crown', 300),
  ('tiara', 200),
  ('wizard', 150),
  ('unicorn', 180),
  ('princess', 300),
  ('hanbok', 250),
  ('astro', 280)
on conflict (k) do update set price = excluded.price;

-- p_k 가 없으면 가진 것만 알려 주고, 있으면 산다.
create or replace function public.ct_closet54(p_id text, p_secret text, p_k text default null, p_price integer default null) returns jsonb
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players; cost int;
begin
  r := public.ct_row(p_id, p_secret);
  if p_k is not null then
    select * into r from public.calitown_players where id = p_id for update;
    select price into cost from living51.dress54 where k = p_k;
    if cost is null or cost is distinct from p_price then raise exception 'changed51'; end if;
    if exists (select 1 from living51.closet54 where owner = p_id and k = p_k) then raise exception 'have54'; end if;
    if r.coins < cost then raise exception 'no_coins'; end if;
    update public.calitown_players set coins = coins - cost, updated_at = now() where id = p_id returning * into r;
    insert into living51.closet54(owner, k) values (p_id, p_k);
  end if;
  return jsonb_build_object('coins', r.coins, 'items', coalesce((select jsonb_agg(k order by made, k) from living51.closet54 where owner = p_id), '[]'::jsonb));
end $$;
revoke all on function public.ct_closet54(text, text, text, integer) from public;
grant execute on function public.ct_closet54(text, text, text, integer) to anon, authenticated;
