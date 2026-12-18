-- 캘리타운 애완동물 2 (여러 마리 데리고 다니기, 집에 있는 애완동물 보이기)
create or replace function ct_town() returns jsonb
language sql security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'name', name, 'house', house, 'shop', shop,
    'pets', (select coalesce(jsonb_agg(jsonb_build_object('k', e->>'k', 'c', e->>'c', 'n', e->>'n', 'out', coalesce((e->>'out')::boolean, false))), '[]'::jsonb)
             from jsonb_array_elements(pets) e))), '[]'::jsonb)
  from calitown_players where house is not null or shop is not null
$$;

create or replace function ct_pet_buy(p_id text, p_secret text, p_kind text, p_color text, p_name text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players; price int := ct_pet_price(p_kind);
begin
  r := ct_row(p_id, p_secret);
  if price is null then raise exception 'bad_kind'; end if;
  if p_color !~ '^#[0-9a-fA-F]{6}$' then raise exception 'bad_color'; end if;
  if r.coins < price then raise exception 'no_coins'; end if;
  if jsonb_array_length(r.pets) >= 10 then raise exception 'too_many_pets'; end if;
  update calitown_players set coins = coins - price, updated_at = now(),
    pets = pets || jsonb_build_array(jsonb_build_object('u', ct_uid(), 'k', p_kind, 'c', p_color, 'n', left(coalesce(p_name, ''), 10),
        'full', 90, 'joy', 90, 't', floor(extract(epoch from now())), 'out', true))
  where id = p_id returning * into r;
  return ct_state(r);
end $$;

create or replace function ct_pet_care(p_id text, p_secret text, p_u text, p_act text, p_name text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players; e jsonb; acc jsonb := '[]'::jsonb; nw float8 := extract(epoch from now());
  hrs float8; f float8; j float8; hit boolean := false;
begin
  r := ct_row(p_id, p_secret);
  if p_act not in ('feed', 'play', 'rename', 'out', 'home') then raise exception 'bad_act'; end if;
  if p_act = 'feed' and r.coins < 10 then raise exception 'no_coins'; end if;
  for e in select * from jsonb_array_elements(r.pets) loop
    if e->>'u' = p_u then
      hit := true;
      hrs := greatest(0, (nw - coalesce((e->>'t')::float8, nw)) / 3600);
      f := greatest(0, coalesce((e->>'full')::float8, 50) - hrs * 4);
      j := greatest(0, coalesce((e->>'joy')::float8, 50) - hrs * 3);
      if p_act = 'feed' then f := 100; j := least(100, j + 5);
      elsif p_act = 'play' then j := least(100, j + 30); f := greatest(0, f - 3); end if;
      e := e || jsonb_build_object('full', round(f), 'joy', round(j), 't', floor(nw));
      if p_act = 'rename' then e := e || jsonb_build_object('n', left(coalesce(p_name, ''), 10)); end if;
      if p_act = 'out' then e := e || '{"out":true}'::jsonb; end if;
      if p_act = 'home' then e := e || '{"out":false}'::jsonb; end if;
    end if;
    acc := acc || jsonb_build_array(e);
  end loop;
  if not hit then raise exception 'no_pet'; end if;
  update calitown_players set pets = acc, updated_at = now(),
    coins = coins - case when p_act = 'feed' then 10 else 0 end
  where id = p_id returning * into r;
  return ct_state(r);
end $$;
