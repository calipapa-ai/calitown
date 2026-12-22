# Claude Code 첫 작업 목록

1. 저장소 정리 (이 시작 세트 넣기)
   - CLAUDE.md, docs/, tests/, supabase/ 추가, .gitignore 추가
   - 맨 위 calitown.sql, calitown-coins.sql, calitown-pets.sql 를 supabase/legacy/ 로 `git mv`
   - README.md 에 "개발 문서는 CLAUDE.md, docs/" 한 줄
   - dev 브랜치 만들기
2. 자동 시험 기준 만들기: tests/README.md 대로 smoke, multi, stress 실행. 결과를 docs/TEST-BASELINE.md 에 기록.
3. 실시간 한도를 프로젝트 전체 기준으로: docs/NETWORK.md "할 일". moveGap52 에 전체 접속자 수를 반영(새 이름은 53).
4. 미리보기 주소: dev 브랜치를 Netlify 또는 Cloudflare Pages에 연결(빠비가 계정 연결 필요). calitown.art(main, GitHub Pages)는 그대로.
5. (선택) 같은 Supabase 프로젝트를 쓰는 캘리랩 테이블(calilab_accounts, catsville, meowland_saves, players, dolf_orders)도 스냅샷이 필요한지 빠비에게 물어보기.
