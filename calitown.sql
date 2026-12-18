-- 캘리타운 저장소 (수파베이스 SQL Editor에 통째로 붙여 넣고 Run 한 번)
-- 집, 가게, 가방, 코인을 모두가 같이 보게 저장한다.

create table if not exists calitown_players (
  id text primary key,
  secret text not null,
  name text not null default '',
  look jsonb not null default '{}'::jsonb,
  coins int not null default 1000,
  bag jsonb not null default '[]'::jsonb,
  house jsonb,
  shop jsonb,
  updated_at timestamptz not null default now()
);
alter table calitown_players enable row level security;
-- 정책이 없으니 표에 직접은 아무도 못 쓴다. 아래 함수로만 읽고 쓴다.

create or replace function ct_uid() returns text language sql as $$
  select substr(md5(random()::text || clock_timestamp()::text), 1, 12)
$$;

create or replace function ct_row(p_id text, p_secret text) returns calitown_players
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  select * into r from calitown_players where id = p_id and secret = p_secret;
  if r.id is null then raise exception 'bad_secret'; end if;
  return r;
end $$;

create or replace function ct_state(r calitown_players) returns jsonb language sql as $$
  select jsonb_build_object('coins', r.coins, 'bag', r.bag, 'house', r.house, 'shop', r.shop)
$$;

create or replace function ct_join(p_id text, p_secret text, p_name text, p_look jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  if length(p_id) < 6 or length(p_id) > 40 or length(p_secret) < 10 then raise exception 'bad_id'; end if;
  insert into calitown_players(id, secret, name, look)
  values (p_id, p_secret, left(p_name, 10), coalesce(p_look, '{}'::jsonb))
  on conflict (id) do update set name = left(p_name, 10), look = coalesce(p_look, '{}'::jsonb), updated_at = now()
  where calitown_players.secret = p_secret;
  r := ct_row(p_id, p_secret);
  return ct_state(r);
end $$;

create or replace function ct_me(p_id text, p_secret text) returns jsonb
language plpgsql security definer set search_path = public as $$
begin return ct_state(ct_row(p_id, p_secret)); end $$;

create or replace function ct_town() returns jsonb
language sql security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'name', name, 'house', house, 'shop', shop)), '[]'::jsonb)
  from calitown_players where house is not null or shop is not null
$$;

create or replace function ct_lot_free(p_id text, p_lot text) returns boolean
language sql security definer set search_path = public as $$
  select not exists (select 1 from calitown_players
    where id <> p_id and (house->>'lot' = p_lot or shop->>'lot' = p_lot))
$$;

create or replace function ct_house(p_id text, p_secret text, p_house jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  r := ct_row(p_id, p_secret);
  if p_house is not null and not ct_lot_free(p_id, p_house->>'lot') then raise exception 'lot_taken'; end if;
  update calitown_players set house = p_house, updated_at = now() where id = p_id returning * into r;
  return ct_state(r);
end $$;

create or replace function ct_shop(p_id text, p_secret text, p_shop jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  r := ct_row(p_id, p_secret);
  if p_shop is not null and not ct_lot_free(p_id, p_shop->>'lot') then raise exception 'lot_taken'; end if;
  if p_shop is not null and jsonb_array_length(coalesce(p_shop->'items', '[]'::jsonb)) > 40 then raise exception 'too_many'; end if;
  update calitown_players set shop = p_shop, updated_at = now() where id = p_id returning * into r;
  return ct_state(r);
end $$;

create or replace function ct_wear(p_id text, p_secret text, p_look jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  r := ct_row(p_id, p_secret);
  update calitown_players set look = p_look, updated_at = now() where id = p_id returning * into r;
  return ct_state(r);
end $$;

-- 캘리랩에서 가져온 쿠폰 넣기
create or replace function ct_bag_add(p_id text, p_secret text, p_items jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players; it jsonb; add jsonb := '[]'::jsonb;
begin
  r := ct_row(p_id, p_secret);
  for it in select * from jsonb_array_elements(coalesce(p_items, '[]'::jsonb)) loop
    if it->>'k' = 'coupon' then
      add := add || jsonb_build_array(jsonb_build_object('u', ct_uid(), 'k', 'coupon',
        'id', left(it->>'id', 30), 'g', left(it->>'g', 20), 'label', left(it->>'label', 40)));
    end if;
  end loop;
  if jsonb_array_length(r.bag || add) > 200 then raise exception 'bag_full'; end if;
  update calitown_players set bag = bag || add, updated_at = now() where id = p_id returning * into r;
  return ct_state(r);
end $$;

-- 가방에서 꺼내기 (캘리랩으로 보낼 때). 꺼낸 물건을 돌려준다.
create or replace function ct_bag_take(p_id text, p_secret text, p_us jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players; taken jsonb; keep jsonb; sh jsonb;
begin
  r := ct_row(p_id, p_secret);
  select coalesce(jsonb_agg(e), '[]'::jsonb) into taken from jsonb_array_elements(r.bag) e where p_us ? (e->>'u');
  select coalesce(jsonb_agg(e), '[]'::jsonb) into keep from jsonb_array_elements(r.bag) e where not (p_us ? (e->>'u'));
  sh := r.shop;
  if sh is not null and sh->>'type' = 'coupon' then
    sh := jsonb_set(sh, '{items}', (select coalesce(jsonb_agg(e), '[]'::jsonb)
      from jsonb_array_elements(coalesce(sh->'items', '[]'::jsonb)) e where not (p_us ? (e->>'u'))));
  end if;
  update calitown_players set bag = keep, shop = sh, updated_at = now() where id = p_id returning * into r;
  return jsonb_build_object('state', ct_state(r), 'taken', taken);
end $$;

-- 남의 가게에서 사기
create or replace function ct_buy(p_id text, p_secret text, p_seller text, p_u text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare b calitown_players; s calitown_players; it jsonb; price int; got jsonb; c jsonb;
begin
  b := ct_row(p_id, p_secret);
  if p_seller = p_id then raise exception 'own_shop'; end if;
  select * into s from calitown_players where id = p_seller for update;
  if s.id is null or s.shop is null then raise exception 'no_shop'; end if;
  select e into it from jsonb_array_elements(coalesce(s.shop->'items', '[]'::jsonb)) e where e->>'u' = p_u limit 1;
  if it is null then raise exception 'sold_out'; end if;
  price := greatest(0, least(1000000, coalesce((it->>'price')::int, 0)));
  select * into b from calitown_players where id = p_id for update;
  if b.coins < price then raise exception 'no_coins'; end if;
  if jsonb_array_length(b.bag) >= 200 then raise exception 'bag_full'; end if;

  if s.shop->>'type' = 'coupon' then
    select e into c from jsonb_array_elements(s.bag) e where e->>'u' = p_u limit 1;
    if c is null then raise exception 'sold_out'; end if;
    got := jsonb_build_object('u', ct_uid(), 'k', 'coupon', 'id', c->>'id', 'g', c->>'g', 'label', c->>'label');
    update calitown_players set
      bag = (select coalesce(jsonb_agg(e), '[]'::jsonb) from jsonb_array_elements(s.bag) e where e->>'u' <> p_u),
      shop = jsonb_set(s.shop, '{items}', (select coalesce(jsonb_agg(e), '[]'::jsonb)
        from jsonb_array_elements(s.shop->'items') e where e->>'u' <> p_u)),
      coins = coins + price, updated_at = now()
    where id = p_seller;
  elsif s.shop->>'type' = 'cloth' then
    got := jsonb_build_object('u', ct_uid(), 'k', 'cloth', 'name', it->>'name', 'px', it->>'px', 'from', s.shop->>'name');
    update calitown_players set coins = coins + price, updated_at = now() where id = p_seller;
  else
    got := jsonb_build_object('u', ct_uid(), 'k', 'game', 'g', it->>'g',
      'n', greatest(1, least(100000, coalesce((it->>'n')::int, 1))), 'from', s.shop->>'name');
    update calitown_players set coins = coins + price, updated_at = now() where id = p_seller;
  end if;

  update calitown_players set coins = coins - price, bag = bag || jsonb_build_array(got), updated_at = now()
  where id = p_id returning * into b;
  return ct_state(b);
end $$;

revoke all on calitown_players from anon, authenticated;
grant execute on function ct_join(text,text,text,jsonb), ct_me(text,text), ct_town(), ct_house(text,text,jsonb),
  ct_shop(text,text,jsonb), ct_wear(text,text,jsonb), ct_bag_add(text,text,jsonb), ct_bag_take(text,text,jsonb),
  ct_buy(text,text,text,text) to anon, authenticated;

-- 오락실 코인
alter table calitown_players add column if not exists earned_at timestamptz;

create or replace function ct_earn(p_id text, p_secret text, p_n int) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r calitown_players;
begin
  r := ct_row(p_id, p_secret);
  if p_n < 1 or p_n > 30 then raise exception 'bad_amount'; end if;
  if r.earned_at is not null and r.earned_at > now() - interval '3 seconds' then raise exception 'too_fast'; end if;
  update calitown_players set coins = coins + p_n, earned_at = now(), updated_at = now() where id = p_id returning * into r;
  return ct_state(r);
end $$;

grant execute on function ct_earn(text,text,int) to anon, authenticated;

-- 애완동물
alter table calitown_players add column if not exists pets jsonb not null default '[]'::jsonb;

create or replace function ct_state(r calitown_players) returns jsonb language sql as $$
  select jsonb_build_object('coins', r.coins, 'bag', r.bag, 'house', r.house, 'shop', r.shop, 'pets', r.pets)
$$;

create or replace function ct_pet_price(p_kind text) returns int language sql immutable as $$
  select case p_kind when 'hamster' then 500 when 'chick' then 800 when 'turtle' then 1200 when 'rabbit' then 2000
    when 'parrot' then 3000 when 'cat' then 4000 when 'dog' then 5000 when 'fox' then 7000 when 'penguin' then 10000 end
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
    pets = (select coalesce(jsonb_agg(e || '{"out":false}'::jsonb), '[]'::jsonb) from jsonb_array_elements(r.pets) e)
      || jsonb_build_array(jsonb_build_object('u', ct_uid(), 'k', p_kind, 'c', p_color, 'n', left(coalesce(p_name, ''), 10),
        'full', 90, 'joy', 90, 't', floor(extract(epoch from now())), 'out', true))
  where id = p_id returning * into r;
  return ct_state(r);
end $$;

-- 밥 주기(10코인), 놀아 주기, 이름 바꾸기, 데리고 다니기, 집에 두기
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
    elsif p_act = 'out' then
      e := e || '{"out":false}'::jsonb;
    end if;
    acc := acc || jsonb_build_array(e);
  end loop;
  if not hit then raise exception 'no_pet'; end if;
  update calitown_players set pets = acc, updated_at = now(),
    coins = coins - case when p_act = 'feed' then 10 else 0 end
  where id = p_id returning * into r;
  return ct_state(r);
end $$;

grant execute on function ct_pet_buy(text,text,text,text,text), ct_pet_care(text,text,text,text,text) to anon, authenticated;

-- 애완동물 2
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
