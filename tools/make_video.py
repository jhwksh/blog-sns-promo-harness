"""사진 + 크롭 박스로 9:16 쇼츠 영상을 만든다 (무료, ffmpeg 필요).

사용:  python tools/make_video.py output/<slug>/image_request.json [--item shorts-1] [--out 경로.mp4]

입력 규칙 (image_request.json 의 video 항목)
  shots[].source_photo  사진 경로(요청서 기준 폴더 = 요청서가 있는 폴더)
  shots[].sec           컷 길이(초)
  shots[].crop_start / crop_end   {x, y, h}  원본 픽셀. 폭 = h*9/16. 시작→끝으로 부드럽게 이동
  shots[].caption, caption_from   자막 글과 컷 안에서 나타나는 시각(초). 빈 문자열이면 글자 없음
  shots[].overlays[] (선택)  초록(#00FF00) 배경 그림을 사진 위에 얹는다
      image      그림 경로(요청서 기준)
      src        {x,y,w,h} 그림 안에서 쓸 영역(픽셀). 생략하면 전체
      height     화면에 그려질 높이(픽셀, 1080x1920 기준)
      pos / pos_end  {x,y} 발 밑 가운데 좌표(화면 픽셀). pos_end가 있으면 컷 동안 이동
      from       컷 안에서 나타나는 시각(초, 기본 0)
      flip       true면 좌우 반전
실패 규칙
  - 얹을 그림 파일이 없다 / src 영역이 그림 밖이다 → 종료 코드 2
  - 사진 파일이 없다 / 박스가 사진 밖으로 나간다 / 첫 컷에 자막이 있다 → 실행을 멈추고 이유를 출력(종료 코드 2)
  - ffmpeg 를 못 찾는다 → 종료 코드 3
출력: 영상 파일, 컷별 중간 프레임 PNG(검사용), 실행 시간 로그
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_CANDIDATES = [r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"]


def find_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    hits = glob.glob(os.path.join(base, "Gyan.FFmpeg*", "**", "bin", "ffmpeg.exe"), recursive=True)
    return hits[0] if hits else None


def ease(t):  # 부드럽게 시작하고 끝남
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def fail(msg, code=2):
    print("실패:", msg)
    sys.exit(code)


def check(shots, base):
    for s in shots:
        p = os.path.join(base, s["source_photo"])
        if not os.path.exists(p):
            fail(f"컷 {s['no']}: 사진이 없다 {p}")
        iw, ih = Image.open(p).size
        for key in ("crop_start", "crop_end"):
            b = s[key]
            w = b["h"] * 9 / 16
            if b["x"] < 0 or b["y"] < 0 or b["x"] + w > iw + 0.5 or b["y"] + b["h"] > ih + 0.5:
                fail(f"컷 {s['no']} {key}: 박스가 사진({iw}x{ih}) 밖으로 나간다 (x={b['x']}, y={b['y']}, h={b['h']}, w={w:.0f})")
        for o in s.get("overlays", []):
            op = os.path.join(base, o["image"])
            if not os.path.exists(op):
                fail(f"컷 {s['no']}: 얹을 그림이 없다 {op}")
            ow, oh = Image.open(op).size
            sr = o.get("src")
            if sr and (sr["x"] < 0 or sr["y"] < 0 or sr["x"] + sr["w"] > ow or sr["y"] + sr["h"] > oh):
                fail(f"컷 {s['no']}: src 영역이 그림({ow}x{oh}) 밖이다 {sr}")
    if shots[0].get("caption"):
        fail("첫 컷에는 자막을 넣지 않는다")


_sprite_cache = {}


def chroma_key(img):
    """초록 배경을 투명하게 만든다. 가장자리 초록 번짐은 줄인다."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dom = g - np.maximum(r, b)          # 초록이 다른 색보다 얼마나 센가
    alpha = np.clip((90 - dom) * 255 / 60, 0, 255)  # dom>=90 투명, dom<=30 불투명
    out = a.copy()
    spill = dom > 0                     # 남은 초록 번짐 제거
    out[..., 1] = np.where(spill, np.minimum(g, np.maximum(r, b)), g)
    rgba = np.dstack([out.clip(0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def get_sprite(base, o):
    key = (o["image"], json.dumps(o.get("src")), o["height"], bool(o.get("flip")))
    if key in _sprite_cache:
        return _sprite_cache[key]
    im = Image.open(os.path.join(base, o["image"]))
    sr = o.get("src")
    if sr:
        im = im.crop((sr["x"], sr["y"], sr["x"] + sr["w"], sr["y"] + sr["h"]))
    sp = chroma_key(im)
    bbox = sp.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    if bbox:
        sp = sp.crop(bbox)
    nw = max(1, round(sp.width * o["height"] / sp.height))
    sp = sp.resize((nw, o["height"]), Image.LANCZOS)
    if o.get("flip"):
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    _sprite_cache[key] = sp
    return sp


def draw_overlays(frame, base, overlays, t, k):
    for o in overlays:
        if t < o.get("from", 0):
            continue
        sp = get_sprite(base, o)
        p0 = o["pos"]
        p1 = o.get("pos_end", p0)
        x = lerp(p0["x"], p1["x"], k) - sp.width / 2
        y = lerp(p0["y"], p1["y"], k) - sp.height
        frame.paste(sp, (round(x), round(y)), sp)


def draw_caption(img, text, font):
    d = ImageDraw.Draw(img)
    lines = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            trial = (cur + " " + word).strip()
            if d.textlength(trial, font=font) <= W - 140:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    lh = font.size + 14
    y = 1560 - (len(lines) - 1) * lh // 2
    for ln in lines:
        x = (W - d.textlength(ln, font=font)) / 2
        d.text((x, y), ln, font=font, fill="white", stroke_width=5, stroke_fill="black")
        y += lh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("request")
    ap.add_argument("--item", default=None)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    t0 = time.time()
    req = json.load(open(a.request, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.request))
    items = [i for i in req["items"] if i.get("type") == "video"]
    item = next((i for i in items if a.item in (None, i["id"])), None)
    if not item:
        fail("video 항목이 없다")
    shots = item["shots"]
    fps = item.get("fps", 30)
    check(shots, base)

    ff = find_ffmpeg()
    if not ff:
        fail("ffmpeg 를 찾지 못했다", 3)

    out = a.out or os.path.join(base, "images", item["id"] + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    prev_dir = os.path.join(base, "images", "_frames")
    os.makedirs(prev_dir, exist_ok=True)

    font = None
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            font = ImageFont.truetype(f, 54)
            break
    if font is None:
        font = ImageFont.load_default()

    cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = 0
    for s in shots:
        photo = Image.open(os.path.join(base, s["source_photo"])).convert("RGB")
        n = int(round(s["sec"] * fps))
        c0, c1 = s["crop_start"], s["crop_end"]
        cap, cap_from = s.get("caption", ""), s.get("caption_from", 0)
        for i in range(n):
            k = ease(i / max(1, n - 1))
            h = lerp(c0["h"], c1["h"], k)
            x = lerp(c0["x"], c1["x"], k)
            y = lerp(c0["y"], c1["y"], k)
            w = h * 9 / 16
            frame = photo.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))
            if s.get("overlays"):
                draw_overlays(frame, base, s["overlays"], i / fps, k)
            if cap and i / fps >= cap_from:
                draw_caption(frame, cap, font)
            if i == n // 2 or i == n - 1:
                frame.save(os.path.join(prev_dir, f"shot{s['no']}_{'mid' if i == n // 2 else 'end'}.png"))
            proc.stdin.write(frame.tobytes())
        total += n
    proc.stdin.close()
    if proc.wait() != 0:
        fail("ffmpeg 가 실패했다", 3)
    print(json.dumps({"out": out, "frames": total, "seconds": round(total / fps, 2),
                      "size": f"{W}x{H}", "run_sec": round(time.time() - t0, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
