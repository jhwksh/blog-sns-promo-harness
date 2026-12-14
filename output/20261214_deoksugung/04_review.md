# 04 검토 — 덕수궁 "동서양이 만나는 궁" 홍보 패키지

- 검토 대상: 02_copy.md, 02_hooks_v2.md, 03_visual_plan.md, image_request.json
- 기준: 01_analysis.md "인용 가능한 사실", 01_keywords.json, docs/PRD.md(방 목록·사생활 제외), platform-specs.md
- 파일은 고치지 않았다. 지적만 적는다.

## 기준별 요약

| 기준 | 판정 | 핵심 이유 |
|---|---|---|
| 1. 규격 | 수정 필요 | 스레드 본문이 500자를 넘을 가능성(손으로 세어 약 510자), 인스타 카드 글자 15자 안팎 초과, 쇼츠 첫 자막이 02와 03에서 서로 다름 |
| 2. 키워드 | 수정 필요 | 해시태그 #SeoulAtNight #SeoulTravel #KoreaTravel은 키워드 표에 없음(자동완성 근거 없음) |
| 3. 클릭 유도 | 통과 | 추천 3개 유형(감정·상황 질문·손해 회피)이 서로 다르고 첫 줄이 장면을 바로 보여 줌 |
| 4. 사실 | 수정 필요 | "smallest palace in Seoul"("main" 빠짐), "free-ish", 석조전 내부를 밤에 들어가는 듯한 마지막 컷, "Which palace stays open after dark"의 '여기만' 암시 |
| 4-1. 답 숨기기·정직성 | 수정 필요 | 대부분 통과. 다만 "Korean café" 훅(실제 카페로 오해), "check one thing first"의 '한 가지'가 정해지지 않음 |
| 5. 사생활 | 통과 | 만남·남편·학교 등 개인사 없음. 돌담길 속설은 장소 이야기라 문제없음 |
| 6. 이미지 안전 | 수정 필요 | 컷5 "미소"와 "얼굴 안 보이게"가 충돌. 실존 장소를 AI로 그리는 영상이라 공개 표시 확인 필요 |
| jhwlab 연결(PRD) | 수정 필요 | Virtual Seoul Café에 '팥빙수 주문 표현'이 있다고 약속함(확인 안 된 내용). 고정 댓글 문구가 02와 03에서 다름 |

---

## 지적 사항 (번호 = 보고용)

### 사실·정직성
1. **hooks_v2 #5** "the smallest palace in Seoul" → 사실은 "서울 **주요** 궁궐 중 가장 작음". "main"이 빠지면 틀린 말이 된다. → "Seoul's smallest main palace…"
2. **hooks_v2 #16** "free-ish" → 입장료는 ₩1,000(외국인 성인)이라 부정확하다. 무료는 18세 이하·65세 이상·한복·문화가 있는 날뿐. → "If you love a ₩1,000 night walk, go here."
3. **03 컷6 / image_request shot 6** 밤에 불 켜진 석조전 문으로 걸어 들어가는 장면. 사실상 석조전 내부(대한제국역사관)는 **09:30~17:30, 사전 해설 예약**이라 밤에는 들어갈 수 없다. 밤 산책 영상에서 이 장면은 "밤에도 안에 들어갈 수 있다"로 읽힌다. → 장면을 "밖에서 불 켜진 석조전을 올려다보다 멈춤"으로 바꾸거나, 자막을 "Inside? That's a daytime booking. Details on the blog."처럼 낮 예약임을 알 수 있게.
4. **hooks_v2 #10** "Is the stone hall worth it? Not if you skip the booking." → 밤에는 정원에서 일반 입장권으로 석조전을 보는 게 핵심인데, 예약 없이는 볼 가치가 없다는 뜻이 된다(사실과 반대 방향). → "Want to see inside the stone hall? That part needs a booking."
5. **02_copy #19** "Which Seoul palace stays open after dark…?" → 다른 궁은 밤에 닫는다는 '여기만' 암시. 다른 궁의 야간 운영은 인용 가능한 사실에 없다. → "This Seoul palace stays open after dark — with towers behind it."
6. **02_copy #11** "Only in Seoul at night" → '여기서만'이라는 과장. "Only"를 빼도 뜻이 산다.
7. **hooks_v2 #8** "But check one thing first." → '한 가지'가 무엇인지 정해 두지 않으면 낚시가 된다. 입장 마감 20:00(문 닫는 21:00보다 이름)으로 정하고, 그 답이 블로그 "5 Things to Know"에 있는지 확인 후 사용.
8. **hooks_v2 #18** "If you wanna see a Korean café, go to jhwlab.com." → Virtual Seoul Café는 실제 카페 안내가 아니라 "Real Korean phrases with native audio" 앱이다. 실제 카페 글을 기대하고 누르면 낚시. 영상 각도와도 무관. → 훅에서 삭제, 고정 댓글에서만 PRD 설명대로 소개.
9. **hooks_v2 #12** "Worth going on a Monday?" → 답이 "월요일 휴무"라 '가치' 질문 틀이 맞지 않고 떠보는 느낌. 또 월요일이 공휴일이면 연다(예외). → "Planning a Monday visit? Check this first."
10. **02_copy #14** "Coming on a Monday? This palace won't let you in." → 월요일 공휴일 예외가 있어 단정이 조금 넘친다. "usually" 정도를 넣거나 그대로 쓰되 블로그에 예외가 있으니 허용 범위(참고).

### jhwlab 연결 (PRD 방 목록)
11. **02_copy "jhwlab.com 연결 한 줄"** "if you want the Korean to order patbingsu after, Virtual Seoul Café has real phrases…" → 팥빙수 주문 표현은 **블로그 글**에 있는 것이고, Virtual Seoul Café 안에 있는지는 확인되지 않았다. PRD 밖 약속. → "Want to hear real Korean phrases with native audio? Try Virtual Seoul Café (linked on jhwlab.com)."
12. **고정 댓글이 두 개**: 02_copy("Learning Korean? jhwlab.com also has Virtual Seoul Café…")와 03_visual_plan("Planning a Korea trip? There's a virtual Seoul café there too.")이 다르다. 03 쪽은 이름을 소문자로 써서 일반 카페처럼 읽히고, "여행 계획"과 앱 내용(한국어 표현)이 맞지 않는다. → 02 문구 하나로 통일. 또 02 고정 댓글의 "the guide 👉 jhwlab.com"은 홈 주소라 가이드가 바로 안 나온다 → 글 주소(전체 URL)로.

### 규격
13. **스레드 본문 길이**: 손으로 센 값이 약 510자(링크 80자 포함)로 500자를 넘을 수 있다. 코드로 정확히 세고, 넘으면 "and at night, Seoul's towers light up behind them" 같은 반복 묘사를 줄인다.
14. **쇼츠 첫 자막 불일치**: 02_copy 쇼츠 자막은 #2("Palace roofs, a stone Western hall…"), 03·image_request는 hooks_v2 #1("POV: Seoul, night…"). 어느 쪽인지 하나로 정한다. 또 02는 "첫 1~2초 자막"이라 적었지만 03은 첫 2초 글자 없음(사용자 규칙)이라 02 표기를 고쳐야 한다.
15. **인스타 카드 overlay** "Old Seoul. New Seoul. One frame." 약 33자 → 규격 "큰 글씨 15자 안팎" 초과. → "Old meets new." 등 짧게, 나머지는 캡션으로.
16. **인스타 캡션 안의 "(첫 125자 안 훅 끝)"** 메모는 게시 전에 지울 것(그대로 복사될 위험).
17. **쇼츠 제목의 #seoul**: 설명 해시태그 3개와 합치면 4개. 규격(설명 끝 2~3개) 기준으로 제목 해시태그는 빼는 편이 안전.

### 키워드
18. **해시태그 근거 없음**: #SeoulAtNight, #SeoulTravel, #KoreaTravel은 01 키워드 표에 없다("seoul at night"는 keywords.json의 situation_keyword로만 있고 출처 없음). → 표 안의 말로 교체(예: #DeoksugungPalace, #SeoulPalaceAtNight, #Seokjojeon)하거나, 쓰려면 suggest.py로 근거를 먼저 확인.

### 영상 요청서 (image_request.json, 03)
- 첫 컷 글자 없음: **통과** (shot 1 caption "", text_free true, prompt에 no text).
- 합계 초: **통과** 2+4+4+5+5+5 = 25초 = duration_sec 25, 쇼츠 권장 15~45초 안.
- 실존 인물 얼굴 금지: avoid 목록·뒷모습 처리 **통과**, 단 아래 19번.
- 마지막 컷 열어둠: 안을 보여 주지 않고 끊는 구조는 **통과**, 단 3번(밤 내부 입장 암시) 수정 필요.
- 모든 prompt_en에 "no text no letters no words no numbers", 9:16·1080x1920, 4:5·1080x1350 **통과**.
19. **컷5 "방문객이 혼자 미소 짓고"** ↔ "face turned away": 얼굴 없이 미소는 보이지 않는다. 표정 대신 몸짓(걸음이 느려짐, 고개를 들어 지붕을 봄, 손을 주머니에서 꺼내 입김 불기)으로 평온함을 전하게 바꾼다. 프롬프트는 이미 얼굴을 돌렸으니 표 설명만 맞추면 된다.
20. **AI로 만든 실존 장소**: 덕수궁·석조전을 AI로 그리면 실제 모습과 다를 수 있고, 보는 사람이 실제 장면으로 믿을 수 있다. 유튜브 업로드 때 '변경·합성 콘텐츠' 공개 항목 해당 여부를 사람이 확인할 것. 가능하면 컷4(지붕·석조전·빌딩 한 화면)만이라도 실제 촬영으로 대체 권장. (03 "확인 대기"의 '실존 건물 오표현' 항목과 같은 맥락)
21. 컷1 "등불이 하나씩 켜짐"은 연출이지 사실 주장은 아니므로 허용. 다만 자막·설명에서 "lanterns"를 사실처럼 말하지 않을 것(현재 없음, 참고).

---

## 02_hooks_v2.md 후보별 판정 (20개)

| # | 판정 | 이유 / 고칠 방향 |
|---|---|---|
| 1 | 통과 | 사실 1 그대로. 영어 자연스러움 |
| 2 | 통과 | 자연스러움. "just... there" 밈 어투 맞음 |
| 3 | 수정 | "no plan" → "no plans"(관용 표현). 사실 주장 없음 |
| 4 | 통과 | 밤 개방 사실. 시간은 숨김 |
| 5 | 수정 | "smallest palace in Seoul" → "Seoul's smallest main palace"(지적 1) |
| 6 | 통과 | "came for X, stayed for Y" 밈 틀 자연스러움 |
| 7 | 통과 | 분위기 묘사, 사실 1과 맞음 |
| 8 | 수정 | '한 가지'를 정하고 블로그에 있는지 확인(지적 7) |
| 9 | 통과 | 사실 맞음, 자연스러움 |
| 10 | 수정 | 밤 관람엔 예약이 필요 없으므로 오해(지적 4) |
| 11 | 통과 | 질문만 던지고 답은 블로그. 단 블로그에 '관광지 함정' 판단 근거는 없으니 영상이 답이 되게 |
| 12 | 수정 | 틀 불일치·떠보는 느낌(지적 9) |
| 13 | 수정 | "One reason says yes"는 어색한 영어 → "There's one very practical reason." (답=무료 입장은 숨김 유지) |
| 14 | 통과 | 자연스러움, 각도와 맞음 |
| 15 | 통과 | 자연스러움 |
| 16 | 수정 | "free-ish" 부정확(지적 2) |
| 17 | 수정 | 시제 "If you wanted" → "If you want to see inside the stone hall, read this first." 틀(go here)도 벗어나지만 내용은 사실 |
| 18 | 삭제 | 실제 카페로 오해, 각도 무관(지적 8). 고정 댓글로만 |
| 19 | 통과 | 분위기 표현, 자연스러움 |
| 20 | 수정 | 따옴표 인용 구조가 어색 → "Got no plans tonight? This one's for you." |

## 02_copy.md 입말 후보 영어 한 줄씩

| # | 판정 | 메모 |
|---|---|---|
| 1 | 통과 | |
| 2 | 수정 | 형용사 순서: "a stone Western hall" → "a Western stone hall"(출신 → 재질 순). 채널 본문 쇼츠 자막도 같이 |
| 3 | 보류 유지 | 답(이유)이 블로그에 없음 — 작성자 판단과 같음. 블로그 보강 전 사용 금지 |
| 4 | 통과 | |
| 5 | 수정 | "Go see old meet new" 어색 → "Go see old Seoul meet new Seoul, all lit up." |
| 6 | 보류 유지 | 구도 근거 없음(작성자 판단과 같음) |
| 7 | 통과 | ₩1,000은 외국인 성인 기준, 대상이 외국인이라 허용 |
| 8 | 수정(가벼움) | "Seoul at night that isn't just neon" → "a Seoul night that isn't all neon" |
| 9 | 수정(가벼움) | "gets you to the garden" → "gets you into the garden" |
| 10 | 수정(가벼움) | "won't do it" → "won't get you in". 사실은 맞음 |
| 11 | 수정 | "Only in Seoul" 과장(지적 6) |
| 12 | 통과 | 출구 번호 숨김 좋음 |
| 13 | 통과 | 소요 시간을 거의 다 알려 주지만 핵심 답은 아님 |
| 14 | 통과(참고) | 공휴일 예외(지적 10) |
| 15 | 통과 | |
| 16 | 통과 | 한복 무료 사실 |
| 17 | 보류 유지 | "gold" 색 근거 없음 |
| 18 | 통과 | |
| 19 | 수정 | '여기만' 암시(지적 5) |
| 20 | 통과 | 속설은 장소 이야기, 유래는 블로그에 있음 |

채널 본문 영어: 인스타 "strangest, most beautiful mix", 스레드 "get the day or the time wrong and the gate is closed", 쇼츠 설명은 자연스럽다. 고칠 곳은 위 2·11·12번뿐.

---

## 다음 할 일 (우선순위)
1. 지적 3(밤 석조전 내부 암시)·1·2·4·5·8·11 — 사실/약속 문제 먼저.
2. 쇼츠 첫 자막·고정 댓글 하나로 통일(12·14).
3. 해시태그 근거 교체(18), 스레드 글자 수 코드로 확인(13), 카드 글자 줄이기(15).
4. 영어 다듬기(hooks_v2 3·13·17·20, copy 2·5·8·9·10).

판정: 수정 필요
