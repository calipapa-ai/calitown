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

운영 DB 변경 이력
- 초기 calitown_setup → upgrade.sql(ct_block, ct_places, ct_stock, ct_receipts, ct_earn 상한) → 3.1 메시지(ct_mail31 스키마) → 5.1 리빙(living51 스키마)
- 데이터 정리: 집 1개 삭제, 가게 1개 자리 옮김
