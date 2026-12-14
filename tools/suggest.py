"""검색 자동완성 조회 도구 (표준 라이브러리만 사용).

사용법:
  python tools/suggest.py "deoksugung night" "deoksugung ticket" --hl en
  python tools/suggest.py "덕수궁 야간" --hl ko --sources google,youtube

출력: JSON. 각 항목은 {"seed", "source", "suggestions": [...]}.
- 자동완성은 사람들이 실제로 검색창에 치는 말이다. 정확한 검색량은 아니다.
- 비공식 엔드포인트라 바뀌거나 막힐 수 있다. 실패하면 error 필드에 이유를 남기고 계속 진행한다.
- 요청 사이에 쉬고(기본 0.6초) 한 번에 시드를 많이 넣지 않는다.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = "https://suggestqueries.google.com/complete/search"
SOURCES = {"google": {}, "youtube": {"ds": "yt"}}


def fetch(seed: str, source: str, hl: str, timeout: float = 15.0) -> dict:
    params = {"client": "firefox", "q": seed, "hl": hl}
    params.update(SOURCES[source])
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (keyword-research)"})
    item = {"seed": seed, "source": source, "suggestions": []}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        item["suggestions"] = [s for s in data[1] if isinstance(s, str)]
    except (urllib.error.URLError, TimeoutError, ValueError, IndexError) as exc:
        item["error"] = f"{type(exc).__name__}: {exc}"
    return item


def main() -> int:
    parser = argparse.ArgumentParser(description="검색 자동완성 조회")
    parser.add_argument("seeds", nargs="+", help="검색어 시드 (여러 개 가능)")
    parser.add_argument("--hl", default="en", help="언어 코드 (en, ko 등)")
    parser.add_argument("--sources", default="google,youtube", help="쉼표로 구분: google,youtube")
    parser.add_argument("--delay", type=float, default=0.6, help="요청 사이 대기 초")
    args = parser.parse_args()

    sources = [s.strip() for s in args.sources.split(",") if s.strip()]
    unknown = [s for s in sources if s not in SOURCES]
    if unknown:
        print(json.dumps({"error": f"알 수 없는 출처: {unknown}"}, ensure_ascii=False))
        return 2

    results = []
    for seed in args.seeds:
        for source in sources:
            results.append(fetch(seed, source, args.hl))
            time.sleep(args.delay)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
