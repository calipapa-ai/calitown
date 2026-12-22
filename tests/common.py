"""테스트 공통: 로컬 서버 주소, 플레이어 만들기, 브라우저 옵션."""
import json
BASE = 'http://127.0.0.1:8771/tests/out/'
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist",
        "--enable-precise-memory-info", "--js-flags=--expose-gc"]
NOISE = ('agent-proxy', 'open-meteo')

def player(pid, name, zone='0-1', **look):
    base = {"id": pid, "secret": "s" * 20, "name": name, "homeZone": zone, "hair": "short", "hairC": "#6b3e22",
            "skin": "#ffe0c8", "top": "#2f7cf6", "bot": "#1d3f8f", "hat": "none"}
    base.update(look)
    return base

def init_script(players):
    """?u=A 처럼 주소에 붙인 이름으로 그 탭의 캐릭터를 정한다."""
    return ("const P=%s;const k=new URLSearchParams(location.search).get('u');"
            "if(k&&P[k])localStorage.setItem('calitown:me',JSON.stringify(P[k]))") % json.dumps(players, ensure_ascii=False)

async def open_game(ctx, key, errors, page='test.html'):
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(f'{key}: {str(e)[:300]}'))
    await pg.goto(BASE + page + '?u=' + key, wait_until='commit', timeout=200000)
    await pg.wait_for_function('()=>window.__t', timeout=200000)
    return pg
