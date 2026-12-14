---
name: keyword-hooks
description: 블로그 글에서 검색 키워드와 감성·호기심 훅을 한 문장으로 합친 홍보 후보를 만든다. 홍보 키워드, 훅 후보, 상황 질문형 훅, 키워드 근거 확인, 키워드 다시 뽑기·보완 요청에 사용한다.
---

# 키워드 + 감성 훅 합치기

키워드와 감성은 따로 쓰지 않는다. 검색에 걸리는 말과 누르고 싶게 하는 느낌이 **한 문장 안에서 같이** 작동해야 클릭이 나온다.

## 후보 한 줄에 들어갈 것
| 필드 | 뜻 | 예 |
| --- | --- | --- |
| `keyword` | 검색 키워드. 자동완성에 실제로 나온 말 | deoksugung palace at night |
| `situation_keyword` | (선택) 독자의 상황 질문형 검색어 | things to do in seoul at night |
| `hook_type` | 훅 유형 | situation / curiosity / loss / emotion / twist |
| `emotion` | 감정 한 단어 | quiet, longing, anticipation |
| `hook` | 두 가지를 합친 한 문장 | Dinner's done. One quiet palace is still open. |
| `evidence` | 어디서 확인했나 (코드가 채운다) | google, youtube |

## 훅 유형
- **situation(상황 질문):** 독자의 지금 상황에서 나오는 질문. "저녁 먹고 뭐 하지?" 장소를 모르는 사람에게도 닿는다.
- **curiosity(궁금증):** 알면서 모르는 느낌을 건드린다.
- **loss(손해 회피):** 놓치면 아까운 것.
- **emotion(감성):** 분위기와 기분 자체가 이유가 된다.
- **twist(반전):** 속설이나 통념을 뒤집는다.

## 절차
1. 글을 읽고 중심 주제(장소·서비스·정보 이름)와 독자가 처한 상황을 적는다.
2. `python tools/suggest.py "시드1" "시드2" --hl en`으로 자동완성을 조회한다. 장소 이름 계열과 **상황 질문 계열**(예: things to do ... at night) 둘 다 조회한다.
3. 검색어와 감성 각도를 짝지어 후보를 8~12개 만든다. 후보마다 훅 유형이 서로 다르게 섞이게 한다.
4. 후보를 `01_keywords.json`으로 저장한다 (형식은 아래).
5. `python tools/check_keywords.py output/{폴더}/01_keywords.json`을 실행해 근거를 코드로 확인한다. 근거 없는 후보는 빼거나 고친다.

## 지킬 것
- **훅은 사실이어야 한다.** 글에 근거가 없는 약속(예: "문 연 곳", "무료")은 쓰지 않는다. 근거는 글의 인용 가능한 사실 목록에서만 가져온다.
- **핵심 답은 숨긴다.** 정확한 시간, 가격, 가는 길은 훅에 쓰지 않고 블로그에서 확인하게 한다.
- **사생활 제외.** 글쓴이 본인의 실제 개인사는 쓰지 않는다. 지어낸 인물·장면은 허용. 분위기 과장은 허용, 사실(가격·시간·예약·기능) 과장은 금지.
- 근거를 모르는 상태에서 "검색량이 많다"고 쓰지 않는다. 자동완성은 사람들이 치는 말이지 검색량이 아니다.

## 01_keywords.json 형식
```json
{
  "post_url": "https://...",
  "candidates": [
    {
      "keyword": "deoksugung palace at night",
      "situation_keyword": "things to do in seoul at night",
      "hook_type": "situation",
      "emotion": "quiet",
      "hook": "Dinner's done. One quiet palace is still open."
    }
  ]
}
```
