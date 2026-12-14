# 이미지 요청서 형식 (`image_request.json`)

visual-creator가 쓰고, 데스크탑 이미지 친구가 읽는다. 형식만 맞으면 이미지 친구가 어떻게 만드는지는 상관없다.

```json
{
  "version": 1,
  "post": { "url": "블로그 글 주소", "title": "글 제목", "slug": "20261214_example" },
  "items": [
    {
      "id": "insta-card-1",
      "platform": "instagram",
      "type": "image",
      "size": "1080x1350",
      "source_preference": "ai | stock | either",
      "keywords": ["검색어1", "검색어2"],
      "prompt_en": "여섯 칸(피사체·동작·카메라·조명·환경·스타일)을 채운 영어 문장 60~120단어",
      "overlay_text": "이미지 위에 나중에 얹을 훅 문구",
      "avoid": ["실존 인물 얼굴", "이미지 속 글자"]
    },
    {
      "id": "shorts-1",
      "platform": "youtube_shorts",
      "type": "video",
      "size": "1080x1920",
      "duration_sec": 30,
      "shots": [
        { "no": 1, "sec": 2, "visual": "화면 설명", "caption": "자막", "keywords": ["stock 검색어"] }
      ]
    }
  ]
}
```

## 움직임 요청 (영상·움직이는 이미지)
`type`이 `video` 또는 `motion_image`(3~6초 루프)일 때 컷(`shots`)마다 아래 필드를 쓴다. 이미지 친구는 이 필드를 영상 생성 도구에 넘긴다.
- `camera`: 카메라 움직임 (예: `slow dolly forward`, `handheld follow`, `static`)
- `subject_motion`: 피사체 움직임 (예: `lanterns light up one by one`, `leaves drifting`)
- `light_change`: 빛·날씨 변화 (예: `dusk to blue hour`) — 없으면 생략
- `emotion`: 컷이 주는 감정 한 단어 (예: `quiet`, `longing`, `anticipation`)
- `loop`: 처음과 끝이 이어지는 루프인지 (true/false)
- `text_free`: 컷 안에 글자를 넣지 않는지 (true/false). 첫 컷은 항상 true.

## 선택 필드
없어도 되는 필드. 이미지 친구는 읽되, 없으면 무시한다.
- `overlay_sub` (문자열): `overlay_text` 아래에 나중에 얹을 보조 문구. 이미지 안에 생성하지 않는다.
- `optional` (true/false): `true`면 게시에 꼭 필요하지 않은 선택 항목. 시간이 없으면 건너뛰어도 된다. 없으면 `false`로 본다.

## 돌려받는 형식
`output/{slug}/images/{id}.{png|jpg|mp4}` — 파일 이름은 요청서의 `id`와 같게 한다. 출처를 알아야 하는 사진은 `images/{id}.source.txt`에 출처와 사용 조건을 한 줄로 적는다.

## 규칙
- 실존 인물 얼굴, 이미지 속 글자는 요청하지 않는다.
- 사용 조건이 불분명한 이미지는 쓰지 않는다. 최종 확인은 사람이 한다.
