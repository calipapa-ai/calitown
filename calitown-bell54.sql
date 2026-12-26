-- 5.4 누가 들어오면 텔레그램으로 알림. 새 표 하나와 함수 하나만 더한다. 두 번 실행해도 괜찮다.
-- 봇 열쇠와 받을 사람 번호는 이 파일에 적지 않는다. Supabase Vault 에 telegram_bot54, telegram_chat54 라는 이름으로 넣는다. 없으면 조용히 아무것도 안 보낸다.
-- 들어온 사람의 닉네임이 텔레그램으로 나간다. 다른 정보는 안 보낸다. 알림을 울리지 않을 사람은 living51.bell54 의 mute 를 true 로 한다.
create extension if not exists pg_net with schema extensions;
create table if not exists living51.bell54 (owner text primary key, seen timestamptz not null default now(), mute boolean not null default false);
alter table living51.bell54 add column if not exists rung timestamptz;
alter table living51.bell54 enable row level security;

-- 게임이 들어올 때와 노는 동안 20분마다 부른다. 한 시간 넘게 안 보이던 사람이 오면 울린다. 전체로는 1분에 다섯 번까지만 울린다.
create or replace function public.ct_bell54(p_id text, p_secret text) returns void
language plpgsql security definer set search_path = pg_catalog, public, pg_temp as $$
declare r public.calitown_players; old living51.bell54; bot text; chat text;
begin
  r := public.ct_row(p_id, p_secret);
  perform pg_advisory_xact_lock(hashtext('bell54'));
  select * into old from living51.bell54 where owner = p_id;
  insert into living51.bell54(owner) values (p_id) on conflict (owner) do update set seen = now();
  if old.mute or old.seen > now() - interval '1 hour' then return; end if;
  if (select count(*) from living51.bell54 where rung > now() - interval '1 minute') >= 5 then return; end if;
  begin
    select decrypted_secret into bot from vault.decrypted_secrets where name = 'telegram_bot54';
    select decrypted_secret into chat from vault.decrypted_secrets where name = 'telegram_chat54';
    if coalesce(bot, '') = '' or coalesce(chat, '') = '' then return; end if;
    update living51.bell54 set rung = now() where owner = p_id;
    perform net.http_post(url := 'https://api.telegram.org/bot' || trim(bot) || '/sendMessage', body := jsonb_build_object('chat_id', trim(chat), 'text', left(coalesce(nullif(trim(r.name), ''), '친구'), 20) || ' 님이 캘리타운에 들어왔어!'), timeout_milliseconds := 5000);
  exception when others then null; -- 알림이 안 되더라도 게임은 그대로 된다.
  end;
end $$;
revoke all on function public.ct_bell54(text, text) from public;
grant execute on function public.ct_bell54(text, text) to anon, authenticated;
