"""에이전트 루프: 상태를 들고 단계를 돌리고, 끝나는 조건에서 멈춘다.

상태(state)   run = {id,url,status,round,steps[],log[],result{},totals{}}
  status: running → waiting_approval → approved | rejected,   또는 failed
단계          fetch → keywords → copy → visual → review → (사람 승인)
되돌림        review 에서 이슈가 있으면 copy+visual 을 이슈를 알려 주며 다시 만든다. 최대 MAX_ROUNDS(=2)번
끝나는 조건   ① review 통과 → 사람 승인 대기  ② 고침 2번 후에도 이슈 → 이슈를 보여 주고 사람이 결정
              ③ 토큰 합계가 TOKEN_BUDGET 초과 → failed  ④ 단계 실패(재시도 1회 후) → failed
              ⑤ 사람이 반려/승인 → 종료.   게시는 하지 않는다(승인은 "게시해도 된다"는 표시일 뿐)
로그          단계마다 시간·토큰·비용을 기록한다(log[]).
"""
import json
import threading
import time
import uuid

import llm
import tools

MAX_ROUNDS = 2
TOKEN_BUDGET = 60000
RUNS = {}
_events = {}

ROOMS = "Virtual Seoul Café (가상 카페: 카페 상황을 한국어 표현으로 체험), Campfire Korean Saju. 이 두 개 외의 방 이름·기능은 쓰지 않는다."
RULES = ("대상: 한국어를 배우거나 한국 방문을 생각하는 외국인. 영어로 쓴다. 친구가 툭 던지는 말투(광고 말투 금지). "
         "정답(가는 시간·가는 법·가격)은 숨기고 블로그를 확인하게 만든다(낚시 금지). 글쓴이 본인의 실제 사생활(결혼·연애) 금지(지어낸 인물·장면은 허용). 분위기·감정 과장은 허용, 가격·시간·예약·기능 같은 사실은 과장 금지. "
         "숫자·시간·가격은 블로그 글에 있는 것만 쓴다. 홍보 목적은 jhwlab.com 방문이다. 방: " + ROOMS)


def new_run(url, pasted=""):
    rid = uuid.uuid4().hex[:8]
    run = {"id": rid, "url": url, "status": "running", "round": 0, "steps": [], "log": [], "result": {},
           "totals": {"tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0, "sec": 0.0}, "mode": llm.mode(),
           "created": time.time(), "decision": None, "error": None, "issues": []}
    RUNS[rid] = run
    _events[rid] = threading.Event()
    threading.Thread(target=_loop, args=(run, pasted), daemon=True).start()
    return run


def decide(rid, approve, reason=""):
    run = RUNS.get(rid)
    if not run or run["status"] != "waiting_approval":
        return False
    run["decision"] = {"approve": approve, "reason": reason, "t": time.time()}
    _events[rid].set()
    return True


def _log(run, step, event, usage=None, sec=0.0, note=""):
    u = usage or {}
    run["log"].append({"t": round(time.time() - run["created"], 1), "step": step, "event": event, "sec": round(sec, 2),
                       "tokens_in": u.get("tokens_in", 0), "tokens_out": u.get("tokens_out", 0),
                       "cost_usd": u.get("cost_usd", 0.0), "note": note})
    t = run["totals"]
    t["tokens_in"] += u.get("tokens_in", 0)
    t["tokens_out"] += u.get("tokens_out", 0)
    t["cost_usd"] = round(t["cost_usd"] + u.get("cost_usd", 0.0), 6)
    t["sec"] = round(time.time() - run["created"], 1)


def _step(run, name, fn):
    s = {"name": name, "status": "running", "round": run["round"]}
    run["steps"].append(s)
    t0 = time.time()
    last = None
    for attempt in range(2):                       # 실패하면 1번만 다시
        try:
            out = fn()
            s["status"] = "done"
            _log(run, name, "완료", sec=time.time() - t0)
            return out
        except (tools.ToolError, llm.LLMError) as e:
            last = str(e)
            _log(run, name, "실패" + (" (재시도)" if attempt == 0 else ""), sec=time.time() - t0, note=last)
            if isinstance(e, tools.ToolError):
                break                              # 도구 실패는 다시 해도 같다
    s["status"] = "failed"
    raise RuntimeError(f"{name} 단계 실패: {last}")


def _ai(run, step, prompt, demo):
    if run["totals"]["tokens_in"] + run["totals"]["tokens_out"] > TOKEN_BUDGET:
        raise RuntimeError("토큰 예산을 넘어 멈춘다")
    t0 = time.time()
    data, usage = llm.call_json(prompt, step, demo)
    _log(run, step, "AI 호출", usage, time.time() - t0, note="DEMO" if usage["demo"] else usage["model"])
    return data


def _loop(run, pasted):
    try:
        post = _step(run, "글 가져오기", lambda: tools.fetch_post(run["url"], pasted))
        run["result"]["title"] = post["title"]
        text = post["text"][:7000]
        title = post["title"]

        def kw():
            d = _ai(run, "키워드 후보", f"""블로그 글로 SNS 홍보용 영어 검색 키워드 후보 8개를 만든다.
사람이 실제로 검색할 법한 2~4단어 영어 표현(장소/티켓/시간 같은 실용 검색어). JSON: {{"candidates":[{{"keyword":"...","hook":"키워드와 감정을 한 문장에 섞은 훅"}}]}}
제목: {title}
글: {text}""", {"candidates": [{"keyword": k, "hook": f"{k}? Check the blog before you go."} for k in
                          [title.split("|")[0].split("-")[0].strip().lower()[:40] or "seoul travel", "seoul palace tickets", "seoul palace hours", "seoul palace night walk"]]})
            return tools.verify_keywords(d["candidates"], post["text"])
        cands = _step(run, "키워드 근거 확인(코드)", kw)
        good = [c for c in cands if c["evidence"]] or cands[:3]
        run["result"]["keywords"] = cands
        kws = [c["keyword"] for c in good][:3]

        feedback = ""
        while True:
            run["round"] += 1

            def mk():
                d = _ai(run, "문구·영상 요청서", f"""{RULES}
키워드(반드시 사용): {kws}
{('이전 검수에서 지적된 것. 모두 고쳐라: ' + feedback) if feedback else ''}
블로그 제목: {title}
블로그 글: {text}
JSON 형식으로만 답한다:
{{"shorts":{{"title":"100자 이하","description":"본문 끝에 해시태그 2~3개","hashtags":["#a","#b"]}},
"instagram":{{"caption":"첫 125자 안에 키워드와 훅"}},"threads":{{"text":"500자 이하"}},
"shots":[{{"no":1,"sec":3,"photo":"어떤 사진을 쓸지","character":"캐릭터 표정/동작","caption":"짧은 영어 자막(첫 컷은 빈칸)"}}] }}
shots는 6~7개, 합계 15~30초.""", _demo_result(title, kws, run["round"]))
                return d
            res = _step(run, "문구·영상 요청서", mk)
            run["result"].update({k: res.get(k) for k in ("shorts", "instagram", "threads", "shots")})
            rv = _step(run, "검수(코드)", lambda: tools.review(res, post["text"], kws))
            run["issues"] = rv["issues"]
            if rv["ok"]:
                _log(run, "검수(코드)", "통과")
                break
            if run["round"] > MAX_ROUNDS:
                _log(run, "루프", "종료", note=f"고침 {MAX_ROUNDS}번 후에도 이슈 {len(rv['issues'])}개 → 사람에게 넘김")
                break
            feedback = "; ".join(rv["issues"])
            _log(run, "루프", "되돌림", note=feedback[:200])

        run["status"] = "waiting_approval"
        _log(run, "사람 승인", "대기")
        _events[run["id"]].wait()
        d = run["decision"]
        run["status"] = "approved" if d["approve"] else "rejected"
        _log(run, "사람 승인", "승인" if d["approve"] else "반려", note=d["reason"])
    except Exception as e:  # noqa: BLE001
        run["status"] = "failed"
        run["error"] = str(e)
        _log(run, "루프", "중단", note=str(e))


def _demo_result(title, kws, rnd):
    k = kws[0] if kws else "seoul palace"
    tag = ["#Seoul", "#Korea"]
    shots = [
        (3, "마당 사진", "땀 뻘뻘", ""), (4, "정자 사진", "달려감", "Shade! Please."), (3, "정자 가까이", "지침", "...still hot."),
        (4, "서양식 돌건물", "반짝이는 눈", "That looks cold."), (4, "건물 정면", "줄 끝에 섬", "Inside needs a reservation."),
        (3, "건물 문 쪽", "몰래 웃으며 새치기", "So I cut the line. (Don't.)"), (4, "가상 카페 화면", "음료 들고 손짓", "Still hot? Come to my virtual café."),
    ]
    return {"shorts": {"title": f"{k.title()}: too hot? Blog has the plan", "description": f"{k} on the blog. jhwlab.com {' '.join(tag)}", "hashtags": tag},
            "instagram": {"caption": f"{k} — I almost melted. Blog has what I wish I knew. Virtual Seoul Café: jhwlab.com"},
            "threads": {"text": f"Too hot for {k}? Read the blog before you go. And if you're done with the sun, my Virtual Seoul Café at jhwlab.com is air-conditioned (it's online)."},
            "shots": [{"no": i + 1, "sec": a, "photo": b, "character": c, "caption": d} for i, (a, b, c, d) in enumerate(shots)]}


def baseline(url, pasted=""):
    """설정 A(기준선): 규칙 없이 한 줄 요청 → 같은 코드 검수·키워드 확인으로 채점한다. 되돌림·승인은 없다."""
    t0 = time.time()
    post = tools.fetch_post(url, pasted)
    prompt = ("Write SNS promo content for this blog post. Answer only in JSON: "
              '{"keywords":["3 search keywords"],"shorts":{"title":"","description":"","hashtags":[]},'
              '"instagram":{"caption":""},"threads":{"text":""},'
              '"shots":[{"no":1,"sec":3,"photo":"","character":"","caption":""}]}\n\n'
              f"Title: {post['title']}\n{post['text'][:7000]}")
    data, usage = llm.call_json(prompt, "baseline", {"keywords": [], "shorts": {}, "instagram": {}, "threads": {}, "shots": []})
    kws = [str(k) for k in data.get("keywords", [])][:3]
    ver = tools.verify_keywords([{"keyword": k, "hook": ""} for k in kws], post["text"]) if kws else []
    rv = tools.review(data, post["text"], kws)
    ok_kw = sum(1 for v in ver if v["evidence"])
    return {"title": post["title"], "setting": "A", "keywords": ver, "kw_evidence": f"{ok_kw}/{len(ver)}",
            "issues": rv["issues"], "n_issues": len(rv["issues"]), "usage": usage,
            "sec": round(time.time() - t0, 1), "result": data}
