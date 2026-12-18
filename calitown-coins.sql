-- 캘리타운 오락실 코인 (calitown.sql을 이미 돌렸으면 이것만 한 번 더 Run)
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
