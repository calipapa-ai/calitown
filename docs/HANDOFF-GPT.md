# ChatGPT와 나눠 하기

## 역할
- ChatGPT: 그래픽, 캐릭터 모델링, 자연환경, 음악, GLB 모델
- Claude Code: 멀티플레이 안정성, 게임 시스템, 서버(SQL), 코드 최적화, 자동 시험, 배포

## ChatGPT 결과물을 받을 때
1. `gpt/YYYY-MM-DD` 브랜치를 만들고 받은 파일을 그대로 넣어 커밋.
2. Claude Code가 main(또는 dev)과 비교해서, 서로 덮어쓴 부분(특히 presence52/moveGap52, busRide37, read44 캐시)이 없는지 확인 후 합침.
3. 같이 온 SQL은 supabase/migrations/ 에 다음 번호로 넣고, Supabase MCP로 적용 전에 begin...rollback 시험.
4. tests/ 시험을 돌리고 통과하면 dev 로.

## ChatGPT에게 계속 전할 규칙
- 화면에 이모지 금지(직접 그린 SVG/3D).
- Supabase 구조를 바꾸면 SQL 파일로 같이 줄 것. 옛날 SQL(supabase/legacy) 재실행 금지.
- 집·가게 lot id(h1~h40, s1~s12, "0-2:s1" 형식)와 사용자 데이터 보존.
- presence는 track(), 위치는 sendMove() 만 사용.
- GLB/음악을 바꾸면 ?v= 숫자를 올릴 것(5.2부터는 깜빡해도 6시간 안에 갱신되지만 원칙은 올리기).
- 새 코드 이름 뒤에는 버전 번호(53, 54 …)를 붙임.

## 4.4 때 ChatGPT가 남긴 주요 구조
- 화질 7단계(자동/절약/보통/고화질/울트라/울트라+/울트라 MAX), level38, gfx38
- 모델: town-high.glb, town-normal.glb(v=42), atelier44.glb(v=1), 로더 assets/GLTFLoader.js, meshopt_decoder.js
- 지형: groundY38(x,z), 강·다리 충돌, 터널 roadEnd44=115 portal44=109.8
- 버스: 주기 120초, 정차 30초, stopX=12 stopZ=18 roadZ=22.5, roadBus44(t)
- 캐시: Cache Storage 'calitown-media-44', read44(url, decode)
