# 캘리타운 버전 기록

| 버전 | 누가 | 주요 내용 |
|---|---|---|
| 초기 | Claude | 3D 광장, 사람 캐릭터, 집 짓기, 슈투름바그너 할아버지, 가게(옷·쿠폰·캘리랩 게임 상점), 실제 한국 시간·계절·날씨 |
| 초기 | Claude | 집·가게 안 들어가기, 오락실(미니게임 4종으로 코인), 캡틴 미아 펫샵, 펫 데리고 다니기 |
| 초기 | Claude | Supabase 연결(calitown_players, ct_* 함수), 저장소 연결 버그 수정 |
| 3.0 | ChatGPT | 블렌더 샘플 데모(CaliTown-Map30.html, 15MB, 독립 실행) |
| Map30 | ChatGPT+Claude | 친구 목록(calitown:directory:v30), 미니맵, 눈꽃공원, 낮/밤 밝기와 창문 불빛(winGlow) |
| - | Claude | 어디서든 채팅, 친구한테 가기, 동네 이름(부산 명지1·2동, 남양주 다산, 광명, 용인 등), 첫 시작 명지1동 |
| 3.7 | ChatGPT | 주민 NPC, 벤치 앉기, 기념사진, 선물 스티커, 메시지(ct_mail31), 별쌤 퀴즈, 놀이시간 약속 |
| 3.7+ | Claude | 스티커·버스 아이콘을 직접 그린 SVG로, 마을버스 3D 탑승 장면(busRide37) |
| 3.8 | ChatGPT | 지도 확장(명지 h1~h40, s1~s12), 학교 이전(담장·대문·운동장), GLB 도입, 화질 설정, 술래잡기·얼음땡, 변신 숨바꼭질 |
| 3.9~4.1 | ChatGPT | 빈 땅 울타리·팻말, 원거리 LOD, 울트라/울트라+ 화질, 조명·재질 |
| 4.2 | ChatGPT | 언덕·강·다리, groundY38 지형 높이 |
| 4.3 | ChatGPT | 울트라 MAX, 겨울 BGM 편곡 |
| 4.4 | ChatGPT | 캐릭터 재설계, atelier44.glb, 버스 터널, 미디어 캐시(read44) |
| 5.0~5.1 | ChatGPT | 운동 게임(sport45), 코코 리빙 방 꾸미기·가구 교환(living51, SQL 5.1) |
| 5.2 | Claude | 실시간 한도 지키기(presence52, moveGap52, 예측 이동), 60fps 상한과 쉬는 중 30fps, 터널 카메라, 캐시 재확인·정리 |
| 5.3 | Claude | 크리스마스(선물 달력 xmas53, 눈사람 snow53, 산타·루돌프 모자), 저화질 회색 화면 버그 수정, 밝기·밤 색감·왕트리·먼 산 보완, 실시간 한도를 전체 접속자 기준으로 나눔(share53), 운동 게임·술래잡기 신호도 포함(load53) |
| 5.3 추가 | Claude | 달리기에 허들, 별, 번개 질주(course53, run53), 학교 나무 새 모양(canopy53, fir53, 거리별 단순화), 캐릭터 머릿결과 매끈한 빛(Phong), 손가락과 속눈썹, 벤치 옆 앉기 버튼(sit53), 메뉴를 놀이/이동/설정으로 묶기, 배경음악 새 곡(tools/make-bgm.py, 음원 MuseScore General MIT) |
| 5.3 보완 | Claude | 배구에서 참가한 기기의 공이 튀던 것 완화(flow53), 운동 게임 중 화면 흐림 효과 끄기 |
| 5.3 보완 2 | Claude | 배구·피구에서 참가한 사람의 캐릭터가 신호에 끌려다니던 것 수정(replay53, in53), 상대 캐릭터와 공도 부드럽게(foresee53은 방장과 같은 규칙으로 공을 미리 계산) |
| 소개 영상 | Claude | intro/ : 눌러 가며 보는 소개 영상(게임을 한 장씩 그려 찍은 장면 13개, 낮밤 밀기, 친구 고르기, 장소 고르기, 허들 점프). 게임 파일은 안 바꿈 |
| 소개 영상 2 | Claude | 주인공 캘리, 별쌤 퀴즈 장면, 옷장과 놀이 메뉴에 소개 영상 버튼(film53, filmMenu53), 달리기에서 참가한 사람이 튀던 것 완화(run53), 달리는 동안 점 개수 줄이기(racing53) |
| 첫 화면 영상 | Claude | 들어오면 소개 영상이 먼저 나옴(enter54), 건너뛰기 버튼, 같은 탭에서는 한 번만, 메뉴와 옷장 버튼은 그 자리에서 다시 열기, 보는 동안 마을 그리기와 음악은 쉼 |
| 보물찾기 | Claude | 마을을 걸으며 코인 줍기(하루 30개), 숨은 보물 상자(하루 3개), 방향을 알려 주는 보물찾기 메뉴(treasure54). 사람마다 따로 나오고 실시간 신호는 안 씀. 하루 한도는 기기에 저장. 시험: tests/treasure.py |
| 가구와 동물 | Claude | 새 가구 26가지(more54), 상자 모서리 둥글게(round54), 매일 5가지씩 바뀌는 상점(stock54, 한국 날짜 기준), 동물 9종 새 모델과 3D 그림(petModel, petIcon). 서버에는 calitown-furniture54.sql 을 먼저 실행해야 새 가구를 살 수 있음. 시험: tests/shop.py |
| 이층집 | Claude | 할아버지에게 1,500코인으로 증축(houseUp54), 방 안 계단을 걸어서 2층으로(stairs54, stairWalk54, floor54), 꾸미기에 1층/2층 단추(층마다 36개), 계단 자리에 있던 가구는 보관함으로. 서버에는 calitown-stairs54.sql 을 먼저 실행해야 증축할 수 있음. 시험: tests/stairs.py |
| 구름 강아지 | Claude | 캘리타운 캐릭터 구름 강아지(뭉게구름 귀, 이마의 별). 동물 cloudpup(1,500코인), 옷장에 모자, 배낭, 옷, 코디(pup), 가구 7가지(pupdoll, pupsofa, puppost, pupflag, puplamp, pupjuice, puprug)는 상점에 매일 나옴. 얼굴은 pupFace54 하나로 그림. 서버에는 calitown-pup54.sql 을 먼저 실행 |
| 의상샵 | Claude | 광장 트리 옆 반짝 의상샵(closet54, 메뉴 이동 칸에도 있음). 특별한 옷과 장신구 12가지(DRESS54, 120~300코인), 내 캐릭터에게 입혀 보고 사기, 등에 다는 칸(back54) 추가. 산 것은 서버에 남고 옷장에도 나옴. 서버에는 calitown-dress54.sql 을 먼저 실행. 시험: tests/dress.py |
| 아파트 | Claude | 한 땅에 네 명까지 한 층씩 사는 아파트(flats54). 처음 짓는 사람이 이름을 정하고 1층에 삶, 할아버지 메뉴나 아파트 앞에서 층을 골라 입주. 2층부터의 방은 flatAt54 자리(신호 범위 720 안). 집 정보의 apt54, up54 는 서버만 정함. 서버에는 calitown-flat54.sql 을 먼저 실행. 시험: tests/flat.py |
| 땅 색칠하기 | Claude | 운동장 게임에 2~4명이 60초 동안 땅을 칠하는 게임 추가(mode 'paint', paint54). 칸 180개를 글자로 적은 room.g 를 방장이 정해 통째로 보냄, 가끔 물감 통. 움직임과 전송 간격은 피구와 같은 틀. 서버 변경 없음. 시험: tests/paint.py, games.py paint 4 |
| 얼음판 깨기 | Claude | 운동장 게임에 2~4명이 얼음 위에서 끝까지 버티는 게임 추가(mode 'ice', ice54). 얼음판 room.ice 는 방장이 정하고, 빠졌는지는 각자 화면의 얼음판(view54)으로 정해 'fall' 로 알림. 빨간 얼음은 어느 화면에서나 적어도 0.7초 보임. 서버 변경 없음. 시험: tests/ice.py, games.py ice 4 |
| 코드 점검 | Claude | 조이스틱을 25초 넘게 누르고 있으면 30프레임으로 떨어지던 버그와, 쉬는 중의 30프레임을 느린 기기로 착각해 화질을 내리던 버그 고침(resting54). 울트라 화질 자동 조절을 1.5초마다 보고 해상도부터 낮추게 바꿈. 안 쓰는 변수, 함수, CSS 삭제. ChatGPT 점검 부탁은 docs/REVIEW-GPT.md. 시험: tests/rest.py |
| GPT 점검 반영 | GPT 점검, Claude 확인 | 화면 밖 배경 안 그리기, 절약 화질에서 다시 올라오기, 천천히 걸을 때 가짜 멈춤 신호 없애기, 화질 복구 때 해상도 한 번만 바꾸기, 밤 불빛 계산 줄이기, 소나무 구슬 한 덩어리로, 바닥 무늬 한 번만 만들기. 그대로 둔 것: 위치 전송 3초 상한(20명쯤 모이면 Supabase Pro 필요), 그림자 갱신 주기. 시험: tests/view.py |
| 보물찾기 대결 | Claude | 2~4명이 같은 상자 10개(황금 2개는 2점)를 2분 동안 먼저 찾기. 술래잡기 방(play38)의 mode 'hunt'로 얹음. 상자 자리는 시작과 상태 신호의 box로 보내고 방장이 먼저 연 사람을 정함(tag38:box). 혼자 연습은 연습 친구 둘이고 신호와 코인 없음. 시험: tests/hunt.py |
| 크리스마스 음악 | Claude | 배경음악을 단조 왈츠에서 장조 캐럴 메들리로 바꿈(징글벨, Deck the Halls, We Wish You a Merry Christmas. 모두 저작권 끝난 곡, 편곡은 tools/make-bgm-xmas.py). 예전 곡은 tools/make-bgm.py 로 다시 만들 수 있음. 소개 영상도 같은 파일(winter-bgm.mp3)을 쓰므로 음악을 바꾸면 intro/index.html 의 ?v= 도 올리기 |
| 탈것 상점 | Claude | 광장 오른쪽 길가에 씽씽 탈것 상점(ride54, 메뉴 이동 칸에도 있음). 자전거 100, 오토바이 250, 자동차 400코인(RIDES54). 색은 공짜로 바꾸고 오토바이와 자동차는 번호판(숫자, 한글 8글자)도 정함. 타기/내리기 단추, 점프 단추는 경적. 타고 있는지는 track()의 ride 와 act 신호로 알리고, 놀이, 방, 버스, 앉기에서는 저절로 내림. 서버에는 calitown-ride54.sql 을 먼저 실행 |
| 길 찾기 | Claude | 메뉴 이동 칸의 길 찾기(nav54). 주소(동, 호), 장소, 친구나 가게 이름을 치면 바닥에 화살표 길이 나옴. 길은 2m 칸으로 장애물을 피해 내 화면에서만 계산(신호와 SQL 없음). 도로 양 끝 터널 입구를 열고, 탈것으로 들어가면 다른 동네로 이어짐(cross). 걸어서는 못 넘어감. 친구 지도의 장소 소식은 presence 자리가 넉넉할 때만 보내게 바꿈 |
| 버스 여행, 신호등, 주차장 | Claude | 버스 중간 그림 화면을 빼고 1분 여행으로 바꿈(마을 길 12초, trip54의 터널, 바다 다리, 숲길, 터널 36초, 새 동네 길 11초). 창밖 보기, 바로 내리기 단추. 새 동네 접속은 도착 길에서 함. 광장 앞 신호등(signal54)은 Date.now 30초 주기라 신호를 안 보냄. 마을 주차장(park54) 여섯 칸, 10분 5코인, 그 동네 모두에게 보이고 시간이 끝나면 저절로 사라짐. 서버에는 calitown-park54.sql 을 먼저 실행(ride54 다음) |

운영 DB 변경 이력
- 초기 calitown_setup → upgrade.sql(ct_block, ct_places, ct_stock, ct_receipts, ct_earn 상한) → 3.1 메시지(ct_mail31 스키마) → 5.1 리빙(living51 스키마)
- 이층집(calitown-stairs54.sql), 구름 강아지(calitown-pup54.sql) 실행함
- 의상샵(calitown-dress54.sql) 실행함
- 아파트(calitown-flat54.sql) 실행함
- 탈것 상점(calitown-ride54.sql) 실행함
- 마을 주차장(calitown-park54.sql) 실행함
- 데이터 정리: 집 1개 삭제, 가게 1개 자리 옮김
