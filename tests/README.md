# 자동 시험

## 준비 (한 번만)
```
pip install playwright
python -m playwright install chromium
```

## 돌리는 법 (저장소 맨 위 폴더에서)
```
python tests/build.py                 # index.html -> tests/out/test.html (가짜 Supabase 넣음)
python -m http.server 8771 &          # 로컬 서버
cd tests
python smoke.py                       # 혼자 접속, 버스 왕복, 에러 0
python multi.py                       # 3명: 위치 오차, presence 횟수, 어디서든 채팅
python share.py                       # 다른 동네에 친구가 많을 때 전체 전송량이 한도 안인지
python games.py ball 4               # 놀이 신호까지 합친 전송량 (ball volley race tail, 인원)
python race.py                        # 친구 달리기: 참가한 친구의 점프와 번개를 방장이 인정하는지
python volley.py                      # 배구: 참가한 기기에서 공이 튀는 정도 (신호를 일부러 불규칙하게 늦춤)
python stress.py                      # 가짜 친구 15명 + 들락날락, 메모리 누수 확인
```
스크린샷과 결과는 tests/out/ 에 생겨 (git에는 안 올라가).

## 주의
- 진짜 Supabase에는 연결하지 않아. 서버 함수(SQL)를 바꿨다면 Supabase MCP로 begin...rollback 안에서 따로 시험해.
- 그래픽 카드 없이 소프트웨어로 그려서 초당 프레임은 실제 폰보다 훨씬 낮아. 숫자보다 "에러가 없는지, 값이 계속 늘지 않는지"를 봐.
- 게임 코드가 바뀌어서 build.py 가 HOOK 을 못 찾으면 HOOK 을 최신 index.html 의 한 줄로 바꿔.
