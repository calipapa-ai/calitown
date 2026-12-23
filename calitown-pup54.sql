-- 5.4 구름 강아지. 동물 가격표에 한 줄, 가구 목록에 7줄만 더한다. index.html 의 PETS, catalog51 과 값이 같아야 한다. 두 번 실행해도 괜찮다.
create or replace function public.ct_pet_price(p_kind text) returns integer language sql immutable as $function$
  select case p_kind when 'hamster' then 500 when 'chick' then 800 when 'turtle' then 1200 when 'rabbit' then 2000
    when 'parrot' then 3000 when 'cat' then 4000 when 'cloudpup' then 1500 when 'dog' then 5000 when 'fox' then 7000 when 'penguin' then 10000 end
$function$;
insert into living51.catalog (k, w, d, price, rug) values
  ('pupdoll', 1, 1, 60, false),
  ('pupsofa', 3, 2, 190, false),
  ('puppost', 2, 1, 50, false),
  ('pupflag', 1, 1, 45, false),
  ('puplamp', 1, 1, 85, false),
  ('pupjuice', 1, 1, 70, false),
  ('puprug', 4, 3, 65, true)
on conflict (k) do nothing;
