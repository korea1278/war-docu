# EP41 팔미도 등대와 켈로부대(1950) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 지도사 화면 표준 + DocuKit + 롱폼 표준 + 초반 후킹 표준 · 목소리 승현 eleven_v3 · 나레이션 말투 표준 · 새 지도 아이템 beacon(등대) · 보드 raster_lod
import collections
import hashlib
import json
import pathlib
import re
import shutil

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
EP = HERE.name
raw = (HERE / "script.md").read_text(encoding="utf-8")
ACTS = []
for a in raw.split("\n## ")[1:]:
    body = [l for l in a.split("\n")[1:] if l and not l.startswith((">", "#"))]
    ACTS.append([s for l in body for s in re.split(r"(?<=[.?])\s+", l.strip()) if s])


SUBS = [
    ("천구백오십년 구월 십오일", "1950년 9월 15일"), ("천구백오십년 구월 십사일", "1950년 9월 14일"), ("천구백오십년 팔월", "1950년 8월"), ("천구백오십년 여름", "1950년 여름"),
    ("천구백삼년 유월 일일", "1903년 6월 1일"), ("천구백사십구년 유월", "1949년 6월"), ("천구백오십사년 팔월", "1954년 8월"), ("천구백오십칠년", "1957년"),
    ("이천이십년 구월 십오일", "2020년 9월 15일"), ("이천이십일년", "2021년"), ("이천십이년", "2012년"), ("이천이년", "2002년"), ("이천삼년", "2003년"),
    ("구월 십오일 영시", "9월 15일 0시"), ("구월 십오일", "9월 15일"), ("구월 십사일", "9월 14일"), ("구월 십삼일", "9월 13일"), ("구월 십일", "9월 10일"), ("구월 일일", "9월 1일"),
    ("구월 이십팔일", "9월 28일"), ("팔월 십이일", "8월 12일"), ("팔월 이십일", "8월 20일"), ("팔월 말", "8월 말"), ("유월 이십오일", "6월 25일"), ("칠월 초", "7월 초"),
    ("영시 오십 분", "0시 50분"), ("영시 삼십 분", "0시 30분"), ("다섯 시 사십 분", "5시 40분"), ("여섯 시 삼십삼 분", "6시 33분"),
    ("이백육십일 척", "261척"), ("칠만 오천 명", "7만 5천 명"), ("아홉 미터", "9m"), ("칠 노트", "7노트"), ("시속 십삼 킬로미터", "시속 13km"), ("십육 킬로미터", "16km"),
    ("여덟 미터", "8m"), ("칠십 미터", "70m"), ("마흔일곱 해", "47년"), ("쉰세 해", "53년"), ("백 년", "100년"), ("칠십 주년", "70주년"),
    ("천여 명", "1천여 명"), ("백십사 명", "114명"), ("삼백 명", "300명"), ("오십여 명", "50여 명"), ("열일곱 척", "17척"), ("다섯 척", "5척"), ("여섯 척", "6척"), ("네 척", "4척"),
]
def L(say):
    t = say
    for a, b in SUBS:
        t = t.replace(a, b)
    return {"t": t, "say": say} if t != say else say


S = []
CUR = {"act": 0, "i": 0}
NUM = {"n": 0}
PINS = {}


def take(n):
    a = ACTS[CUR["act"]]
    out = a[CUR["i"]:CUR["i"] + n]
    assert len(out) == n, (CUR, n, len(a))
    CUR["i"] += n
    return [L(x) for x in out]


def next_act():
    assert CUR["i"] == len(ACTS[CUR["act"]]), ("남은 문장", CUR, ACTS[CUR["act"]][CUR["i"]:])
    CUR["act"] += 1
    CUR["i"] = 0


def nid():
    return f"s{NUM['n'] + 1:03d}"


def sc(n, visual, **kw):
    i = nid()
    NUM["n"] += 1
    d = {"id": i, "lines": take(n), "visual": visual}
    d.update(kw)
    S.append(d)


def m(fr, to=None, items=None, **kw):
    v = {"type": "map", "from": fr, "to": to or fr, "items": items or []}
    v.update(kw)
    return v


def ai(img, kb="in", pops=None):
    v = {"type": "ai", "img": img, "kb": kb}
    if pops:
        v["pops"] = pops
    return v


# ---------- 화면 업그레이드 2단계 헬퍼 ----------
def C(c, x, h=480, on=None, at=None, flip=False, y=0.9, face=None, prop=None, anim=None):
    d = {"c": c, "x": x, "y": y, "h": h}
    if on:
        d["on"] = on
    else:
        d["at"] = at or 0
    if flip:
        d["flip"] = True
    if face:
        d["face"] = face
    if prop:
        d["prop"] = prop
    if anim:
        d["anim"] = anim
    return d


def pop(kind, x, y, text=None, on=None, at=None, **kw):
    d = {"kind": kind, "x": x, "y": y}
    if text:
        d["text"] = text
    if on:
        d["on"] = on
    else:
        d["at"] = at if at is not None else 0.2
    d.update(kw)
    return d


def stage(chars, pops=None, title=None):
    v = {"type": "stage", "chars": chars, "pops": pops or []}
    if title:
        v["title"] = title
    return v


FILL = {"410": "#f1e4c6", "408": "#e8b6a5", "392": "#e6d9bd", "156": "#dcc9a3"}


def flat(center, span, pins=None, routes=None, labels=None, title=None, pops=None, zoomTo=0.92):
    v = {"type": "flatmap", "center": center, "span": span, "fill": FILL, "pins": pins or [], "routes": routes or [], "labels": labels or [], "zoomTo": zoomTo}
    if title:
        v["title"] = title
    if pops:
        v["pops"] = pops
    return v


def fpin(ll, text, on=None, at=None, flag=None, side="below", color=None):
    d = {"ll": ll, "text": text, "side": side}
    if on:
        d["on"] = on
    else:
        d["at"] = at or 0
    if flag:
        d["flag"] = flag
    if color:
        d["color"] = color
    return d


def route(a, b, label=None, on=None, at=None, bend=0.2, color=None, dash=False, dur=1.4):
    d = {"from": a, "to": b, "bend": bend, "dur": dur}
    if label:
        d["label"] = label
    if on:
        d["on"] = on
    else:
        d["at"] = at or 0
    if color:
        d["color"] = color
    if dash:
        d["dash"] = True
    return d


def reasons(title, items):
    return {"type": "reasons", "title": title, "items": items}


def checklist(title, items):
    return {"type": "checklist", "title": title, "items": items}


def doc(head, rows, stamp="軍 秘", org="국군 제7연대", note="재구성 · 내용 요약"):
    return {"type": "document", "org": org, "head": head, "rows": rows, "stamp": stamp, "note": note}


def text(big, style="yellow", sub=None):
    v = {"type": "text", "big": big, "style": style}
    if sub:
        v.update(sub=sub, subAt=0.4)
    return v


def black(a, b=None):
    v = {"type": "black", "text": a}
    if b:
        v.update(accent=b, accentAt=0.5)
    return v


def cmp(lt, lb, rt, rb, lc="blue", rc="red"):
    return {"type": "compare", "left": {"title": lt, "big": lb, "icon": "none", "color": lc}, "right": {"title": rt, "big": rb, "icon": "none", "color": rc, "at": 0.6}}


def bars(note, items):
    return {"type": "bars", "note": note, "items": items}


def troops(n, keep=None, keepAt=None, side="us", cols=8, title=None, labels=None, vs=None, march=False):
    v = {"type": "troops", "n": n, "cols": cols, "side": side}
    if keep is not None:
        v.update(keep=keep, keepAt=keepAt)
    if title:
        v["title"] = title
    if labels:
        v["labels"] = labels
    if vs:
        v["vs"] = vs
    if march:
        v["march"] = True
    return v


# 사진: 다른 에피소드 스카우트 catalog.json 설명으로 내용·날짜를 확인한 파일만 (미 육군·미 해군·NARA 공개 자료)
PH = json.loads((HERE / "photo_keys.json").read_text(encoding="utf-8"))


def pin(key):
    sid = nid()
    PINS[f"{sid}-photo#0"] = PH[key]["file"]
    return f"{sid}-photo"


def ph(key, pos=None, marks=None):
    v = {"type": "photo", "kb": "in", "q": pin(key)}
    if PH[key].get("tag"):
        v["tag"] = PH[key]["tag"]
    if pos:
        v["pos"] = pos
    if marks:
        v["marks"] = marks
    return v


def plabel(key):
    return PH[key]["label"]


DRAMA = "재연 일러스트"

# 좌표는 개략 (등대·상륙 지점·발동선 항로·물길은 지도 위 위치를 바탕으로 한 근사 — research.md '확인 못 한 것')
P = {
    "palmi": [126.512, 37.358, "팔미도"], "incheon": [126.62, 37.47, "인천항"], "wolmi": [126.597, 37.475, "월미도"], "sowolmi": [126.604, 37.459, "소월미도"],
    "yeongheung": [126.465, 37.255, "영흥도"], "simnipo": [126.49, 37.278, "십리포"], "daebu": [126.585, 37.255, "대부도"], "deokjeok": [126.12, 37.235, "덕적도"],
    "muui": [126.42, 37.39, "무의도"], "seoul": [126.978, 37.566, "서울"], "tokyo": [139.69, 35.69, "도쿄"], "sasebo": [129.72, 33.16, "사세보"],
    "busan": [129.04, 35.1, "부산"], "daegu": [128.6, 35.87, "대구"], "wonsan": [127.44, 39.15, "원산"], "pyongyang": [125.75, 39.03, "평양"],
}
V = {
    "pen": {"center": [127.7, 36.6], "span": 9.5}, "front": {"center": [128.55, 35.72], "span": 4.0}, "gy": {"center": [126.38, 37.32], "span": 1.15},
    "ch": {"center": [126.5, 37.37], "span": 0.45}, "pm": {"center": [126.513, 37.362], "span": 0.18}, "ic": {"center": [126.585, 37.448], "span": 0.2},
    "yh": {"center": [126.49, 37.262], "span": 0.24},
}
P38 = [[124.8, 38.0], [125.8, 38.0], [126.6, 38.0], [127.4, 38.0], [128.2, 38.0], [128.65, 38.0]]
NAK = [[128.37, 36.42], [128.42, 36.1], [128.43, 35.85], [128.36, 35.6], [128.45, 35.38], [128.25, 35.2], [128.05, 35.05]]
NAK_E = [[128.37, 36.42], [128.75, 36.3], [129.05, 36.2], [129.37, 36.1]]
NKP = [[[127.7, 35.6], [128.25, 35.6]], [[127.9, 36.2], [128.35, 36.0]], [[127.6, 35.2], [128.15, 35.2]]]
INV = [[[126.95, 37.9], [127.0, 37.6]], [[126.85, 37.62], [126.64, 37.48]]]
SEA_IN = [[124.9, 36.6], [125.6, 37.1], [126.3, 37.35], [126.6, 37.47]]
TO_SEOUL = [[126.62, 37.47], [126.98, 37.57]]
CUT = [[126.98, 37.57], [127.4, 37.0], [127.9, 36.4]]
RETREAT = [[[128.3, 35.9], [127.9, 36.8]], [[128.2, 35.4], [127.6, 36.2]]]
# 비어수로(서수도) — 팔미도 서쪽을 지나 월미도로 (개략) · 동수도는 참고용 개략
CH = [[126.02, 37.12], [126.2, 37.2], [126.36, 37.27], [126.45, 37.315], [126.497, 37.352], [126.54, 37.405], [126.58, 37.448], [126.597, 37.47]]
EAST = [[126.56, 37.17], [126.565, 37.25], [126.552, 37.32], [126.548, 37.39], [126.58, 37.448]]
FLEET_S = [[126.12, 37.16], [126.2, 37.2], [126.36, 37.27], [126.45, 37.315]]
FLEET_IN = [[126.45, 37.318], [126.48, 37.34], [126.505, 37.365]]
FLEET_PM = [[126.44, 37.31], [126.475, 37.335], [126.497, 37.352], [126.52, 37.38], [126.54, 37.405]]
FLEET_UP = [[126.45, 37.315], [126.497, 37.352], [126.54, 37.405], [126.58, 37.448]]
BOAT_PM = [[126.49, 37.278], [126.5, 37.31], [126.507, 37.345], [126.509, 37.354]]
BOAT_PM2 = [[126.5, 37.33], [126.507, 37.345], [126.509, 37.354]]
CLIMB = [[126.509, 37.354], [126.511, 37.357], [126.512, 37.359]]
ATH = [[126.43, 37.33], [126.495, 37.35]]
JUNKS_NK = [[126.585, 37.262], [126.53, 37.268]]
LEG = [{"icon": "kr", "text": "국군·한국 해군·첩보대"}, {"icon": "nk", "text": "북한군"}, {"icon": "route", "text": "비어수로"}]
SEAV = ("gy", "ch", "pm", "ic", "yh")
LOCK = lambda p, at=0.3, text=None, color=None, on=None: dict({"k": "lock", "p": p, "text": text or P[p][2]}, **({"on": on} if on else {"at": at}), **({"color": color} if color else {}))
badge = lambda p, t, c="#111", at=0.3, dy=-70, on=None: dict({"k": "badge", "p": p, "text": t, "color": c, "dy": dy}, **({"on": on} if on else {"at": at}))
red_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "red", "width": w}, **({"on": on} if on else {"at": at}))
blue_a = lambda path, at=0.3, w=1.0, on=None: dict({"k": "arrow", "path": path, "color": "blue", "width": w}, **({"on": on} if on else {"at": at}))
dash_r = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "red", "dash": True}, **({"on": on} if on else {"at": at}))
dash_b = lambda path, at=0.2, on=None: dict({"k": "arrow", "path": path, "color": "blue", "dash": True}, **({"on": on} if on else {"at": at}))
mark = lambda p, color="red", at=0, text=None, on=None: dict({"k": "marker", "p": p, "color": color}, **({"text": text} if text else {}), **({"on": on} if on else {"at": at}))
unit = lambda p, t, color="red", at=0.1, pulse=False, on=None: dict({"k": "unit", "p": p, "text": t, "color": color}, **({"on": on} if on else {"at": at}), **({"pulse": True} if pulse else {}))
clash = lambda p, at=0.3, size=1.0, on=None: dict({"k": "clash", "p": p, "period": 0.9, "size": size}, **({"on": on} if on else {"at": at}))
shock = lambda pts, at=0.2, period=0.7: {"k": "shock", "pts": pts, "at": at, "period": period}
swarm = lambda path, at=0.1, n=120, width=None: dict({"k": "swarm", "path": path, "at": at, "n": n}, **({"width": width} if width else {}))
line = lambda path, at=0.1, color="#ffd400", on=None: dict({"k": "line", "path": path, "color": color, "glow": True}, **({"on": on} if on else {"at": at}))
radar = lambda p, at=0.2, size=1.0, color="blue", text=None: dict({"k": "radar", "p": p, "at": at, "size": size, "color": color}, **({"text": text} if text else {}))
ring = lambda p, km, text=None, color=None, at=0.2, on=None: dict({"k": "ring", "p": p, "km": km}, **({"text": text} if text else {}), **({"color": color} if color else {}), **({"on": on} if on else {"at": at}))
plane = lambda path, n=6, dur=3.0, at=0.0, size=1.0: {"k": "plane", "path": path, "n": n, "dur": dur, "at": at, "size": size, "color": "#e8eef4"}
SW = lambda at=0: [{"id": "whoosh", "at": at}]
FAR = lambda at=0.1: [{"id": "artillery_far", "at": at}]
PING = lambda at=0.6: [{"id": "ping", "at": at}]
WIND = lambda at=0: [{"id": "wind", "at": at}]
WATER = lambda at=0: [{"id": "water", "at": at}]
HUD = lambda big, sub=None, sub2=None, at=0.0, color=None, count=None, on=None: dict({"big": big}, **({"sub": sub} if sub else {}), **({"sub2": sub2} if sub2 else {}),
                                                                                      **({"on": on} if on else {"at": at}), **({"color": color} if color else {}), **({"count": count} if count is not None else {}))

def clip(source, text, on=None, at=0.2, pos=None, recreated=True):
    d = {"source": source, "text": text}
    if on:
        d["on"] = on
    else:
        d["at"] = at
    if pos:
        d["pos"] = pos
    if recreated:
        d["recreated"] = True
    return d


def phl(key, date=None, title=None, sub=None, kb="in", pos=None):
    """사료 사진 + 하단 제목(lower, 지도사 방식 — 채널 고유 노란 막대 디자인)"""
    v = ph(key, pos=pos)
    v["kb"] = kb
    lw = {"title": title or PH[key]["label"]}
    if date:
        lw["date"] = date
    if sub:
        lw["sub"] = sub
    v["lower"] = lw
    return v


def AI(img, kb="in", title=None, date=None, sub="재연"):
    v = ai(img, kb)
    if title:
        lw = {"title": title}
        if date:
            lw["date"] = date
        if sub:
            lw["sub"] = sub
        v["lower"] = lw
    return v


def punch(t, sub=None, color=None):
    v = {"type": "punch", "text": t}
    if sub:
        v["sub"] = sub
    if color:
        v["color"] = color
    return v





def ship(path, label=None, lc="blue", at=0.0, dur=3.0, smoke=False, sink=None, size=1.0, color=None, on=None):
    if isinstance(path[0], (int, float)):
        path = [path]
    d = {"k": "ship", "path": path, "dur": dur, "size": size, "lc": lc, "heading": 100}
    if on:
        d["on"] = on
    else:
        d["at"] = at
    if label:
        d["label"] = label
    if smoke:
        d["smoke"] = True
    if sink is not None:
        d["sink"] = sink
    if color:
        d["color"] = color
    return d


def W(units, shots=None, title=None, bg="sea", count=None, **kw):
    v = {"type": "weapon", "bg": bg, "units": units}
    if shots:
        v["shots"] = shots
    if title:
        v["title"] = title
    if count:
        v["count"] = count
    v.update(kw)
    return v


def TL(items, title=None):
    v = {"type": "timeline", "items": items}
    if title:
        v["title"] = title
    return v




QUESTION = "261척이 들어올 그 밤\n적진 한복판의 꺼진 등대는\n어떻게 다시 불이 켜졌을까?"
RED = "#c9242c"
YEL = "#ffd400"
CYA = "#4fa3ff"


def M(view, *items, tilt=18, night=False, **kw):
    v = m(view, view, list(items), tilt=tilt, **kw)
    if view in SEAV:
        v["demSea"] = True
    if night:
        v["tone"] = "night"
    return v


PEN = lambda *items, tilt=8, **kw: M("pen", *items, tilt=tilt, **kw)
FR = lambda *items, tilt=14, **kw: M("front", *items, tilt=tilt, **kw)
GY = lambda *items, tilt=18, **kw: M("gy", *items, tilt=tilt, **kw)
CHV = lambda *items, tilt=22, **kw: M("ch", *items, tilt=tilt, **kw)
PM = lambda *items, tilt=26, **kw: M("pm", *items, tilt=tilt, **kw)
IC = lambda *items, tilt=22, **kw: M("ic", *items, tilt=tilt, **kw)
YH = lambda *items, tilt=24, **kw: M("yh", *items, tilt=tilt, **kw)

KC = "#e3e9ef"   # 한국 군함
UC = "#eef3f8"   # 미·영 군함 (밤 지도에서도 보이게 밝게)
BT = "#d9d2b8"   # 발동선·고깃배
JK = "#b0553a"   # 북한군 고깃배
K = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=KC, **kw)
US = lambda path, label=None, at=0.0, dur=3.0, size=1.45, **kw: ship(path, label, "blue", at, dur, color=UC, size=size, **kw)
BO = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=BT, size=0.5, **kw)
NJ = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "red", at, dur, color=JK, size=0.5, **kw)
CHL = lambda at=0.1, on=None: line(CH, at, "#7fd3ff", on=on)
EASTL = lambda at=0.1, on=None: line(EAST, at, "#9fb7c9", on=on)


def BC(at=0.0, dark=False, text=None, on=None, size=1.0):
    d = {"k": "beacon", "p": "palmi", "size": size}
    if dark:
        d["dark"] = True
    if text:
        d["text"] = text
    if on:
        d["on"] = on
    else:
        d["at"] = at
    return d


def FLT(path=FLEET_PM, n=3, at=0.0, dur=5.0, step=0.5):
    """불 끈 군함 대열 — 첫 프레임부터 보이게 같은 길을 뒤로 조금씩 물려서 동시에 출발"""
    sp = 0.03 * step / 0.5
    return [US([[x - sp * i, y - sp * 0.8 * i] for x, y in path], None, 0.0, dur) for i in range(n)]


def RS(n_on, on=None):
    """답 카드 4가지 — n_on번째(1~4)를 on 단어에 띄우고 그 앞은 이미 표시 (0이면 전부 번호만)"""
    names = ["보름 먼저 들어간 사람들", "미리 확인해 둔 등대", "물때에 맞춘 약속", "이름 없는 손들"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("불이 켜진 4가지 이유", items)


def Q3(n_on, on=None):
    """6막 의문 3가지"""
    names = ["그 밤 등대에 누가 있었나", "나사못", "교전"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("세 가지 의문 · 주간경향 2021", items)


def P3(n_on, on=None):
    """1막 인천 바다의 세 가지 문제"""
    names = ["물때 · 9m 안팎", "물살 · 썰물 7노트", "물길 · 좁고 굽은 비어수로"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("인천 바다의 세 가지 문제", items)


SRC = {"wk": [1], "clark": [2], "trudy": [3], "dong": [4], "iala": [5], "iala2": [6], "arch": [7], "field": [8], "klo": [9], "klo2": [10], "arsof": [11],
       "seoul": [12], "rfa": [13], "nhhc": [14], "lim": [15], "inchon": [16], "aks": [17], "cia": [18], "tide": [19], "wk_clark": [1, 2], "time": [2, 4, 7]}
NIGHT = {"night": True}

# ===== 콜드 오프닝 =====
sc(1, CHV(CHL(0.1), BC(0, dark=True), **NIGHT), date="1950. 9. 15", clock="00:00 무렵", legend=LEG, src=SRC["field"],
   hook={"hud": [HUD("1950. 9. 15", "인천 앞바다", "자정 무렵", count=False)]}, sfx=WATER(0))
sc(1, AI("strait_night", title="어둠 속을 나아가는 군함들", date="1950. 9. 15", sub="재연"), label=DRAMA)
sc(1, CHV(CHL(0), BC(0, dark=True), *FLT(FLEET_IN, 3, 0.1, 6), **NIGHT), src=SRC["field"])
sc(1, CHV(CHL(0), BC(0, dark=True), *FLT(FLEET_IN, 2, 0, 6), BO([[126.2, 37.2], [126.4, 37.29]], None, 0.6, 6), BO([[126.15, 37.18], [126.36, 37.27]], None, 0.9, 6), **NIGHT))
sc(1, CHV(CHL(0.1), BC(0, dark=True), LOCK("incheon", 0.5, "인천으로 가는 좁은 물길"), **NIGHT), src=SRC["field"])
sc(1, AI("mudflat_vast", title="물이 빠지면 드러나는 갯벌과 물골", sub="재연"), label=DRAMA, hook={"hud": [HUD("약 7노트", "썰물 때 물살", "미 해군 공간사", on="물살", color=RED)]}, src=SRC["field"])
sc(1, PM(BC(0, dark=True), LOCK("palmi", 0.3, "작은 섬 하나"), **NIGHT), sfx=WIND(0))
sc(1, AI("lighthouse_dark", title="섬 꼭대기의 낡은 등대", sub="재연"), label=DRAMA)
sc(1, PM(BC(0, dark=True, text="꺼진 등대"), **NIGHT), src=SRC["seoul"])
sc(1, CHV(CHL(0), BC(0, dark=True), unit("incheon", "북한군", "red", 0.1), unit("muui", "적의 바다", "red", 0.4), **NIGHT))
sc(1, PM(BC(on="불이 켜집니다", text="팔미도 등대"), **NIGHT), sfx=PING(0.8))
sc(1, AI("fleet_beam", title="어둠 속에 나타난 불빛", sub="재연"), label=DRAMA)
sc(2, stage([C("us_point", 0.38, 520, at=0.05, face="sparkle", prop="officer", anim="bounce")], [pop("bubble", 0.66, 0.28, "저 불빛을 보고 간다!", at=0.1), pop("ex", 0.6, 0.55, at=0.5)]))
sc(1, PM(BC(0), badge("palmi", "팔미도", "#7a5a00", 0.2, -110), *FLT(FLEET_PM, 2, 0.2, 6), **NIGHT))
sc(1, phl("inchon_transport", "1950. 9", "인천 남서쪽 바다의 수송선단"), hook={"hud": [HUD("261척", "인천 상륙 함대", "1950. 9. 15", on="이백육십일", color=YEL)]}, src=SRC["inchon"])
sc(1, phl("first_wave", "1950. 9. 15", "해안으로 향하는 첫 상륙정 · 인천상륙작전"))
sc(1, punch("누가 · 어떻게 켰을까?", "적진 한복판의 꺼진 등대"))
sc(1, PM(BC(0, dark=True), BO(BOAT_PM2, None, 0.1, 4), badge("palmi", "켈로부대?", "#2e66d8", 0.5, -110), **NIGHT), src=SRC["arch"])
sc(1, CHV(CHL(0), BC(0, dark=True), badge("palmi", "엇갈리는 기록", "#111", 0.3, -100), **NIGHT))
sc(1, PM(BC(0), **NIGHT), clip=clip("점등 시각 · 기록마다", "자정 · 0시 30분\n[[0시 50분]]", at=0.2, recreated=False), src=SRC["time"])
sc(1, AI("lamp_room_dark", title="빠진 나사못 하나?", sub="재연"), label=DRAMA, src=SRC["wk"])
sc(1, black(" ", "과연 사실이었을까?"))
sc(1, PM(BC(0, dark=True), badge("palmi", "질문 하나", "#111", 0.3, -110), **NIGHT))
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, {"type": "titlecard", "title": "팔미도 등대와 켈로부대", "sub": "261척의 길을 밝힌 불빛 · 1950", "at": 0, "q": pin("rowan")}, flash=True)
next_act()

# ===== 제1막 가장 나쁜 바다 =====
sc(1, {"type": "globe", "from": [138, 35], "to": [132, 36], "route": [[139.69, 35.69], [126.62, 37.47]], "on": "도쿄의", "dur": 3,
       "pins": [{"ll": [139.69, 35.69], "text": "도쿄 · 유엔군 사령부"}, {"ll": [126.62, 37.47], "text": "인천", "at": 1.5}]}, chapter={"num": "제1막", "title": "가장 나쁜 바다"}, date="1950. 8")
sc(1, FR(line(NAK, 0.1, CYA), line(NAK_E, 0.1, CYA), *[red_a(a, 0.2 + 0.1 * i) for i, a in enumerate(NKP)]), legend=LEG)
sc(1, phl("macarthur_plan", "1950. 8", "도쿄에서 인천 상륙을 논의하는 맥아더 장군"))
sc(1, PEN(line(NAK, 0, CYA), line(NAK_E, 0, CYA), blue_a(SEA_IN, 0.1, 1.2), blue_a(TO_SEOUL, 0.5), dash_b(CUT, 0.8)))
sc(1, doc("작전계획 100-B · 크로마이트", ["상륙 지점 · 인천", "상륙 날짜 · 9월 15일"], stamp="極 秘", org="유엔군 사령부", note="재구성 · 내용 요약"), date="1950. 8. 12", src=SRC["wk"])
sc(1, GY(LOCK("incheon", 0.2, "상륙 날짜 9월 15일")), hook={"hud": [HUD("9. 15", "상륙 날짜", on="구월 십오일")]}, src=SRC["wk"])
sc(1, stage([C("us_shrug", 0.4, 500, at=0.05, face="worried", prop="officer", anim="shake")], [pop("bubble", 0.68, 0.3, "하필 인천이라니…", at=0.2)]))
sc(1, GY(CHL(0.1), mark("incheon", "red", 0), badge("incheon", "가장 나쁜 바다", RED, 0.3, -80)))
sc(1, P3(1, "물때"))
sc(1, phl("lst_lowtide", "1950. 9. 16", "썰물에 갯벌 위로 드러난 상륙함들 · 인천"), hook={"hud": [HUD("약 9m", "밀물·썰물 차이", "미 해군 기록 29~31피트", on="아홉 미터", color=RED)]}, src=SRC["clark"])
sc(1, GY(mark("wolmi", "red", 0), ring("wolmi", 5, "갯벌 최대 약 5km", YEL, 0.3)), src=SRC["clark"])
sc(1, IC(mark("wolmi", "red", 0), LOCK("wolmi", 0.3, "물이 가장 높을 때만")), clip=clip("상륙정의 조건", "바닷물이 [[가장 높이]]\n차오르는 몇 시간", at=0.4))
sc(1, IC(mark("wolmi", "red", 0), LOCK("wolmi", 0.2, "큰 물때를 노려라")), hook={"hud": [HUD("9. 15", "한 달에 며칠뿐인 큰 물때", on="구월 십오일", color=YEL)]}, src=SRC["tide"])
sc(1, P3(2, "물살"))
sc(1, CHV(CHL(0.1), *FLT(FLEET_PM, 1, 0.2, 6)), hook={"hud": [HUD("약 7노트", "썰물 때 물살", "미 해군 공간사", on="칠 노트", color=RED)]}, src=SRC["field"])
sc(1, bars("빠르기 비교 (km/h)", [{"label": "가볍게 뛰는 사람", "value": 10, "display": "약 10", "color": "dark", "at": 0.1}, {"label": "썰물 물살", "value": 13, "display": "약 13", "color": "blue", "at": 0.5}]), src=SRC["field"])
sc(1, CHV(CHL(0), US([[126.47, 37.33], [126.5, 37.345], [126.535, 37.33]], "큰 배도 밀려난다", 0.1, 4), dash_r([[126.46, 37.36], [126.53, 37.31]], 0.0, on="옆구리를")))
sc(1, P3(3, "물길"))
sc(1, GY(CHL(0.1), EASTL(0.6), LOCK("incheon", 0.3, "인천항")), src=SRC["field"])
sc(1, GY(CHL(0), badge([126.36, 37.27], "비어수로", "#2e66d8", 0.2, -60), EASTL(0)), src=SRC["field"])
sc(1, GY(CHL(0), badge([126.36, 37.27], "비어수로 · 날치가 나는 물길", "#2e66d8", 0.2, -60)))
sc(1, CHV(CHL(0.1), mark([126.47, 37.31], "red", 0.3, "모래톱"), mark([126.53, 37.39], "red", 0.5, "암초")))
sc(1, CHV(CHL(0)), clip=clip("미군 참모의 말 (요지)", "날치처럼 [[날지 않으면]]\n지나가기 힘든 길", at=0.2), src=SRC["field"])
sc(1, CHV(CHL(0), dash_r([[126.42, 37.3], [126.47, 37.33], [126.44, 37.36], [126.5, 37.38]], 0.2)))
sc(1, CHV(CHL(0), *FLT(FLEET_PM, 2, 0.1, 6), **NIGHT), clock="밤")
sc(1, CHV(CHL(0), *FLT(FLEET_IN, 2, 0.1, 6), **NIGHT), clip=clip("9월 15일 시간표", "자정 무렵 물길 진입\n06:30 [[월미도 상륙]]", on="월미도를", recreated=False), src=SRC["field"])
sc(1, CHV(CHL(0), *FLT(FLEET_PM, 3, 0, 6, 0.7), badge([126.45, 37.31], "불빛 하나 없는 밤", "#111", 0.3, -60), **NIGHT))
sc(1, stage([C("us_idle", 0.4, 500, at=0.05, face="worried+sweat", prop="glasses", anim="tilt")], [pop("bubble", 0.68, 0.3, "앞이 안 보여!", at=0.2), pop("label", 0.68, 0.62, "전조등 끄고 산길 운전", at=0.5)]))
sc(1, AI("helm_hands", title="뱃사람이 가장 먼저 찾는 것", sub="재연"), label=DRAMA)
sc(1, PM(BC(on="등대였죠", text="등대"), **NIGHT))
sc(1, CHV(CHL(0), BC(on="등대가", size=0.9), LOCK("palmi", 0.6, "물길 한가운데")))
sc(1, AI("palmi_dusk", title="팔미도 등대", sub="재연"), label=DRAMA, src=SRC["arch"])
sc(1, CHV(CHL(0), BC(0, dark=True), unit("incheon", "북한군", "red", 0.2), badge("palmi", "적의 바다 한복판", RED, 0.4, -100), **NIGHT))
sc(1, punch("이 등대는 어떤 등대였을까?"))
next_act()

# ===== 제2막 마흔일곱 살 등대 =====
sc(1, CHV(mark("incheon", "blue", 0), dash_b([[126.62, 37.47], [126.512, 37.358]], 0.3), BC(0.2, dark=True)), chapter={"num": "제2막", "title": "마흔일곱 살 등대"}, date="1903 → 1950",
   hook={"hud": [HUD("약 16km", "인천항 ↔ 팔미도", "국가기록원", on="십육 킬로미터")]}, src=SRC["arch"])
sc(1, PM(LOCK("palmi", 0.2, "섬 두 개가 이어진 모양")), src=SRC["aks"])
sc(1, PM(BC(on="유월 일일", text="1903. 6. 1 첫 점등")), date="1903. 6. 1", src=SRC["aks"])
sc(1, AI("lighthouse_day", title="우리 땅의 첫 근대식 등대", date="1903", sub="재연"), label=DRAMA, src=SRC["iala"])
sc(1, GY(*[K([[125.9 + 0.1 * i, 37.1 + 0.03 * i], [126.497, 37.352], [126.6, 37.46]], None, 0.3 * i, 6, size=0.6) for i in range(4)], LOCK("incheon", 0.2, "문을 연 인천항")))
sc(1, GY(LOCK("incheon", 0.1, "개항장 인천")), clip=clip("국제항로표지협회 (요지)", "등대 건설 자금 =\n[[대한제국 관세]]", at=0.3, recreated=False), src=SRC["iala2"])
sc(1, bars("높이 비교 (m)", [{"label": "팔미도 옛 등대", "value": 7.9, "display": "7.9m", "color": "blue", "at": 0.1}, {"label": "아파트 3층", "value": 9, "display": "약 9m", "color": "dark", "at": 0.5}]), src=SRC["iala"])
sc(1, {"type": "profile", "pts": [[0, 0], [0.12, 0], [0.2, 8], [0.3, 30], [0.4, 55], [0.46, 66], [0.5, 71], [0.55, 64], [0.62, 45], [0.72, 22], [0.82, 6], [0.9, 0], [1, 0]],
       "grid": [20, 40, 60], "marks": [{"x": 0.5, "text": "등대 · 해발 약 71m", "style": "yellow", "at": 0.3, "lift": 120}], "left": "바다", "right": "바다", "title": "팔미도 단면",
       "note": "지형 단면 모식도 (높이 과장)"}, src=SRC["iala"])
sc(1, PM(BC(0.2, text="콘크리트·돌로 지은 탑")), src=SRC["arch"])
sc(1, CHV(CHL(0.1), BC(0)), hook={"hud": [HUD("47년", "1903 → 1950", "밤마다 배들을 이끈 세월", on="마흔일곱", color=YEL)]})
sc(1, CHV(CHL(0.1), BC(0.1), K(FLEET_UP, None, 0.3, 6, size=0.7)))
sc(1, CHV(CHL(0), BC(0), badge("palmi", "인천항의 현관등", "#7a5a00", 0.3, -100)))
sc(1, PM(BC(0, dark=True, text="꺼진 현관등")), date="1950. 6. 25")
sc(1, PEN(line(P38, 0.1, "#ff6a5a"), *[red_a(a, 0.2 + 0.3 * i) for i, a in enumerate(INV)], mark("incheon", "red", 0.8)), date="1950. 7")
sc(1, CHV(BC(0, dark=True, text="켜지 않은 등대"), unit("incheon", "북한군", "red", 0.2)), src=SRC["seoul"])
sc(1, stage([C("nk_shrug", 0.4, 500, at=0.05, face="smug", prop="nkcap", anim="tilt")], [pop("bubble", 0.68, 0.3, "켜 봐야 남 좋은 일", at=0.2)]))
sc(1, CHV(BC(0, dark=True), US(ATH, None, 0.2, 4)), date="1950. 8")
sc(1, CHV(BC(0, dark=True), US(ATH, "애서배스칸 · 캐나다 구축함", 0, 4)), src=SRC["field"])
sc(1, GY(mark("deokjeok", "blue", 0.1), mark("yeongheung", "blue", 0.3), BC(0.5, dark=True), badge("deokjeok", "지난 편 · 8. 18 덕적도", "#2e66d8", 0.2, -60)))
sc(1, PM(BC(0, dark=True), BO(BOAT_PM2, None, 0.1, 3), badge("palmi", "무선 장비 파괴", RED, 0.4, -110)), date="1950. 8. 20", src=SRC["field"])
sc(1, PM(BC(0, dark=True), radar("palmi", 0.2, 0.6, "red", "감시 초소로 쓸 수 없게")))
sc(1, PM(BC(0, dark=True, text="불 꺼진 탑"), **NIGHT), date="1950 여름")
sc(1, GY(CHL(0.1), BC(0.3, dark=True, size=0.8), LOCK("incheon", 0.5, "9월 15일 상륙")), clip=clip("사령부의 셈법", "꺼진 등대가\n[[다시 필요하다]]", at=0.8), date="1950. 8. 12")
sc(1, CHV(CHL(0.1), BC(0, dark=True), LOCK("palmi", 0.4, "다시 필요해진 등대")))
sc(2, stage([C("us_point", 0.62, 520, at=0.05, face="worried", prop="officer", flip=True, anim="tilt")], [pop("q", 0.32, 0.28, at=0.1), pop("bubble", 0.3, 0.55, "그날 밤에만 딱 맞춰?", at=0.3)]))
sc(2, CHV(CHL(0), BC(0, dark=True), *FLT(FLEET_IN, 2, 0.1, 6), **NIGHT), clip=clip("점등 시각의 딜레마", "너무 일찍 → 적이 눈치\n너무 늦게 → [[길을 잃는다]]", at=0.3))
sc(1, CHV(CHL(0), BC(0, dark=True), dash_b([[126.47, 37.25], [126.509, 37.354]], 0.2), LOCK("palmi", 0.6, "정해진 시각에 불을"), **NIGHT))
sc(1, CHV(CHL(0), BC(0, dark=True), BO([[126.47, 37.26], [126.5, 37.31], [126.509, 37.354]], None, 0.2, 5), **NIGHT))
next_act()

# ===== 제3막 이름을 숨긴 부대 =====
sc(1, text("켈로부대", "yellow", "미 극동군사령부 소속 한국인 첩보부대"), chapter={"num": "제3막", "title": "이름을 숨긴 부대"}, date="1949. 6", src=SRC["klo"])
sc(2, PEN(line(P38, 0, "#ff6a5a"), mark("seoul", "blue", 0.1)), clip=clip("켈로", "영어 머리글자 그대로\n[[주한 연락처]]", at=0.3), src=SRC["klo2"])
sc(1, stage([C("kr_shrug", 0.4, 500, at=0.05, face="smug", prop="glasses", anim="bounce")], [pop("bubble", 0.68, 0.3, "그냥 연락 사무소예요", at=0.2)]))
sc(1, PEN(line(P38, 0, "#ff6a5a"), dash_b([[126.98, 37.6], [126.2, 38.7]], 0.2), badge("seoul", "이름은 연락 사무소 · 속은 첩보 부대", "#111", 0.4, -70)), src=SRC["klo2"])
sc(1, {"type": "globe", "from": [138, 35], "to": [131, 37], "route": [[139.69, 35.69], [126.98, 37.57]], "on": "도쿄의", "dur": 3,
       "pins": [{"ll": [139.69, 35.69], "text": "도쿄 · 정보참모부"}, {"ll": [126.98, 37.57], "text": "서울 · 켈로", "at": 1.5}]}, src=SRC["klo"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), dash_b([[126.98, 37.57], [125.6, 36.6]], 0.2), badge("seoul", "1949 · 미군 철수", "#111", 0.4, -70)))
sc(1, PEN(line(P38, 0, "#ff6a5a"), dash_b([[125.75, 39.03], [126.9, 37.65]], 0.1), dash_b([[127.44, 39.15], [127.0, 37.7]], 0.3), badge("seoul", "북한 출신 젊은이들", "#2e66d8", 0.5, -70)), src=SRC["klo2"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), dash_b([[126.98, 37.6], [126.3, 38.6]], 0.1), dash_b([[127.1, 37.7], [127.4, 38.9]], 0.4), LOCK("pyongyang", 0.6, "몰래 북으로")))
sc(2, PEN(line(P38, 0, "#ff6a5a"), dash_b([[126.98, 37.6], [126.5, 38.5]], 0.1)), clip=clip("켈로 대원의 신분", "계급도 군번도 없는\n[[미군 고용 민간인]]", at=0.3, recreated=False), src=SRC["klo2"])
sc(1, AI("junk_night", title="적진으로 들어가는 사람들", sub="재연"), label=DRAMA)
sc(1, PEN(line(P38, 0, "#ff6a5a"), mark("seoul", "blue", 0), badge("seoul", "사실상 유일한 사람 정보망", "#2e66d8", 0.3, -70)), src=SRC["arsof"])
sc(1, text("최규봉", "dark", "켈로부대 작전 지휘관 · 원산 출신"), src=SRC["cia"])
sc(1, PEN(mark("wonsan", "blue", 0.1), dash_b([[127.44, 39.15], [126.98, 37.6]], 0.3), mark("seoul", "blue", 0.6)), src=SRC["cia"])
sc(1, stage([C("kr_salute", 0.4, 520, at=0.05, face="determined", anim="bounce")], [pop("label", 0.68, 0.32, "켈로 작전 지휘관", at=0.3)]))
sc(1, PEN(mark("seoul", "blue", 0), badge("seoul", "최규봉 · 뒤에서 다시", "#111", 0.3, -70)))
sc(1, flat([134, 34], 22, pins=[fpin([139.69, 35.69], "도쿄 · 맥아더 사령부", at=0.2, side="below")], title="또 한 사람"))
sc(1, text("유진 클라크 대위", "dark", "미 해군 · 맥아더 사령부 지리 부서"), src=SRC["clark"])
sc(1, TL([{"date": "수병", "text": "이등 수병으로 입대", "at": 0.1}, {"date": "부사관", "text": "서기 부사관", "at": 0.6}, {"date": "2차 대전", "text": "장교 임관", "on": "장교까지"}], "클라크의 길"), src=SRC["clark"])
sc(1, flat([130, 30], 22, pins=[fpin([127.68, 26.21], "오키나와 상륙", on="오키나와", side="below")], title="태평양 전쟁"), src=SRC["clark"])
sc(1, GY(CHL(0.1), mark("incheon", "red", 0.2)), clip=clip("8월 말 · 클라크에게", "상륙 전 인천 앞바다로\n[[비밀 임무]]", at=0.3), date="1950. 8 말", src=SRC["clark"])
sc(1, GY(dash_b([[125.8, 37.05], [126.465, 37.255]], 0.2), LOCK("incheon", 0.5, "직접 들어가 살펴라")))
sc(1, GY(CHL(0.1), LOCK("incheon", 0.2, "인천 앞바다")), clip=clip("작전 이름", "[[트루디 잭슨]]\n상륙 전 비밀 정찰", at=0.4), src=SRC["trudy"])
sc(2, stage([C("us_salute", 0.22, 470, at=0.05, face="determined", prop="officer"), C("kr_point", 0.52, 450, at=0.3, prop="glasses"), C("kr_idle", 0.8, 450, at=0.5, flip=True, face="determined")],
            [pop("label", 0.22, 0.2, "클라크", at=0.1), pop("label", 0.52, 0.2, "연정 · 전 해군 대위", on="연정과"), pop("label", 0.8, 0.2, "계인주 · 전 방첩대 대령", on="계인주였죠")], title="트루디 잭슨 팀"), src=SRC["clark"])
sc(1, GY(unit("yeongheung", "섬 청년", "blue", 0.5), unit([126.3, 37.2], "켈로 대원", "blue", on="켈로 대원들과")), src=SRC["wk"])
sc(1, GY(BO([[125.9, 37.1], [126.3, 37.2], [126.465, 37.255]], None, 0.1, 5), unit("incheon", "북한군", "red", 0.3), unit("daebu", "북한군", "red", 0.5)))
sc(1, GY(BO([[125.9, 37.1], [126.3, 37.2], [126.465, 37.255]], None, 0.1, 5), unit("incheon", "북한군", "red", 0), badge("yeongheung", "아찔한 계획", RED, 0.4, -70), **NIGHT))
sc(3, stage([C("us_shrug", 0.62, 500, at=0.05, face="coldsweat", prop="officer", flip=True, anim="shake")], [pop("bubble", 0.3, 0.28, "붙잡히면 끝이다", at=0.05), pop("bubble", 0.3, 0.55, "상륙 날짜까지…", on="새어")]))
sc(1, GY(BO([[125.9, 37.1], [126.3, 37.2]], None, 0, 4)), clip=clip("작전 원칙", "처음부터 끝까지\n[[비밀]]", at=0.2))
sc(1, flat([128, 35], 9, pins=[fpin([129.72, 33.16], "사세보", at=0, side="below"), fpin([126.0, 37.15], "덕적도 남서쪽", at=1.2, side="below")],
            routes=[route([129.72, 33.16], [125.6, 34.3], None, at=0.2, bend=0.15), route([125.6, 34.3], [126.0, 37.15], "영국 군함으로", at=1.0, bend=0.1)], title="서해로"), src=SRC["clark"])
sc(1, GY(K([[126.3, 36.95], [126.0, 37.15]], "삼각산함", 0.1, 4), US([[125.6, 36.9], [125.95, 37.13]], "영국 군함", 0.1, 4)), date="1950. 9. 1", src=SRC["clark"], hudCta={"at": 0.1, "dur": 5})
next_act()

# ===== 제4막 영흥도의 보름 =====
sc(1, YH(LOCK("yeongheung", 0.2, "영흥도"), BO([[126.42, 37.22], [126.49, 37.276]], None, 0.1, 4)), chapter={"num": "제4막", "title": "영흥도의 보름"}, date="1950. 9. 1", src=SRC["clark"])
sc(1, GY(mark("deokjeok", "blue", 0.1), mark("yeongheung", "blue", 0.2), badge("yeongheung", "8. 20 탈환 · 지난 편", "#2e66d8", 0.4, -70)))
sc(1, phl("navy_703", "1950. 12", "한국 해군 703함 승조원들 (참고)"))
sc(1, YH(unit("simnipo", "클라크 기지", "blue", 0.2, pulse=True)), src=SRC["clark"])
sc(1, YH(unit("simnipo", "클라크 기지", "blue", 0), unit("yeongheung", "섬 방위대 114명", "blue", 0.5)), hook={"hud": [HUD("1천여 명", "클라크를 도운 섬 주민", on="천여 명", color=YEL)]}, src=SRC["clark"])
sc(1, YH(*[BO([[126.49 + 0.012 * i, 37.278 + 0.004 * i]], None, 0.1 * i) for i in range(5)], badge("simnipo", "고깃배 5척 · 작은 배 4척", "#2e66d8", 0.6, -80)), src=SRC["clark"])
sc(1, CHV(*[BO([[126.49, 37.28], [126.5 + 0.02 * i, 37.34 + 0.03 * i]], None, 0.2 * i, 4) for i in range(3)], **NIGHT))
sc(1, CHV(CHL(0), mark([126.53, 37.39], "red", 0.2, "기뢰?"), mark([126.585, 37.46], "red", 0.4, "포대?"), mark([126.42, 37.39], "red", 0.6, "포대?"), **NIGHT), src=SRC["clark"])
sc(1, IC(BO([[126.55, 37.42], [126.59, 37.47]], None, 0.1, 4), LOCK("wolmi", 0.5, "직접 정찰"), **NIGHT), src=SRC["clark"])
sc(1, phl("seawall", "1950. 9. 15", "인천 해안 방벽을 넘는 미 해병대"), src=SRC["nhhc"])
sc(1, PM(BC(0, dark=True), LOCK("palmi", 0.3, "등대도 빼놓지 않았다")))
sc(1, CHV(BC(0.1, dark=True), mark("sowolmi", "blue", 0.4, "소월미도 표지")), src=SRC["clark"])
sc(1, CHV(BC(0, dark=True), BO(BOAT_PM, None, 0.1, 5), **NIGHT), date="1950. 9. 10", clock="밤", src=SRC["seoul"])
sc(1, AI("climb_night", title="산꼭대기 등대로", date="1950. 9. 10", sub="재연"), label=DRAMA, src=SRC["rfa"])
sc(1, PM(BC(0, dark=True, text="등대 안을 살피다"), **NIGHT))
sc(1, checklist("9월 10일 등대 점검", [{"text": "렌즈 · 멀쩡", "at": 0.1}, {"text": "등 · 멀쩡", "at": 0.5}, {"text": "전선 · 끊어짐", "at": 0.9, "bad": True}]), src=SRC["seoul"])
sc(1, PM(BC(0, dark=True)), clip=clip("서울신문 2006 (요지)", "전선이 끊어졌을 뿐\n[[나머지는 멀쩡]]", at=0.2, recreated=False), src=SRC["seoul"])
sc(1, PM(BC(0, dark=True), badge("palmi", "쓰지 않아서 멀쩡", "#2e66d8", 0.3, -110)), src=SRC["seoul"])
sc(3, stage([C("kr_point", 0.32, 480, at=0.05, face="sparkle", prop="glasses", anim="bounce"), C("us_idle", 0.7, 480, at=0.2, flip=True, face="smug", prop="officer")],
            [pop("bubble", 0.32, 0.22, "이거면 된다!", at=0.05), pop("bubble", 0.7, 0.22, "그날 밤 켤 수 있어", on="그날 밤")]), src=SRC["field"])
sc(1, GY(unit("simnipo", "클라크 일행", "blue", 0), dash_b([[126.49, 37.28], [127.1, 37.0]], 0.2), badge([126.9, 37.05], "도쿄로 보고", "#2e66d8", 0.5, -40)), src=SRC["wk"])
sc(2, doc("팔미도 등대 점등", ["9월 15일 0시", "팔미도 등대를 켜라"], stamp="極 秘", org="유엔군 사령부", note="재구성 · 요지 (주간경향 2021)"), src=SRC["wk"])
sc(1, CHV(CHL(0), BC(0, dark=True), *FLT(FLEET_IN, 2, 0.1, 6), **NIGHT), clock="00:00", src=SRC["wk"])
sc(1, phl("toledo", "1950. 9", "인천을 포격하는 미 순양함"))
sc(1, phl("wolmi_bombard", "1950. 9. 13", "월미도를 포격하는 미 구축함들"), date="1950. 9. 13", src=SRC["nhhc"])
sc(1, phl("wolmi_pre", "1950. 9. 13", "포격을 받는 월미도"), src=SRC["nhhc"])
sc(1, YH(unit("simnipo", "섬에 남은 사람들", "blue", 0.1), red_a([[126.585, 37.26], [126.5, 37.262]], 0.4)))
sc(1, YH(*[NJ(p, None, 0.1 + 0.2 * j, 4) for j, p in enumerate([JUNKS_NK, [[126.59, 37.245], [126.53, 37.25]]])], clash([126.53, 37.258], 0.8)), src=SRC["clark"])
sc(1, YH(unit("yeongheung", "해군 첩보대", "blue", 0), *[red_a([[a, b], [126.47, 37.256]], 0.2 + 0.1 * j) for j, (a, b) in enumerate([(126.53, 37.27), (126.5, 37.22), (126.42, 37.24)])]),
   date="1950. 9. 14", clock="새벽", src=SRC["lim"])
sc(1, black("임병래 중위 · 홍시욱 하사", "1950. 9. 14 · 영흥도"), src=SRC["lim"])
sc(1, YH(badge("yeongheung", "상륙 작전을 지키려고", "#111", 0.3, -70), **NIGHT), src=SRC["lim"])
sc(1, AI("evac_junks", title="섬을 떠나는 주민들", date="1950. 9. 14", sub="재연"), label=DRAMA, hook={"hud": [HUD("300명", "피신한 섬 주민", "고깃배 17척", on="삼백", color=YEL)]}, src=SRC["clark"])
sc(1, PM(BC(0, dark=True)), hook={"hud": [HUD("D-1", "상륙 하루 전", "1950. 9. 14", count=False)]})
sc(1, PM(BC(0, dark=True), LOCK("palmi", 0.3, "남은 일 하나"), **NIGHT))
sc(1, CHV(BC(0, dark=True), BO(BOAT_PM, None, 0.2, 5), **NIGHT), src=SRC["clark"])
next_act()

# ===== 제5막 자정의 불빛 =====
sc(1, CHV(CHL(0.1), BC(0, dark=True), **NIGHT), chapter={"num": "제5막", "title": "자정의 불빛"}, date="1950. 9. 14", clock="밤", legend=LEG)
sc(1, PM(BC(0, dark=True), BO(BOAT_PM2, None, 0.1, 5), **NIGHT), sfx=WATER(0))
sc(1, AI("boat_island_night", title="팔미도로 향하는 작은 배", date="1950. 9. 14", sub="재연"), label=DRAMA, src=SRC["wk"])
sc(1, PM(BC(0, dark=True), mark("palmi", "red", 0.3, "적?"), **NIGHT))
sc(1, PM(BC(0, dark=True), **NIGHT), clip=clip("나흘 사이", "9. 10 멀쩡했던 등대\n9. 14 [[지금도?]]", at=0.2, recreated=False))
sc(1, PM(BC(0, dark=True), BO(BOAT_PM2[1:], None, 0, 2), blue_a(CLIMB, 0.4, 0.8), **NIGHT))
sc(1, {"type": "profile", "pts": [[0, 0], [0.12, 0], [0.2, 8], [0.3, 30], [0.4, 55], [0.46, 66], [0.5, 71], [0.55, 64], [0.62, 45], [0.72, 22], [0.82, 6], [0.9, 0], [1, 0]],
       "grid": [20, 40, 60], "marks": [{"x": 0.5, "text": "등대", "style": "yellow", "at": 0, "lift": 120}, {"x": 0.2, "text": "상륙 지점", "style": "blue", "at": 0.2, "lift": 80}],
       "arrows": [{"from": 0.2, "to": 0.48, "color": "blue"}], "title": "가파른 비탈 70m 넘게", "note": "지형 단면 모식도 (높이 과장)"}, src=SRC["iala"])
sc(2, AI("climb_night", title="소리 내지 마라", sub="재연"), label=DRAMA)
sc(1, AI("tower_lowangle", title="모습을 드러낸 등대", sub="재연"), label=DRAMA)
sc(2, PM(BC(0, dark=True), **NIGHT), clip=clip("팔미도 등대의 불", "전기가 아니라\n[[석유 백열등]]", on="석유를", recreated=False), src=SRC["wk"])
sc(1, AI("lamp_room_dark", title="빛을 모으는 큰 렌즈", sub="재연"), label=DRAMA)
sc(1, AI("lamp_hands", title="정해진 시각을 기다리며", sub="재연"), label=DRAMA)
sc(1, PM(BC(0, dark=True), **NIGHT), clock="23:50 무렵", hook={"hud": [HUD("0시", "점등 명령 시각", "주간경향 2021", on="자정을", color=YEL)]}, src=SRC["wk"])
sc(1, GY(CHL(0), BC(0, dark=True, size=0.7), *FLT(FLEET_S, 3, 0.1, 6), **NIGHT), src=SRC["field"])
sc(1, GY(CHL(0), *FLT(FLEET_S, 4, 0, 6, 0.4), **NIGHT), hook={"hud": [HUD("10척", "화력 지원 전대", "구축함 6 · 순양함 4", on="구축함", color=YEL)]}, src=SRC["field"])
sc(1, phl("rowan", "1950. 9. 14", "인천으로 가는 함대를 호위하는 미 구축함"), src=SRC["field"])
sc(1, PM(BC(on="불이 들어옵니다", text="팔미도 등대"), **NIGHT), date="1950. 9. 15", clock="00:50 무렵", sfx=PING(0.9), src=SRC["clark"])
sc(1, PM(BC(0), **NIGHT), hook={"hud": [HUD("0시 50분", "점등 · 클라크 쪽 기록", on="영시 오십 분", color=YEL)]}, src=SRC["clark"])
sc(1, PM(BC(0), **NIGHT), clip=clip("점등 시각 · 다른 기록", "0시 30분\n혹은 [[자정]]", on="영시 삼십 분", recreated=False), src=SRC["time"])
sc(1, CHV(CHL(0), BC(0), *FLT(FLEET_PM, 3, 0.1, 6), **NIGHT), src=SRC["field"])
sc(2, stage([C("us_shock", 0.4, 520, at=0.05, face="sparkle", prop="officer", anim="bounce")], [pop("bubble", 0.68, 0.28, "됐다, 켜졌어!", at=0.05), pop("label", 0.68, 0.6, "레이더 + 불빛", on="레이더")]), src=SRC["field"])
sc(1, CHV(CHL(0), BC(0), *FLT(FLEET_UP, 3, 0.1, 7), **NIGHT), src=SRC["field"])
sc(1, PM(BC(0), *FLT(FLEET_PM, 3, 0, 6, 0.8), **NIGHT))
sc(1, CHV(CHL(0), BC(0), *FLT(FLEET_UP, 4, 0, 7, 0.6), **NIGHT))
sc(1, IC(LOCK("wolmi", 0.2, "상륙 개시"), *[US([[126.56, 37.41], [126.585, 37.455]], None, 0.2 * i, 4) for i in range(2)]), clock="05:40", src=SRC["field"])
sc(1, phl("first_wave", "1950. 9. 15", "월미도로 향하는 첫 상륙정"), hook={"hud": [HUD("06:33", "월미도 첫 상륙", "미 해군 공간사", on="여섯 시 삼십삼 분")]}, clock="06:33", src=SRC["field"])
sc(1, phl("wolmi_surrender", "1950. 9. 15", "월미도에서 항복하는 북한군"))
sc(1, phl("lcvp_red", "1950. 9. 15", "저녁 물때에 레드 비치로 향하는 상륙정"), clock="저녁")
sc(1, phl("inchon_aerial", "1950. 9. 15", "하늘에서 본 인천 상륙"), hook={"hud": [HUD("261척", "상륙 작전 함정", on="이백육십일", color=YEL)]}, src=SRC["inchon"])
sc(1, troops(15, side="us", cols=5, title="상륙 작전 병력 약 7만 5천 명", labels=[{"x": 0.5, "y": 0.82, "text": "아이콘 1개 = 5천 명", "on": "칠만", "color": "blue"}]), src=SRC["inchon"])
sc(1, PM(BC(0), badge("palmi", "첫 신호", "#7a5a00", 0.3, -110), **NIGHT))
sc(1, AI("forgotten", title="풀리지 않은 대목", sub="재연"), label=DRAMA)
sc(1, punch("불빛이 아니라 기억의 이야기"))
next_act()

# ===== 제6막 나사못 한 개 =====
sc(1, PM(BC(0, dark=True), **NIGHT), chapter={"num": "제6막", "title": "나사못 한 개"}, legend=LEG)
sc(1, PM(BC(0, dark=True), badge("palmi", "켜지지 않은 등?", "#111", 0.3, -110), **NIGHT), src=SRC["wk"])
sc(1, stage([C("kr_shrug", 0.62, 500, at=0.05, face="worried+sweat", flip=True, anim="shake")], [pop("bubble", 0.3, 0.3, "나사못이 어디 갔지?", at=0.1)]), src=SRC["wk"])
sc(2, doc("최규봉 측 이야기 (요지)", ["나사못이 빠져 점등 불능", "지쳐 누운 손에 나사못", "극적으로 불이 켜짐"], stamp="證 言", org="본인 증언 · 설명판", note="주간경향 2021 정리 · 요지"), src=SRC["wk"])
sc(1, PM(BC(0), badge("palmi", "성조기를 걸었다?", "#111", 0.3, -110)), src=SRC["wk"])
sc(1, phl("macarthur_ship", "1950. 9", "인천 상륙을 지켜보는 맥아더 장군 일행 (참고)"))
sc(1, AI("letters_table", title="맥아더의 감사 편지 · 전쟁기념관 전시", date="1957. 11. 8", sub="재연"), label=DRAMA, src=SRC["wk"])
sc(1, PM(BC(0), badge("palmi", "섬의 설명판", "#2e66d8", 0.3, -110)), src=SRC["wk"])
sc(1, PM(BC(0)), clip=clip("해군 · 2012", "최규봉에게 [[충무무공훈장]]\n근거 · 「6·25전쟁과 한국해군작전」", at=0.3, recreated=False), date="2012", src=SRC["wk"])
sc(2, PM(BC(0)), clip=clip("주간경향 2021", "팔미도 점령 작전을\n[[처음부터 다시]] 추적", at=0.2, recreated=False), date="2021", src=SRC["wk"])
sc(1, Q3(1, "누가"), src=SRC["wk"])
sc(1, AI("memoir_book", title="클라크의 회고록", sub="재연"), label=DRAMA, src=SRC["wk"])
sc(1, TL([{"date": "1998", "text": "클라크 사망", "at": 0.1}, {"date": "2002", "text": "회고록 출간", "on": "이천이년"}], "「인천의 비밀」"), src=SRC["wk_clark"])
sc(1, stage([C("us_idle", 0.22, 470, at=0.05, prop="officer"), C("kr_salute", 0.5, 450, at=0.2, prop="glasses"), C("kr_idle", 0.78, 450, at=0.35, face="determined")],
            [pop("label", 0.5, 0.2, "연정", at=0.3), pop("label", 0.78, 0.2, "계인주", at=0.45), pop("q", 0.92, 0.5, on="두 사람만")], title="회고록 속 한국인"), src=SRC["wk"])
sc(2, checklist("기록 속 최규봉", [{"text": "클라크 회고록 · 이름 없음", "at": 0.1, "bad": True}, {"text": "연정 자서전 · 이름 없음", "on": "자서전에도", "bad": True},
                                   {"text": "계인주 회고록 · 도운 사람 정도", "on": "회고록에는"}]), src=SRC["wk"])
sc(1, Q3(2, "나사못입니다"), src=SRC["wk"])
sc(1, AI("lamp_lit", title="석유를 태우는 백열등", sub="재연"), label=DRAMA, src=SRC["wk"])
sc(1, PM(BC(0)), hook={"hud": [HUD("1954. 8", "석유 백열등 → 전기등", on="팔월이었죠", color=YEL)]}, src=SRC["wk"])
sc(1, PM(BC(0)), clip=clip("주간경향 2021 (요지)", "나사못과 점등은\n[[기술적으로 무관]]", at=0.3, recreated=False), src=SRC["wk"])
sc(1, Q3(3, "교전입니다"), src=SRC["wk"])
sc(2, cmp("최규봉의 말", "총격전 있었다", "클라크의 수기", "교전 없었다", "dark", "blue"), src=SRC["wk"])
sc(3, PM(BC(0), badge("palmi", "성조기?", "#111", 0.1, -110)), clip=clip("맥아더 기념관 답변 (요지)", "성조기는 보관 중\n작전 명령 번호는 [[없다]]", on="맥아더 기념관은", recreated=False), src=SRC["wk"])
sc(1, punch("전부 꾸며낸 이야기일까?"))
sc(3, checklist("최규봉 · 무엇이 확인됐나", [{"text": "켈로 부대장으로 활약 · 사실", "on": "부대장으로"}, {"text": "그 밤 팔미도에 있었나 · 확인 안 됨", "on": "팔미도에", "bad": True}]), src=SRC["wk"])
sc(1, PM(BC(0), badge("palmi", "모양이 바뀌는 기억", "#111", 0.3, -110)))
sc(1, PM(BC(0)), clip=clip("문제", "검증되지 않은 기억이\n[[공식 역사처럼]]", at=0.3), src=SRC["wk"])
sc(1, PM(BC(0)), clip=clip("주간경향 2021 (요지)", "본인 말을 그대로 소개\n[[따로 검증하지 않았다]]", at=0.3, recreated=False), src=SRC["wk"])
sc(1, AI("nameplates", title="가려진 사람들", sub="재연"), label=DRAMA, src=SRC["wk"])
sc(1, YH(unit("yeongheung", "섬 방위대", "blue", 0.1), NJ(JUNKS_NK, None, 0.2, 3), clash([126.53, 37.268], 0.6)), src=SRC["clark"])
sc(1, YH(*[BO([[126.49, 37.28], [126.5 + 0.03 * i, 37.31]], None, 0.2 * i, 4) for i in range(3)], badge("simnipo", "뱃길을 안내한 주민들", "#2e66d8", 0.5, -80)))
sc(1, YH(blue_a([[126.42, 37.22], [126.46, 37.25]], 0.2), blue_a([[126.62, 37.22], [126.585, 37.25]], 0.5)), date="1950. 9. 16", src=SRC["clark"])
sc(1, AI("burnt_village", title="살해된 섬 주민 50여 명", date="1950. 9. 16", sub="재연"), label=DRAMA, src=SRC["clark"])
sc(1, YH(unit("yeongheung", "이름 없이 잊힌 사람들", "blue", 0.2)), src=SRC["klo2"])
sc(1, PM(BC(0), badge("palmi", "그 뒤에 서 있던 사람들", "#7a5a00", 0.3, -110), **NIGHT))
next_act()

# ===== 제7막 불이 켜진 네 가지 이유 =====
SOMBER = None
sc(1, PM(BC(0), **NIGHT), chapter={"num": "제7막", "title": "불이 켜진 네 가지 이유"}, legend=LEG)
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, PM(BC(0), badge("palmi", "답은 네 가지", "#7a5a00", 0.3, -110), **NIGHT))
sc(1, RS(1, "보름"))
sc(1, YH(unit("simnipo", "클라크 기지", "blue", 0.1, pulse=True)), date="1950. 9. 1", src=SRC["clark"])
sc(1, GY(mark("deokjeok", "blue", 0.1), mark("yeongheung", "blue", 0.3), badge("yeongheung", "한 달 전 되찾은 섬", "#2e66d8", 0.5, -70)))
sc(1, GY(unit("incheon", "북한군", "red", 0.1), unit("daebu", "북한군", "red", 0.2), unit("yeongheung", "아군의 발판", "blue", 0.5, pulse=True)))
sc(1, RS(2, "미리"))
sc(1, PM(BC(0, dark=True), badge("palmi", "9. 10 · 거의 멀쩡", "#2e66d8", 0.3, -110)), date="1950. 9. 10", src=SRC["seoul"])
sc(1, PM(BC(0, dark=True)), clip=clip("사령부의 계획", "등대를 믿고\n[[시간표를 짰다]]", at=0.2))
sc(1, CHV(CHL(0), BC(0, dark=True), dash_r([[126.42, 37.3], [126.47, 37.33], [126.44, 37.36]], 0.2), **NIGHT))
sc(1, RS(3, "물때에"))
sc(1, TL([{"date": "자정 무렵", "text": "물길 진입", "at": 0.1}, {"date": "06:33", "text": "월미도 상륙", "on": "월미도에"}], "시간표"), src=SRC["field"])
sc(1, CHV(CHL(0), BC(on="시각을", size=0.9), *FLT(FLEET_IN, 2, 0.1, 6), **NIGHT), clock="00:00 무렵")
sc(1, PM(BC(on="불이 들어온"), **NIGHT))
sc(1, RS(4, "이름 없는"))
sc(1, troops(12, side="kr", cols=6, title="클라크의 눈과 귀와 손", labels=[{"x": 0.5, "y": 0.82, "text": "켈로 대원 · 섬 청년 · 섬 주민", "on": "켈로 대원과", "color": "blue"}]))
sc(1, YH(unit("yeongheung", "목숨을 잃은 사람들", "red", 0.2), **NIGHT))
sc(1, PM(BC(0), LOCK("palmi", 0.4, "무엇을 바꿨나"), **NIGHT))
sc(1, phl("seoul_ceremony", "1950. 9. 29", "서울 환도식"), date="1950. 9. 28")
sc(1, PEN(line(NAK, 0, CYA), blue_a(TO_SEOUL, 0.1), dash_b(CUT, 0.3), *[red_a(a, 0.5 + 0.2 * i) for i, a in enumerate(RETREAT)]))
sc(1, CHV(CHL(0), BC(0, size=0.8), *FLT(FLEET_UP, 2, 0.1, 7)))
sc(1, phl("rowan", "1950. 9. 14", "어둠을 향해 나아가는 함대 (호위 구축함)"))
SOMBER = nid()
sc(2, CHV(CHL(0), BC(0), K(FLEET_UP, None, 0.5, 7, size=0.7)), hook={"hud": [HUD("53년", "1950 → 2003", "그 뒤로도 밝힌 세월", on="쉰세 해", color=YEL)]})
sc(1, AI("palmi_dusk", title="100년 만의 퇴역", date="2003", sub="재연"), label=DRAMA, src=SRC["arch"])
sc(1, PM(BC(0), badge([126.514, 37.354], "옆에 세운 새 등대 · 2003~", "#2e66d8", 0.4, 90)), src=SRC["iala"])
sc(1, PM(BC(0), badge("palmi", "국가 사적 제557호", "#7a5a00", 0.3, -110)), date="2020. 9. 15", src=SRC["aks"])
sc(1, PM(BC(0), badge("palmi", "기록마다 다른 이야기", "#111", 0.3, -110)))
sc(1, PM(BC(0), **NIGHT))
sc(1, GY(BC(0, size=0.8), unit("yeongheung", "먼저 들어간 사람들", "blue", 0.2), ring("yeongheung", 6, None, CYA, 0.4), **NIGHT))
sc(1, YH(unit("yeongheung", "이름조차 남기지 못한 사람들", "blue", 0.2), **NIGHT))
sc(1, AI("sea_flowers", title="팔미도의 불빛을 기억하며", sub="재연"), label=DRAMA)
sc(1, {"type": "endcard", "title": "팔미도의 불빛 뒤에\n서 있던 사람들을 기억하며", "q": pin("pkg_sea")}, tail=1.0)
assert CUR["i"] == len(ACTS[7]), (CUR, len(ACTS[7]))

# ===== 재연 일러스트 =====
# 다른 편 실사풍 그림 재사용 (파일·서명 복사) — 볼 캐릭터 그림은 쓰지 않음
REUSE = {"strait_night": "ep27-tongyeong", "sea_flowers": "ep39-koreastrait",
         "helm_hands": "ep39-koreastrait", "letters_table": "ep35-pyongyang", "forgotten": "ep23-jangsari",
         "nameplates": "ep23-jangsari", "burnt_village": "ep33-seobuksan"}
TAIL = (", cinematic photorealistic reenactment, September 1950 Korea west coast islands, muted desaturated film color, 35mm documentary still, film grain, "
        "faces not identifiable, absolutely no flags, no banners, no text, no letters, no numbers, no signs, no hull numbers, no modern buildings, no modern boats.")
TOWER = "a very small old white cylindrical lighthouse tower of concrete and stone only about eight meters tall with a small dark iron lantern room and a tiny red cap on top"
MEN = "dark silhouettes of a few Korean men in plain 1950 civilian work clothes and soft caps, no uniforms, no insignia"
NEW = {
    "palmi_dusk": f"A tiny steep rocky island in a calm grey sea at dusk, {TOWER} standing alone on the pine-covered summit, the lantern unlit and dark, low clouds, distant islands on the horizon, wide shot",
    "lighthouse_dark": f"Night, {TOWER}, unlit and dark, standing on a rocky pine-covered hilltop of a small island, starry sky, faint moonlight on the calm sea far below, no people",
    "lighthouse_day": f"Bright day in 1903, {TOWER} standing on the green summit of a small island, a small one-story keeper's house beside it, old wooden sailing ships and a small steamship on the sea below, wide shot",
    "tower_lowangle": f"Night, low angle view looking up a steep rocky footpath between dark pine trees toward {TOWER} at the top against a starry sky, unlit, quiet and tense",
    "lamp_room_dark": "Night, inside a small dark glass lantern room of an old 1900s lighthouse, an unlit brass kerosene lamp at the center of a large ribbed glass lens, a single small flashlight beam from the doorway lighting dusty brass and glass, cobwebs, no people",
    "lamp_lit": "Night, inside the small glass lantern room of an old 1900s lighthouse, a brass kerosene incandescent mantle lamp glowing warm bright white at the center of a large ribbed glass lens, rays of light spreading outward through the windows over a dark sea far below, no people",
    "lamp_hands": "Night, close-up of two weathered hands of a man in a plain dark cotton sleeve trimming the wick of an old brass kerosene lamp inside a lighthouse lantern room, lit only by a small dim flashlight, glass lens edges around, tense quiet mood",
    "boat_island_night": f"Night in September 1950, a small old wooden motor launch with no lights carrying {MEN} slowly approaching the black rocky shore of a small steep island, calm dark sea, faint starlight",
    "climb_night": f"Night, {MEN} climbing a steep narrow rocky path between pine trees on a small island, one carrying a small covered lantern, the pale shape of {TOWER} faintly visible at the top of the hill",
    "fleet_beam": "Night at sea in September 1950, a long column of dark grey 1945 warship silhouettes of destroyers and cruisers moving slowly through a narrow channel between small dark islands, on the summit of one small island a tiny lighthouse shines a pale beam of light across the water, calm sea, stars",
    "junk_night": f"Night in September 1950, an old wooden Korean fishing junk with patched brown sails and {MEN} aboard, sailing quietly near a dark island shore with no lights, calm sea",
    "evac_junks": "Early grey morning in September 1950, many old wooden Korean fishing boats crowded with Korean villagers in plain white cotton clothes leaving a small island harbor, mist on the water, green hills behind, sad quiet mood",
    "_tide_chart": "Close-up of an old 1950 nautical chart of a coast with islands and channels, all writing blurred and unreadable, a small worn tide table booklet, a brass compass, dividers and a pencil on a wooden table under a kerosene lamp at night",
    "mudflat_vast": "A vast grey tidal mudflat at low tide stretching to the horizon on the west coast of Korea in 1950, a few small wooden fishing boats lying stranded on the mud, narrow water channels winding through, overcast sky, wide shot",
    "memoir_book": "An old hardcover book lying open on a wooden desk beside reading glasses and an old black-and-white photograph turned face down, warm desk lamp light, pages blurred and unreadable, quiet study room",
}
NEW = {k: v + TAIL for k, v in NEW.items() if not k.startswith("_")}
_TWO = ("Bright day today, on the green summit of a small island off Korea two lighthouses stand side by side, a very small old white cylindrical lighthouse about eight meters tall "
                          "and a taller modern white lighthouse tower next to it, blue sky, calm blue sea, a ferry far away, photorealistic, absolutely no text, no letters, no signs, no flags.")
AIMG = {}
AIDIR = ROOT / "public" / "ep" / EP / "ai"
AIDIR.mkdir(parents=True, exist_ok=True)
MAN = AIDIR.parent / "ai.json"  # ai_images.py가 읽는 위치 (public/ep/<ep>/ai.json)
man = json.loads(MAN.read_text()) if MAN.exists() else {}
for k, src in REUSE.items():
    AIMG[k] = json.loads((ROOT / "episodes" / src / "storyboard.json").read_text(encoding="utf-8"))["ai_images"][k]
    shutil.copyfile(ROOT / "public" / "ep" / src / "ai" / f"{k}.jpg", AIDIR / f"{k}.jpg")
    srcman = json.loads((ROOT / "public" / "ep" / src / "ai.json").read_text()) if (ROOT / "public" / "ep" / src / "ai.json").exists() else {}
    man[k] = srcman.get(k) or hashlib.sha1(f"gpt-image-1|high|{AIMG[k]}".encode()).hexdigest()[:12]
MAN.write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
AIMG.update(NEW)
used = {s["visual"]["img"] for s in S if s["visual"]["type"] == "ai"}
assert not used - set(AIMG), used - set(AIMG)
assert not set(AIMG) - used, set(AIMG) - used

# ===== on 단어 검사 (대사에 없는 단어면 실패) =====
def ons(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("on", "xOn", "checkOn", "untilOn", "takenOn") and isinstance(v, str):
                yield v
            else:
                yield from ons(v)
    elif isinstance(o, list):
        for v in o:
            yield from ons(v)


say = lambda l: l if isinstance(l, str) else l["say"]
for s in S:
    full = " ".join(say(l) for l in s["lines"])
    for w in ons({k: v for k, v in s.items() if k != "lines"}):
        assert w in full, ("on 단어 없음", s["id"], w, full)

# 출처: 숫자가 들어간 문장에 src가 없으면 기본 [1, 2] (주간경향 2021 · 클라크 — research.md)
for s in S:
    if "src" not in s and any(ch.isdigit() for l in s["lines"] for ch in (l if isinstance(l, str) else l["t"])):
        s["src"] = [1, 2]

# 캐릭터 반복 방지 검사 (같은 나라·포즈 연속 금지, 한 편 3회 이하)
combo = [tuple(sorted(c["c"] for c in s["visual"]["chars"])) for s in S if s["visual"]["type"] == "stage"]
for a, b in zip(combo, combo[1:]):
    assert not set(a) & set(b) or a != b, ("같은 캐릭터 조합 연속", a)
pc = collections.Counter(c for t in combo for c in t)
assert max(pc.values()) <= 3, pc

# 막 단위 통파일 TTS(tts_mode act): 콜드 오프닝 = 0, chapter가 달린 장면마다 1씩 증가
_a = 0
for s in S:
    if s.get("chapter"):
        _a += 1
    s["act"] = _a
ids = [s["id"] for s in S]
chap = [i for i, s in enumerate(S) if s.get("chapter")]
MID = [S[chap[2]]["id"], S[chap[4]]["id"], S[chap[6]]["id"]]  # 제3·5·7막 첫 장면 (미드롤)
for i in (chap[2], chap[4], chap[6]):
    S[i]["pauseBefore"] = 0.5
sid = lambda i: S[i]["id"]
prev_id = lambda x: ids[ids.index(x) - 1]
music = [{"id": "drone", "from": "s001", "to": sid(chap[0] - 1), "volume": 0.2},
         {"id": "theme", "from": sid(chap[0]), "to": sid(chap[2] - 1), "volume": 0.16},
         {"id": "tension", "from": sid(chap[2]), "to": sid(chap[4] - 1), "volume": 0.17},
         {"id": "march", "from": sid(chap[4]), "to": sid(chap[5] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[5]), "to": prev_id(SOMBER), "volume": 0.16},
         {"id": "somber", "from": SOMBER, "to": ids[-1], "volume": 0.17}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
board = {"title": "팔미도 등대와 켈로부대", "subtitle": "261척의 길을 밝힌 불빛 · 1950", "style": 2, "tts_mode": "act", "sfx_policy": "doc", "bgm_rel_db": -24, "sub_max": 28, "sync_limit": 0.5,
         # 2026-11-24 지도사 방식 화면·목소리 표준 — 채널 목소리 승현 · eleven_v3 · 배속 없음 · 쉼 0.65초
         "look": "archive", "sub_style": "dark", "map_tone": "day", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65, "card_max": 0.25,
         # 2026-12-03 EP41: 넓은 뷰에서 근접 래스터를 빼 네모난 경계 방지
         "raster_lod": True,
         "voice": "0mlAtfsvMzFpppUuNWkV", "voice_settings": {"stability": 0.5, "similarity_boost": 0.78},
         "target_sec": 1230, "midrolls": MID, "places": P, "views": V, "music": music, "ai_images": AIMG, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
cnt = collections.Counter(s["visual"]["type"] for s in S)
w = collections.Counter()
for s in S:
    w[s["visual"]["type"]] += sum(len(say(l)) for l in s["lines"]) + 8
CARDS = {"text", "black", "punch", "checklist", "reasons", "bars", "compare", "versus", "factors", "gauges", "weekbar", "hanja"}
tot = sum(w.values())
print("scenes", len(S), "chars", sum(len(say(l)) for s in S for l in s["lines"]), "mid", MID, "chap", [sid(i) for i in chap], "ai", len(AIMG), "new", len(NEW), "pins", len(PINS))
print("types", dict(cnt))
print(f"추정 비율: 지도 {w['map'] / tot:.0%} · 카드 {sum(v for k, v in w.items() if k in CARDS) / tot:.0%}")
