# 03 영상 기획 v3 — 덕수궁 "동서양이 만나는 궁" (쇼츠 25초, 직접 찍은 낮 사진, 코드로 제작)

- v1(AI 생성 밤 장면)은 `03_visual_plan_v1_ai-night.md`, `image_request_v1_ai-night.json`에 남겼다(평가의 비교 자료). v2 검수 결과는 `04_review_v2.md`.
- 소재: 사용자가 직접 찍은 낮·여름 사진 5장(`images/s1`~`s5`). AI가 건물을 다시 그리지 않는다. 얼굴이 나온 사진, 출처 불명의 작은 사진은 쓰지 않았다.
- 제작: `python tools/make_video.py output/20261214_deoksugung/image_request.json` → `images/shorts-1.mp4` (ffmpeg, 무료). 컷마다 크롭 박스를 정확히 지정하므로 표지판은 코드 단계에서 화면 밖으로 뺐다.
- "밤", "겨울" 말은 쓰지 않는다. 글쓴이 개인사 없음.

## v2 검수 반영
| 지적 | 처리 |
|---|---|
| s1·s5 "Do Not Enter" 표지판이 화면에 남음 (1, 2) | 오른쪽/위쪽 크롭으로 제외. 렌더된 프레임을 직접 보고 확인 |
| s3 크롭이 빌딩을 잘라냄 (5) | 왼쪽에 크롭을 두어 빌딩과 지붕을 같이 둠 |
| s2 자막 타이밍 (6) | 빌딩이 들어오는 1.6초 뒤에 자막이 뜸 |
| "skyscrapers" 과장 (8) | "office towers"로 변경 |
| 덕수궁 이름이 없음 (9) | 2컷 자막 첫머리에 "Deoksugung Palace" |
| 틸트 여유 (12) | 4컷을 120% 확대 상태에서 틸트 |
| 키워드 근거 (15) | 요청서 키워드를 01 키워드 표에 있는 것으로 교체 |
| 해시태그 위치 (17) | 설명 끝에 2~3개(아래) |
| 고정 댓글이 PRD와 어긋남 (13, 14) | 아래로 수정, 예약 링크는 글에 실제로 있는지 사람이 확인 후 사용 |

## 컷 구성 (총 25초)
| 컷 | 초 | 사진 | 움직임 | 자막 |
|---|---|---|---|---|
| 1 | 3 | s1 복도 | 오른쪽 크롭, 천천히 확대 | 없음 |
| 2 | 4 | s2 전각과 잔디 | 왼쪽에서 오른쪽으로 이동 | Deoksugung Palace. With office towers right behind it. (1.6초 후) |
| 3 | 5 | s3 중화전과 빌딩 | 천천히 확대(빌딩 유지) | Old Seoul. New Seoul. One frame. |
| 4 | 6 | s4 석조전 | 처마에서 석조 기둥으로 틸트 | A Western stone hall. Inside a Korean palace. |
| 5 | 4 | s5 청록 문살 | 천천히 확대 | 없음 |
| 6 | 3 | s4 석조전 | 천천히 물러남 | Hours, tickets, booking: on the blog. / jhwlab.com |

## 게시 문구 (제안)
- 제목: `Deoksugung Palace: Old Seoul Meets a Western Stone Hall`
- 설명 끝 해시태그: `#Deoksugung #Seoul`
- 고정 댓글: "Hours, tickets and booking details are in the full guide on the blog. jhwlab.com is building a virtual Seoul one room at a time. Try Virtual Seoul Café." (방 이름은 PRD 목록의 것만, 앱 안 기능은 약속하지 않음)

## 확인 대기
- 규격 검사(코드): 9:16, 25초, 영상 속 글자 없음(자막 제외 컷 1·5)
- 사람 확인: 게시 전 영상 전체 시청, 고정 댓글의 예약 링크가 글에 있는지, 음악은 넣지 않았음(저작권)
