# 덕수궁 쇼츠 v4: 캐릭터 + 군중 (사용자 아이디어 기반)

상태: 초안. 사람이 재미 판단 전. 게시 아님.

## 한 줄 줄거리
땡볕에 지친 캐릭터가 정자, 마당, 석조전 줄을 돌며 피난 다니다가 새치기하고, "그럼 안 돼요"로 끝낸 뒤 가상 카페(Virtual Seoul Café)로 초대한다.

## 원칙 (사용자 결정 반영)
- 광고 말투 금지. 친구가 투덜대는 말투. 영어 자막(대상: 한국어 배우는 외국인).
- 배경은 사용자 실제 사진(낮, 여름). 캐릭터와 군중만 그림. 실제 사람 얼굴 사용 안 함.
- 캐릭터는 우리 오리지널(기존 애니 IP 금지).
- 새치기는 "그럼 안 돼요~"로 마무리해서 규칙 위반을 권하지 않음. 석조전 내부는 예약 필요 (사실).
- 카페는 실제 카페가 아니라 가상 카페. "온라인에서만"을 분명히 쓴다. 카페 안에서 한국어 표현으로 체험한다는 것은 만든 사람(사용자)이 확인한 사실이며, 방 소개 문구에도 있는지 게시 전 확인 필요.

## 콘티 (총 25초, 9:16)
| 컷 | 초 | 배경 사진 | 캐릭터/군중 | 자막 |
|---|---|---|---|---|
| 1 | 3 | s2 잔디 마당 | 군중이 전부 땀 흘리며 서 있음, 캐릭터 땀 뻘뻘 | "So hot. I'm melting." |
| 2 | 4 | s3 중화전 | 군중 속에서 정자 쪽으로 달려감 | "Pavilion! Shade!" |
| 3 | 3 | s3 (가까이) | 정자 안도 군중으로 꽉 참, 캐릭터 지침 | "...still hot." |
| 4 | 4 | s4 석조전 | 캐릭터가 건물을 올려다봄, 반짝이는 눈 | "That looks cold." |
| 5 | 4 | s4 석조전 정면 | 긴 줄, 모두 정면 응시, 캐릭터는 줄 끝 | "Inside needs a reservation." |
| 6 | 3 | s4 (문 쪽) | 캐릭터만 옆으로 슬쩍 새치기, 몰래 웃음 | "So I cut the line." → "(Don't. Book ahead.)" |
| 7 | 4 | 가상 카페 화면(없으면 단색 배경+카페 일러스트) | 캐릭터가 얼음 음료 들고 손짓 | "Still hot? Come to my virtual café. Order in Korean." |
| 끝 | 마지막 1~2초 포함 | 동일 | - | "Virtual Seoul Café · online only · jhwlab.com" |

주의: 7컷 배경은 사이트 화면을 쓸 경우 화면 캡처를 사용자가 제공해야 함. 컷 합이 25초를 넘으면 2컷, 3컷을 줄인다.

## 그림 프롬프트 (Gemini/안티그래비티용, 영어)
공통 조건: 투명 배경이 안 되므로 배경은 순수 초록(#00FF00) 단색으로 요청해서 나중에 지운다.

### A. 캐릭터 시트 (표정 4개)
Original anime-style character, a friendly young traveler with short black hair, white t-shirt and light backpack, simple clean line art, flat colors, full body, four poses in one image: sweating heavily with tired face, relieved cheerful face, sneaky grin tiptoeing sideways, waving while holding an iced drink. Same character in all four, consistent outfit. Solid pure green background (#00FF00), no shadows, no text, no existing anime character likeness.

### B. 군중 시트
Crowd of small original anime-style people seen from behind and from the side, simple flat-color figures in varied summer clothes, many holding paper fans or wiping sweat, standing in a loose line, same art style as the character, solid pure green background (#00FF00), no faces needed, no text, no real person likeness.

### C. 줄 서기 (5~6컷용)
Same crowd standing in a straight queue facing forward, one gap at the front of the line, solid pure green background (#00FF00).

## 다음 확인
1. 위 그림 3장을 사용자가 생성해서 `images/chars/`에 넣기 (이름: char_sheet, crowd, queue).
2. 합성 도구: make_video.py에 PNG 오버레이 기능 추가 필요 (현재 없음).
3. 재미 판단은 콘티 단계에서 사용자 확인 후 진행.
