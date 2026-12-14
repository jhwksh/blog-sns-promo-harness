"""코드가 직접 하는 일(AI 말을 믿지 않고 확인하는 도구들). 표준 라이브러리만 사용.

fetch_post(url, pasted)  입력: 블로그 URL(또는 붙여넣은 글) → 출력: {"title","text"}
    실패: 가져오지 못하거나 본문이 200자 미만이면 ToolError (화면에 글 붙여넣기 안내)
verify_keywords(cands, post_text)  입력: [{"keyword","hook"}] → 출력: 후보마다 evidence(자동완성 근거), in_post
    실패: 자동완성 조회가 막히면 그 후보는 evidence=False + error 기록(진행은 계속)
review(result, post_text, keywords)  입력: 결과 묶음 → 출력: {"ok", "issues":[...]}  (글자 수·해시태그·숫자 근거·금지어)
"""
import html
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from suggest import fetch as suggest_fetch  # noqa: E402

# 글쓴이 본인 이야기로 읽히는 표현만 막는다(지어낸 커플 같은 가정 장면은 허용)
BANNED = [r"\bmy (wife|husband|fianc[eé]e?|girlfriend|boyfriend|wedding|honeymoon)\b", r"\bwe (got married|married)\b",
          r"\bI (got married|proposed)\b", r"(내|우리) (아내|남편|와이프|여자친구|남자친구|결혼|신혼|프러포즈)", r"(결혼|프러포즈)(했|한 날)"]
KNOWN_ROOMS = ["Virtual Seoul Café", "Campfire Korean Saju"]


class ToolError(Exception):
    pass


def fetch_post(url, pasted=""):
    if pasted and len(pasted.strip()) >= 200:
        return {"title": (pasted.strip().splitlines() or [""])[0][:80], "text": pasted.strip()}
    if not url.startswith(("http://", "https://")):
        raise ToolError("주소는 http:// 또는 https:// 로 시작해야 한다")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (blog-promo-harness)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = r.read(2_000_000).decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError) as e:
        raise ToolError(f"글을 가져오지 못했다: {e}. 글 본문을 붙여넣어 다시 시도하라")
    m = re.search(r"<title[^>]*>(.*?)</title>", raw, re.S | re.I)
    title = html.unescape(m.group(1)).strip() if m else url
    raw = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) < 200:
        raise ToolError("본문이 너무 짧다(자바스크립트로 그리는 페이지일 수 있다). 글 본문을 붙여넣어 다시 시도하라")
    return {"title": title[:120], "text": text}


def verify_keywords(cands, post_text):
    low = post_text.lower()
    out = []
    for c in cands:
        kw = str(c.get("keyword", "")).strip().lower()
        item = {"keyword": kw, "hook": c.get("hook", ""), "evidence": False, "sources": [], "in_post": "none"}
        if not kw:
            out.append(item)
            continue
        for src in ("google", "youtube"):
            r = suggest_fetch(kw, src, "en")
            if r.get("error"):
                item["error"] = r["error"]
            if any(kw in s.lower() for s in r.get("suggestions", [])):
                item["sources"].append(src)
        item["evidence"] = bool(item["sources"])
        words = kw.split()
        item["in_post"] = "phrase" if kw in low else ("words" if all(w in low for w in words) else "none")
        out.append(item)
    return out


def review(res, post_text, keywords):
    issues = []
    low = post_text.lower()
    sh, ig, th = res.get("shorts", {}), res.get("instagram", {}), res.get("threads", {})
    if len(sh.get("title", "")) > 100:
        issues.append("쇼츠 제목이 100자를 넘는다")
    tags = sh.get("hashtags", [])
    if not 2 <= len(tags) <= 3:
        issues.append(f"쇼츠 해시태그는 2~3개여야 한다 (현재 {len(tags)}개)")
    if len(ig.get("caption", "")) > 2200:
        issues.append("인스타 캡션이 2200자를 넘는다")
    if len(th.get("text", "")) > 500:
        issues.append(f"스레드 글이 500자를 넘는다 (현재 {len(th.get('text',''))}자)")
    first125 = ig.get("caption", "")[:125].lower()
    if keywords and not any(k.lower() in first125 for k in keywords):
        issues.append("인스타 캡션 첫 125자에 키워드가 없다")
    blob = " ".join([sh.get("title", ""), sh.get("description", ""), ig.get("caption", ""), th.get("text", "")] +
                    [s.get("caption", "") for s in res.get("shots", [])])
    for pat in BANNED:
        m = re.search(pat, blob, re.I)
        if m:
            issues.append(f"글쓴이 본인 사생활로 읽히는 표현이 들어갔다: {m.group(0)}")
    for num in sorted(set(re.findall(r"\d[\d,:.]*\d|\d", blob))):
        if num not in post_text and num not in ("1", "2", "3"):
            issues.append(f"숫자 '{num}'가 블로그 글에 없다 (AI가 지어냈을 수 있다)")
    shots = res.get("shots", [])
    total = sum(float(s.get("sec", 0)) for s in shots)
    if shots and not 15 <= total <= 30:
        issues.append(f"영상 길이 {total:.0f}초 (15~30초여야 한다)")
    if shots and shots[0].get("caption"):
        issues.append("첫 컷에는 자막을 넣지 않는다")
    for s in shots:
        if len(s.get("caption", "")) > 70:
            issues.append(f"컷 {s.get('no')} 자막이 너무 길다")
    for room in re.findall(r"(Virtual [A-Z][\w é]+|Campfire [A-Z][\w ]+)", blob):
        if not any(room.startswith(k) for k in KNOWN_ROOMS):
            issues.append(f"확인되지 않은 방 이름: {room}")
    return {"ok": not issues, "issues": issues}
