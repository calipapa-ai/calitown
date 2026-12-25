"""index.html 로 테스트용 페이지를 만든다.

- 진짜 Supabase 스크립트(CDN) 대신 tests/mock-supabase.js 를 넣고
- 게임 내부 값을 window.__t 로 꺼내는 한 줄을 HOOK 위치 앞에 넣는다.

사용: python tests/build.py            -> tests/out/test.html
게임 코드가 바뀌어 HOOK 문자열이 없어지면 에러를 내니, 그때는 HOOK 을 최신 코드의 한 줄로 바꿔.
"""
import re, pathlib, sys, shutil
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'tests' / 'out'
HOOK = "snowPark30(S,-116,-3);"
EXPOSE = ("window.wearUpdate=()=>wearUpdate();window.__t={person,okLook,"
          "setCam:(a,d)=>{camA=a;camD=d;photo=false},"
          "ride:(z)=>ride(z,null,false,undefined,true),"
          "atlas30,network30,get sport45(){return sport45},"
          "get share53(){return typeof share53==='undefined'?null:share53},moveGap52,NET52,get zone(){return zone},me,people,busRide37,cam,R,S,"
          "get level(){return level38},"
          "get play38(){return play38},get treasure54(){return typeof treasure54==='undefined'?null:treasure54},land:(p,x,z)=>collide(p,x,z),enterRoom,exitRoom,get radius(){return radius38},petModel,PETS,get model51(){return model51},get catalog51(){return catalog51},get living51(){return living51},get room(){return inRoom},talkMain,DRESS54,get closet54(){return closet54},get RIDES54(){return typeof RIDES54==='undefined'?[]:RIDES54},get ride54(){return ride54},get nav54(){return typeof nav54==='undefined'?null:nav54},LOTS,get park54(){return typeof park54==='undefined'?null:park54},get my(){return my},get work54(){return typeof work54==='undefined'?null:work54},get signal54(){return typeof signal54==='undefined'?null:signal54}};")

def main(src='index.html', name='test.html'):
    s = (ROOT / src).read_text(encoding='utf-8')
    mock = (ROOT / 'tests' / 'mock-supabase.js').read_text(encoding='utf-8')
    s, n = re.subn(r'<script src="https://cdn\.jsdelivr\.net[^<]*</script>', lambda m: '<script>\n' + mock + '\n</script>', s)
    if n != 1:
        sys.exit(f'Supabase CDN 스크립트를 {n}개 찾았어 (1개여야 해)')
    if HOOK not in s:
        sys.exit('HOOK 문자열을 못 찾았어. tests/build.py 의 HOOK 을 index.html 의 다른 한 줄로 바꿔 줘')
    s = s.replace(HOOK, EXPOSE + HOOK, 1)
    # tests/out/ 에서 열어도 three.min.js, assets/, games/ 를 저장소 맨 위에서 찾게
    s = re.sub(r'<head([^>]*)>', lambda m: m.group(0) + '<base href="../../">', s, count=1)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(s, encoding='utf-8')
    shutil.copy(ROOT / 'tests' / 'driver.html', OUT / 'driver.html')
    print('wrote', OUT / name)

if __name__ == '__main__':
    main(*sys.argv[1:])
