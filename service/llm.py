"""AI 호출 도구 (표준 라이브러리만 사용).

입력  : prompt(문자열), step(단계 이름, 로그용)
출력  : (parsed_json, usage) / usage = {"tokens_in", "tokens_out", "cost_usd", "model", "demo"}
키    : 환경변수 GEMINI_API_KEY (서버 환경변수로만 설정. 코드·저장소에 넣지 않는다)
        없으면 DEMO 모드: 미리 정한 예시 답을 돌려주고 화면에 DEMO라고 표시한다.
실패 규칙
  - 429/5xx → 2초 쉬고 1번만 재시도. 또 실패하면 LLMError
  - 답이 JSON이 아니면 1번 다시 요청(러너가 처리). 또 아니면 LLMError
비용  : 아래 단가는 추정치(무료 한도 안이면 실제 청구는 0). 단가가 바뀌면 환경변수로 덮어쓴다.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
PRICE_IN = float(os.environ.get("PRICE_IN_PER_M", "0.30"))    # USD / 1M 입력 토큰 (추정)
PRICE_OUT = float(os.environ.get("PRICE_OUT_PER_M", "2.50"))  # USD / 1M 출력 토큰 (추정)


class LLMError(Exception):
    pass


_picked = {}


def candidate_models(key):
    """이 키로 쓸 수 있는 flash 모델 후보를 좋은 순서로 돌려준다 (키는 밖으로 안 나간다)."""
    if "list" in _picked:
        return _picked["list"]
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
                                 headers={"x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=30) as r:
        models = json.loads(r.read().decode("utf-8")).get("models", [])
    names = [m["name"].split("/")[-1] for m in models
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    bad = ("lite", "image", "tts", "live", "audio", "embedding", "robotics", "computer", "omni", "exp", "thinking", "vision")
    flash = [n for n in names if "flash" in n and not any(b in n for b in bad)]

    def ver(n):
        m = re.match(r"gemini-(\d+(?:\.\d+)?)-flash(?:-(\w+))?$", n)
        return (0, 0.0) if not m else (1 if not m.group(2) else 0, float(m.group(1)))
    stable = sorted([n for n in flash if re.match(r"gemini-\d+(\.\d+)?-flash$", n)], key=ver, reverse=True)
    rest = sorted([n for n in flash if n not in stable])
    cands = (stable + rest)[:5]
    if not cands:
        raise LLMError("이 키로 쓸 수 있는 flash 모델을 찾지 못했다")
    _picked["list"] = cands
    return cands


def mode():
    return "gemini" if os.environ.get("GEMINI_API_KEY") else "demo"


def _usage(tin, tout, demo):
    return {"tokens_in": tin, "tokens_out": tout, "model": "demo" if demo else MODEL, "demo": demo,
            "cost_usd": 0.0 if demo else round(tin / 1e6 * PRICE_IN + tout / 1e6 * PRICE_OUT, 6)}


def call_json(prompt, step, demo_answer):
    """JSON 답을 요청한다. demo_answer는 DEMO 모드에서 돌려줄 값(함수 아님, 이미 만든 dict)."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        time.sleep(0.4)
        return demo_answer, _usage(len(prompt) // 4, len(json.dumps(demo_answer, ensure_ascii=False)) // 4, True)
    model = _picked.get("m", MODEL)
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.8}}).encode()
    headers = {"Content-Type": "application/json", "x-goog-api-key": key}
    last = None
    tried = set()
    for attempt in range(7):
        tried.add(model)
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            um = data.get("usageMetadata", {})
            usage = _usage(um.get("promptTokenCount", 0), um.get("candidatesTokenCount", 0), False)
            usage["model"] = model
            _picked["m"] = model
            try:
                return json.loads(text), usage
            except ValueError:
                raise LLMError("AI 답이 JSON이 아니다: " + text[:120])
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            try:
                detail = json.loads(e.read().decode("utf-8", "replace")).get("error", {}).get("message", "")
                last += f" [{model}] {detail[:200]}"
            except Exception:  # noqa: BLE001
                detail = ""
            quota = e.code == 429 and ("quota" in detail.lower() or "limit: 0" in detail.lower())
            if e.code == 404 or quota:           # 이 모델은 못 쓴다 → 다음 후보로
                try:
                    nxt = [m for m in candidate_models(key) if m not in tried]
                except (urllib.error.URLError, LLMError, ValueError):
                    raise LLMError(f"AI 호출 실패: {last} (모델 목록 조회도 실패)")
                if nxt:
                    model = nxt[0]
                    continue
                raise LLMError(f"AI 호출 실패: {last} (다른 후보 모델도 없다)")
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(3)
                continue
            raise LLMError(f"AI 호출 실패: {last}")
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError) as e:
            last = f"{type(e).__name__}: {e}"
            if attempt < 2:
                time.sleep(2)
                continue
            raise LLMError(f"AI 호출 실패: {last}")
    raise LLMError(f"AI 호출 실패: {last}")
