# 캘리타운 (calitown.art)

두근두근타운·동물의 숲 같은 3D 온라인 마을. 초등학생 아이와 친구들이 같이 놀고, 아빠(빠비)가 같이 만든다.
캐릭터를 만들고, 집을 짓고, 가게를 차리고, 버스를 타고 다른 동네에 놀러 가고, 채팅하고, 술래잡기·숨바꼭질·퀴즈를 한다.
캘리랩(calilab.art, 별도 저장소 calipapa-ai/calilab)과 코인·아이템이 연동된다.

## 말투와 보고
- 빠비에게는 한국어 반말로, 짧고 쉽게. 무엇을 바꿨고 어떻게 확인했는지, 확인 못 한 건 뭔지.
- 게임 화면 문구는 아이들이 읽는다. 쉬운 말로.

## 꼭 지킬 것
- **게임 화면에 이모지 금지.** 아이콘·캐릭터·배경은 SVG나 3D로 직접 그린다. (네트워크로 주고받는 옛 스티커 문자열 gifts37 은 호환 때문에 그대로 두고, 화면에는 그림으로 바꿔 보여 준다.)
- **사용자 데이터 보존.** 집·가게 lot id(h1~h40, s1~s12, "0-2:s1" 형식), zone 문자열("도시번호-동번호"), 소유주, 코인은 절대 바꾸거나 지우지 않는다. 동 이름은 DONGS 표시용일 뿐 zone 값은 그대로.
- **Supabase 구조 변경은 SQL 파일로.** supabase/migrations/ 에 다음 번호 파일을 만들고, 적용 전에 begin...rollback(또는 do 블록 안 raise)으로 시험한다. supabase/legacy/ 의 옛 SQL은 다시 실행 금지.
- **실시간 한도.** docs/NETWORK.md 를 따른다. presence는 track(), 위치는 sendMove() 만 쓴다. ch.track()/send('mv') 직접 호출 금지.
- **기존 기능을 지우지 않는다.** 바꾸면 tests/ 로 회귀 확인.
- **모바일 우선.** 큰 모델은 게임이 뜬 뒤 비동기 로딩 + LOD. 실패하면 코드 모델 유지. GLB·음악을 바꾸면 ?v= 숫자를 올린다.
- **새 코드 이름 뒤에 버전 번호**를 붙인다(예: 5.3 작업이면 something53). 기존 이름(…37, …38, …44, …52)은 그대로.
- Three.js r128 고정(로컬 three.min.js). ACES 톤 매핑 쓰지 않음(화면이 회색으로 뜸).

## 구조
- index.html: 게임 전체(HTML+CSS+JS 한 파일, 약 700KB). 브라우저에서 바로 실행.
- assets/: GLB 모델, GLTFLoader.js, meshopt_decoder.js
- games/: 오락실 미니게임 4종(부모 창에 postMessage {calitown:'coin',n})
- winter-bgm.mp3, three.min.js, CNAME(calitown.art)
- supabase/migrations/0001_snapshot_2026-12-22.sql: 현재 운영 DB 구조 전체. 공개 저장소라 아직 올리지 않았고 빠비가 따로 보관 중.
- docs/: HISTORY(버전 기록), NETWORK(실시간 한도), HANDOFF-GPT(ChatGPT와 역할 나누기), FIRST_TASKS
- tests/: 가짜 Supabase로 여러 명 접속 시험(README 참고)

## 서버 (Supabase)
- 프로젝트 cpxyozkhijzlaukbybrz (Free 요금제). 같은 프로젝트에 캘리랩 테이블도 있으니 건드리지 않는다.
- 클라이언트 키는 publishable key(index.html 안). 모든 쓰기는 security definer 함수(ct_*)로만. 표는 RLS 켜고 정책 없음.
- 플레이어 인증: localStorage 'calitown:me' 의 id + secret 을 함수마다 넘김(ct_row/ct_me 로 확인).
- 실시간 채널: 'calitown:plaza:v1'(기본 동네 0-1) 또는 'calitown:plaza:'+zone, 'calitown:build:v2', 'calitown:directory:v30'(전체 친구 목록, 위치·이름·장소만).

## 작업 순서
1. `git pull` 후 dev 브랜치에서 작업 (main = 실제 사이트, GitHub Pages)
2. 계획 → 수정 → `python tests/build.py` 후 smoke/multi(/stress) 시험 → 스크린샷 확인
3. 커밋 메시지는 한국어로 무엇을 왜 바꿨는지. dev 에 push → 빠비가 폰으로 확인 → main 에 합치기
4. 큰 변경은 docs/HISTORY.md 에 한 줄 추가

## ChatGPT와 함께
ChatGPT가 그래픽·캐릭터·음악을, Claude Code가 멀티플레이·시스템·서버·최적화를 맡는다. 결과물 합치는 법은 docs/HANDOFF-GPT.md.
