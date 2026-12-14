"""키워드 후보의 근거를 코드로 확인한다 (표준 라이브러리만 사용).

AI가 "자동완성에 나왔다", "글에 있다"고 말해도 그대로 믿지 않고, 코드가 직접 다시 확인한다.

사용법:
  python tools/check_keywords.py output/20261214_deoksugung/01_keywords.json
  python tools/check_keywords.py output/.../01_keywords.json --hl en --post-file post.txt

확인하는 것 (후보마다):
  1. evidence: keyword(와 situation_keyword)가 구글/유튜브 자동완성에 실제로 나오는가
  2. in_post: 키워드가 블로그 글 본문에 있는가 (phrase=문구 그대로, words=단어는 모두 있음, none=없음)
  3. hook_len: 훅 글자 수

종료 코드: 모든 후보가 근거를 가지면 0, 하나라도 없으면 1 (실행기가 이 값으로 되돌릴지 정한다).
"""
import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from suggest import fetch  # noqa: E402


def load_post_text(url: str | None, path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8", errors="replace").lower()
    if not url:
        return ""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (keyword-check)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"[경고] 글을 가져오지 못했다: {exc}", file=sys.stderr)
        return ""
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    return re.sub(r"\s+", " ", text).lower()


def post_match(keyword: str, text: str) -> str:
    if not text:
        return "unknown"
    kw = keyword.lower().strip()
    if kw in text:
        return "phrase"
    words = [w for w in re.split(r"\s+", kw) if w]
    if words and all(w in text for w in words):
        return "words"
    return "none"


def evidence_for(keyword: str, hl: str, delay: float) -> list[str]:
    found = []
    kw = keyword.lower().strip()
    for source in ("google", "youtube"):
        item = fetch(keyword, source, hl)
        time.sleep(delay)
        suggestions = [s.lower() for s in item.get("suggestions", [])]
        if any(s == kw or s.startswith(kw) for s in suggestions):
            found.append(source)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="키워드 후보 근거 검증")
    parser.add_argument("keywords_json", help="01_keywords.json 경로")
    parser.add_argument("--hl", default="en")
    parser.add_argument("--post-file", help="글 본문 텍스트 파일 (없으면 post_url에서 가져옴)")
    parser.add_argument("--delay", type=float, default=0.6)
    args = parser.parse_args()

    data = json.loads(Path(args.keywords_json).read_text(encoding="utf-8"))
    text = load_post_text(data.get("post_url"), args.post_file)

    report, all_ok = [], True
    for cand in data.get("candidates", []):
        kw = cand.get("keyword", "")
        ev = evidence_for(kw, args.hl, args.delay) if kw else []
        sit = cand.get("situation_keyword")
        sit_ev = evidence_for(sit, args.hl, args.delay) if sit else None
        ok = bool(ev) and (sit_ev is None or bool(sit_ev))
        all_ok = all_ok and ok
        report.append({
            "keyword": kw,
            "evidence": ev,
            "situation_keyword": sit,
            "situation_evidence": sit_ev,
            "in_post": post_match(kw, text),
            "hook_len": len(cand.get("hook", "")),
            "ok": ok,
        })
    print(json.dumps({"all_ok": all_ok, "results": report}, ensure_ascii=False, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
