"""테스트 공통: 로컬 서버 주소, 플레이어 만들기, 브라우저 옵션."""
import json
BASE = 'http://127.0.0.1:8771/tests/out/'
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist",
        "--enable-precise-memory-info", "--js-flags=--expose-gc"]
NOISE = ('agent-proxy', 'open-meteo')

# 창 두 개를 띄우면 느린 컴퓨터에서는 그리느라 화면이 굳어 시간이 넘는다. 규칙과 신호만 볼 때는 그리기를 끈다.
NODRAW = ("for(const C of [WebGL2RenderingContext,WebGLRenderingContext])for(const f of ['drawElements','drawArrays','drawElementsInstanced',"
          "'drawArraysInstanced'])if(C.prototype[f])C.prototype[f]=()=>{};")

def player(pid, name, zone='0-1', **look):
    base = {"id": pid, "secret": "s" * 20, "name": name, "homeZone": zone, "hair": "short", "hairC": "#6b3e22",
            "skin": "#ffe0c8", "top": "#2f7cf6", "bot": "#1d3f8f", "hat": "none"}
    base.update(look)
    return base

def init_script(players):
    """?u=A 처럼 주소에 붙인 이름으로 그 탭의 캐릭터를 정한다."""
    # 첫 화면의 소개 영상은 enter.py 에서만 본다. 다른 테스트에서는 이미 본 것으로 한다.
    return ("sessionStorage.setItem('ct.enter54','1');const P=%s;const k=new URLSearchParams(location.search).get('u');"
            "if(k&&P[k])localStorage.setItem('calitown:me',JSON.stringify(P[k]))") % json.dumps(players, ensure_ascii=False)

async def open_game(ctx, key, errors, page='test.html'):
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: errors.append(f'{key}: {str(e)[:300]}'))
    await pg.goto(BASE + page + '?u=' + key, wait_until='commit', timeout=60000)
    await pg.wait_for_function('()=>window.__t', timeout=60000)
    return pg
