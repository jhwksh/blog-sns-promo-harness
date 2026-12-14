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
import time
import urllib.error
import urllib.request

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
PRICE_IN = float(os.environ.get("PRICE_IN_PER_M", "0.30"))    # USD / 1M 입력 토큰 (추정)
PRICE_OUT = float(os.environ.get("PRICE_OUT_PER_M", "2.50"))  # USD / 1M 출력 토큰 (추정)


class LLMError(Exception):
    pass


_picked = {}


def pick_model(key):
    """모델 이름이 404일 때, 이 키로 쓸 수 있는 flash 모델을 서버가 직접 찾는다(키는 밖으로 안 나간다)."""
    if "m" in _picked:
        return _picked["m"]
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200",
                                 headers={"x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=30) as r:
        models = json.loads(r.read().decode("utf-8")).get("models", [])
    bad = ("lite", "image", "tts", "live", "audio", "embedding", "robotics", "computer", "preview", "exp", "thinking")
    ok = [m["name"].split("/")[-1] for m in models
          if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in m["name"]
          and not any(b in m["name"] for b in bad)]
    if not ok:
        raise LLMError("이 키로 쓸 수 있는 flash 모델을 찾지 못했다")
    _picked["m"] = sorted(ok)[-1]
    return _picked["m"]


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
    for attempt in range(3):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            req = urllib.request.Request(url, data=body, headers=headers)
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            um = data.get("usageMetadata", {})
            usage = _usage(um.get("promptTokenCount", 0), um.get("candidatesTokenCount", 0), False)
            usage["model"] = model
            try:
                return json.loads(text), usage
            except ValueError:
                raise LLMError("AI 답이 JSON이 아니다: " + text[:120])
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            try:
                detail = json.loads(e.read().decode("utf-8", "replace")).get("error", {}).get("message", "")
                last += f" [{model}] {detail[:300]}"
            except Exception:  # noqa: BLE001
                pass
            if e.code == 404 and attempt < 2:
                try:
                    model = pick_model(key)
                except (urllib.error.URLError, LLMError, ValueError):
                    raise LLMError(f"AI 호출 실패: {last} (모델 목록 조회도 실패)")
                continue
            if e.code in (429, 500, 502, 503) and attempt == 0:
                time.sleep(2)
                continue
            raise LLMError(f"AI 호출 실패: {last}")
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError) as e:
            last = f"{type(e).__name__}: {e}"
            if attempt < 2:
                time.sleep(2)
                continue
            raise LLMError(f"AI 호출 실패: {last}")
    raise LLMError(f"AI 호출 실패: {last}")
