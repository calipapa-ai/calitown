-- 5.4 아파트. 함수 하나를 더하고 ct_house 를 조금 고친다. 표는 만들지 않고, 지금 있는 집, 가구, 코인은 바꾸지 않는다. 두 번 실행해도 괜찮다.
-- 아파트에 사는 사람의 house 에 apt54={n:이름,f:층,by:처음 지은 사람}이 들어간다.

-- 집 짓기와 이사: 빈 땅 규칙은 원래 그대로. 아파트 표시(apt54)와 이층 표시(up54)는 서버만 정할 수 있게 한다.
create or replace function public.ct_house(p_id text, p_secret text, p_house jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  r := ct_row(p_id, p_secret);
  select * into r from calitown_players where id = p_id for update;
  if p_house is not null then
    p_house := p_house - 'apt54' - 'up54';
    if exists (select 1 from living51.profile where owner = p_id and stairs) then
      p_house := p_house || '{"up54":true}'::jsonb
        || case when coalesce(p_house->>'style', '') in ('two','apt','2층 집','별빛 아파트') then '{}'::jsonb else '{"style":"two"}'::jsonb end;
    end if;
    perform pg_advisory_xact_lock(hashtext(p_house->>'lot'));
    if not ct_lot_free(p_id, p_house->>'lot') then raise exception 'lot_taken'; end if;
  end if;
  update calitown_players set house = p_house, updated_at = now() where id = p_id returning * into r;
  return ct_state(r);
end $$;

create or replace function public.ct_flat54(p_id text, p_secret text, p_op text, p_lot text, p_zone text, p_floor integer default null,
  p_name text default null, p_wall text default null, p_roof text default null) returns jsonb
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players; o jsonb; n int; h jsonb; nm text;
begin
  r := public.ct_row(p_id, p_secret);
  if p_op is null or p_op not in ('build', 'join') or coalesce(p_lot, '') !~ '^([0-9]{1,3}-[0-9]{1,3}:)?h[0-9]{1,2}$' or coalesce(p_zone, '') !~ '^[0-9]{1,3}-[0-9]{1,3}$' then raise exception 'bad_request'; end if;
  select * into r from public.calitown_players where id = p_id for update;
  perform pg_advisory_xact_lock(hashtext(p_lot));
  if r.house->>'lot' = p_lot and r.house ? 'apt54' then raise exception 'lived54'; end if;
  select count(*) into n from public.calitown_players where id <> p_id and (house->>'lot' = p_lot or shop->>'lot' = p_lot);
  if p_op = 'build' then
    if n > 0 then raise exception 'lot_taken'; end if;
    nm := btrim(regexp_replace(coalesce(p_name, ''), '[[:cntrl:]<>]', '', 'g'));
    if char_length(nm) not between 1 and 10 then raise exception 'bad_name54'; end if;
    if coalesce(p_wall, '') !~ '^#[0-9a-fA-F]{6}$' or coalesce(p_roof, '') !~ '^#[0-9a-fA-F]{6}$' then raise exception 'bad_color'; end if;
    h := jsonb_build_object('wall', p_wall, 'roof', p_roof, 'apt54', jsonb_build_object('n', nm, 'f', 1, 'by', p_id));
  else
    select house into o from public.calitown_players where id <> p_id and house->>'lot' = p_lot and house ? 'apt54' limit 1;
    if o is null then raise exception 'no_flat54'; end if;
    if n >= 4 then raise exception 'full54'; end if;
    if p_floor is null or p_floor not between 1 and 4 then raise exception 'bad_request'; end if;
    if exists (select 1 from public.calitown_players where id <> p_id and house->>'lot' = p_lot and (house->'apt54'->>'f')::int = p_floor) then raise exception 'taken54'; end if;
    h := jsonb_build_object('wall', o->'wall', 'roof', o->'roof', 'apt54', (o->'apt54') || jsonb_build_object('f', p_floor));
  end if;
  h := h || jsonb_build_object('lot', p_lot, 'zone', p_zone, 'style', 'apt');
  if exists (select 1 from living51.profile where owner = p_id and stairs) then h := h || '{"up54":true}'::jsonb; end if;
  update public.calitown_players set house = h, updated_at = now() where id = p_id returning * into r;
  return public.ct_state(r);
end $$;
revoke all on function public.ct_flat54(text, text, text, text, text, integer, text, text, text) from public;
grant execute on function public.ct_flat54(text, text, text, text, text, integer, text, text, text) to anon, authenticated;
