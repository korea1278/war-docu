# EP40 덕적도·영흥도 선제 작전(1950) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 지도사 화면 표준 + DocuKit(punch·weapon·stamp·clip.recreated·src) + 롱폼 표준 + 초반 후킹 표준 · 목소리 승현 eleven_v3 · 나레이션 말투 표준(docs/NARRATION_STYLE.md)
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
    ("천구백오십년 팔월과 구월", "1950년 8월과 9월"), ("천구백오십년 팔월 십팔일", "1950년 8월 18일"), ("천구백오십년 팔월 이십일", "1950년 8월 20일"), ("천구백오십년 팔월 십칠일", "1950년 8월 17일"),
    ("천구백오십년 칠월 십오일", "1950년 7월 15일"), ("천구백오십년 유월 이십오일", "1950년 6월 25일"), ("천구백사십구년", "1949년"), ("천구백오십사년", "1954년"), ("이천십육년", "2016년"),
    ("팔월 십이일", "8월 12일"), ("구월 십오일", "9월 15일"), ("팔월 이십사일", "8월 24일"), ("구월 일일", "9월 1일"), ("구월 십사일", "9월 14일"), ("구월 이십팔일", "9월 28일"),
    ("팔월 초", "8월 초"), ("칠월에는", "7월에는"), ("팔월의", "8월의"), ("팔월이었죠", "8월이었죠"), ("밀려난 팔월", "밀려난 8월"),
    ("새벽 여섯 시", "새벽 6시"), ("저녁 여섯 시", "저녁 6시"), ("백이십 명", "120명"), ("이백육십 척", "260척"), ("삼팔선", "38선"), ("아홉 미터", "9m"), ("삼 층", "3층"),
    ("이삼십 킬로미터", "20~30km"), ("오십 킬로미터", "50km"), ("오 킬로미터", "5km"), ("오십 미터", "50m"), ("열 명", "10명"), ("스무 살", "20살"), ("일 소대 일 분대장", "1소대 1분대장"),
    ("일 분대", "1분대"), ("아흔네 발", "94발"), ("스무 정", "20정"), ("육천 발", "6천 발"), ("다섯 마을", "5개 마을"), ("네 명", "4명"), ("열일곱 명", "17명"), ("서른 명", "30명"),
    ("백십사 명", "114명"), ("여섯 척", "6척"), ("일 개 대대", "1개 대대"), ("열한 명", "11명"), ("여섯 명", "6명"), ("스물한 살", "21살"), ("오십여 명", "50여 명"), ("마흔한 명", "41명"),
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

# 좌표는 개략 (발견·교전·침몰 지점은 기록(방어진 동쪽 3마일 발견 · 부산 앞 18마일 · 부산 동북방 30마일)을 바탕으로 한 근사)
# 좌표는 개략 (섬 안 마을·산·물길은 지도 위 위치를 바탕으로 한 근사 — research.md '확인 못 한 것')
P = {
    "incheon": [126.62, 37.47, "인천"], "wolmi": [126.597, 37.475, "월미도"], "deokjeok": [126.12, 37.235, "덕적도"], "jinri": [126.148, 37.232, "진리"],
    "seopo": [126.095, 37.215, "서포리"], "djpeak": [126.115, 37.245, "덕적도 산마루"], "yeongheung": [126.465, 37.255, "영흥도"], "simnipo": [126.49, 37.278, "십리포"],
    "naeri": [126.452, 37.248, "내리"], "yhpeak": [126.46, 37.238, "영흥도 산마루"], "daebu": [126.585, 37.255, "대부도"], "palmi": [126.512, 37.357, "팔미도"],
    "jawol": [126.31, 37.26, "자월도"], "seoul": [126.978, 37.566, "서울"], "suwon": [127.01, 37.27, "수원"], "busan": [129.04, 35.1, "부산"], "jinhae": [128.68, 35.135, "진해"],
    "daegu": [128.6, 35.87, "대구"], "daejeon": [127.38, 36.35, "대전"], "mokpo": [126.39, 34.79, "목포"], "gunsan": [126.71, 35.98, "군산"], "tokyo": [139.69, 35.69, "도쿄"],
    "masan": [128.57, 35.2, "마산"], "pohang": [129.36, 36.03, "포항"], "gwangju": [126.85, 35.16, "광주"], "mungyeong": [128.19, 36.59, "문경"], "pyongyang": [125.75, 39.03, "평양"],
}
V = {
    "pen": {"center": [127.7, 36.6], "span": 9.5}, "front": {"center": [128.55, 35.72], "span": 4.0}, "ws": {"center": [126.3, 36.0], "span": 4.5},
    "gy": {"center": [126.38, 37.32], "span": 1.15}, "gy2": {"center": [126.42, 37.3], "span": 0.75}, "dj": {"center": [126.16, 37.236], "span": 0.2},
    "yh": {"center": [126.49, 37.262], "span": 0.24}, "ic": {"center": [126.56, 37.43], "span": 0.45}, "sc": {"center": [127.4, 36.0], "span": 7.5},
    "jh": {"center": [128.68, 35.13], "span": 1.0},
}
P38 = [[124.8, 38.0], [125.8, 38.0], [126.6, 38.0], [127.4, 38.0], [128.2, 38.0], [128.65, 38.0]]
NAK = [[128.37, 36.42], [128.42, 36.1], [128.43, 35.85], [128.36, 35.6], [128.45, 35.38], [128.25, 35.2], [128.05, 35.05]]
NAK_E = [[128.37, 36.42], [128.75, 36.3], [129.05, 36.2], [129.37, 36.1]]
INV = [[[126.95, 37.9], [127.15, 36.9]], [[127.3, 36.6], [127.38, 36.35]], [[127.2, 36.2], [126.85, 35.25]], [[127.9, 36.6], [128.3, 36.15]]]
NKP = [[[127.7, 35.6], [128.25, 35.6]], [[127.9, 36.2], [128.35, 36.0]], [[127.6, 35.2], [128.15, 35.2]]]
SEA_IN = [[124.9, 36.6], [125.6, 37.1], [126.3, 37.35], [126.6, 37.47]]
TO_SEOUL = [[126.62, 37.47], [126.98, 37.57]]
CUT = [[126.98, 37.57], [127.4, 37.0], [127.9, 36.4]]
CH = [[126.02, 37.12], [126.2, 37.2], [126.36, 37.27], [126.45, 37.31], [126.51, 37.36], [126.56, 37.42], [126.597, 37.47]]
WATCH_DJ = [126.115, 37.245]
WATCH_YH = [126.46, 37.238]
DJ_BOATS = [[[126.21, 37.215], [126.155, 37.229]], [[126.215, 37.235], [126.157, 37.236]]]
ATH = [126.07, 37.205]
YH_BOATS = [[[126.41, 37.222], [126.452, 37.243]], [[126.42, 37.225], [126.455, 37.25]]]
JUNKS = [[126.585, 37.268], [126.535, 37.272]]
CLARK = [[126.49, 37.278], [126.525, 37.275]]
ESCAPE = [[126.49, 37.28], [126.45, 37.32], [126.38, 37.35]]
NK_ATK = [[[126.6, 37.25], [126.5, 37.255]], [[126.59, 37.235], [126.48, 37.24]]]
SPY = [[129.04, 35.1], [128.3, 34.75], [127.1, 34.35], [126.25, 34.5], [125.95, 35.5], [126.05, 36.6], [126.49, 37.278]]
INFIL = [[[126.49, 37.278], [126.62, 37.47]], [[126.62, 37.47], [126.98, 37.57]], [[126.5, 37.26], [127.01, 37.27]]]
FLEET = [[125.6, 36.7], [126.02, 37.12], [126.2, 37.2], [126.36, 37.27], [126.45, 37.31], [126.51, 37.36], [126.56, 37.42]]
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


QUESTION = "낙동강까지 밀려난 8월\n한국 해군은 어떻게\n인천의 바닷길을 한 달 먼저 열었을까?"
RED = "#c9242c"
YEL = "#ffd400"
CYA = "#4fa3ff"
LEG = [{"icon": "kr", "text": "국군·한국 해군"}, {"icon": "nk", "text": "북한군"}, {"icon": "route", "text": "뱃길·물길"}]
SEAV = ("gy", "gy2", "dj", "yh", "ic", "jh")


def M(view, *items, tilt=18, **kw):
    v = m(view, view, list(items), tilt=tilt, **kw)
    if view in SEAV:
        v["demSea"] = True
    return v


PEN = lambda *items, tilt=8, **kw: M("pen", *items, tilt=tilt, **kw)
FR = lambda *items, tilt=14, **kw: M("front", *items, tilt=tilt, **kw)
WS = lambda *items, tilt=10, **kw: M("ws", *items, tilt=tilt, **kw)
SC = lambda *items, tilt=8, **kw: M("sc", *items, tilt=tilt, **kw)
GY = lambda *items, tilt=18, **kw: M("gy", *items, tilt=tilt, **kw)
GY2 = lambda *items, tilt=22, **kw: M("gy2", *items, tilt=tilt, **kw)
DJ = lambda *items, tilt=26, **kw: M("dj", *items, tilt=tilt, **kw)
YH = lambda *items, tilt=26, **kw: M("yh", *items, tilt=tilt, **kw)
IC = lambda *items, tilt=20, **kw: M("ic", *items, tilt=tilt, **kw)
JH = lambda *items, tilt=16, **kw: M("jh", *items, tilt=tilt, **kw)

KC = "#e3e9ef"   # 한국 군함 (밝은 회색)
CC = "#c4ccd6"   # 캐나다 구축함
BT = "#d9d2b8"   # 보트·고깃배
JK = "#b0553a"   # 북한군 고깃배
K = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=KC, **kw)
CA = lambda path=ATH, label="애서배스칸", at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=CC, size=1.2, **kw)
BO = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=BT, size=0.5, **kw)
NJ = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "red", at, dur, color=JK, size=0.5, **kw)
WATCH = lambda p, at=0.2, text="적 감시 초소": radar(p, at, 0.7, "red", text)
CHL = lambda at=0.1, on=None: line(CH, at, "#7fd3ff", on=on)

UD = lambda x=0.5, w=760, label="애서배스칸", sub="캐나다 구축함", **kw: dict({"kind": "ship", "x": x, "y": 0.6, "w": w, "label": label, "sub": sub}, **kw)
UP = lambda x=0.5, w=560, label="한국 해군 구잠함", sub="길이 50m 남짓", **kw: dict({"kind": "ship", "x": x, "y": 0.62, "w": w, "label": label, "sub": sub}, **kw)


def RS(n_on, on=None):
    """답 카드 4가지 — n_on번째(1~4)를 on 단어에 띄우고 그 앞은 이미 표시"""
    names = ["서해를 놓지 않은 눈", "총을 든 수병들", "함께 지킨 바다", "섬에 남은 눈과 귀"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("바닷길을 먼저 연 4가지", items)


SRC = {"ca": [1], "clark": [2], "nd": [3], "ic": [4], "novel": [5], "xray": [6], "xray2": [7], "plan": [8], "nhhc": [9], "nm": [10], "haeju": [11], "memo": [12],
       "lim": [13], "truth": [14], "jiri": [15], "ca_nd": [1, 3], "ca_ic": [1, 4], "nd_ic": [3, 4], "xray_lim": [6, 7, 13]}

# ===== 콜드 오프닝 =====
sc(1, DJ(*[BO(p, at=0.1 * i, dur=4) for i, p in enumerate(DJ_BOATS)], CA(at=0)), date="1950. 8. 18", clock="06:00", legend=LEG, src=SRC["ca"],
   hook={"hud": [HUD("1950. 8. 18", "인천 앞바다", "새벽 6시", count=False)]}, sfx=WATER(0))
sc(1, AI("boats_dawn", title="새벽 바다를 가르는 보트들", date="1950. 8. 18"), label=DRAMA, src=SRC["ca"])
sc(1, DJ(*[BO(p) for p in DJ_BOATS], badge(DJ_BOATS[0][1], "보병이 아니다", "#111", 0.2, -70)))
sc(1, phl("navy_sailor49", "1949. 8", "인천항의 한국 해군 수병 (전쟁 전)"), src=SRC["novel"])
sc(1, troops(12, side="kr", cols=6, title="해군 육전대 약 120명", labels=[{"x": 0.5, "y": 0.8, "text": "캐나다 공식사 · 아이콘 1개 = 10명", "on": "백이십", "color": "blue"}]),
   hook={"hud": [HUD("약 120명", "상륙에 나선 수병", "캐나다 기록", on="백이십")]}, src=SRC["ca"])
sc(1, AI("destroyer_fire", title="섬 마을을 향한 캐나다 구축함의 포격", sub="재연"), label=DRAMA, src=SRC["ca"])
sc(1, DJ(LOCK("deokjeok", 0.2, "덕적도"), *[BO(p[1]) for p in DJ_BOATS], CA()), src=SRC["ca"])
sc(1, GY(*[BO(p) for p in DJ_BOATS], mark("deokjeok", "red", 0), badge("deokjeok", "그런데 이상하다", "#111", 0.3, -80)))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), *[red_a(a, 0.2 + 0.1 * i) for i, a in enumerate(NKP)]), date="1950. 8", src=SRC["nhhc"])
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), mark("busan", "blue", 0.1), LOCK("busan", 0.3, "남은 항구 하나")), hook={"hud": [HUD("1곳", "남은 큰 항구", "부산", on="부산")]}, src=SRC["nhhc"])
sc(1, phl("refugees_road", "1950", "남쪽으로 향하는 피란 행렬"))
sc(1, GY(WATCH(WATCH_DJ, 0.1), mark("deokjeok", "red", 0), dash_b([[126.3, 37.1], [126.16, 37.22]], 0.3)), src=SRC["ic"])
sc(2, stage([C("kr_shrug", 0.38, 500, at=0.05, face="worried", anim="tilt")], [pop("q", 0.6, 0.3, at=0.2), pop("bubble", 0.66, 0.3, "섬 하나가 무슨 소용?", at=0.3)]))
sc(1, GY(mark("deokjeok", "red", 0), mark("yeongheung", "red", 0), LOCK("incheon", 0.2, "그 너머의 인천")), src=SRC["plan"])
sc(1, phl("inchon_transport", "1950. 9", "인천 남서쪽 바다에 모인 수송선단"), hook={"hud": [HUD("260척+", "인천 상륙 함대", "1950. 9. 15", on="이백육십", color=YEL)]}, src=SRC["plan"])
sc(1, GY(CHL(0.1), mark("deokjeok", "blue", 0.3), mark("yeongheung", "blue", 0.4), LOCK("incheon", 0.6, "인천으로 가는 문")))
sc(1, AI("dark_beach", title="그 대가", sub="재연"), label=DRAMA)
sc(1, AI("lonely_island", title="두 섬에서 쓰러진 사람들", sub="재연"), label=DRAMA, src=SRC["xray_lim"])
sc(1, AI("burned_village", title="피를 흘린 섬 사람들", sub="재연"), label=DRAMA, src=SRC["truth"])
sc(1, black(" "))
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, {"type": "titlecard", "title": "덕적도·영흥도", "sub": "한 달 먼저 연 인천의 바닷길 · 1950", "at": 0, "q": pin("inchon_aerial")}, flash=True)
next_act()

# ===== 제1막 남은 항구는 하나 =====
sc(1, PEN(line(P38, 0.1, "#ff6a5a"), red_a([[126.95, 38.1], [126.98, 37.6]], 0.3)), chapter={"num": "제1막", "title": "남은 항구는 하나"}, date="1950. 6. 25", legend=LEG)
sc(1, PEN(line(P38, 0, "#ff6a5a"), red_a(INV[0], 0.1), mark("seoul", "red", 0.3)))
sc(1, phl("rok_july", "1950. 7. 5", "전선으로 향하는 국군"))
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0.1 * i) for i, a in enumerate(INV)], mark("daejeon", "red", 0.3), mark("gwangju", "red", 0.5)))
sc(1, FR(line(NAK, 0.1, CYA), line(NAK_E, 0.2, CYA)), date="1950. 8", src=SRC["nhhc"])
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), mark("daegu", "blue", 0.1), badge("daegu", "낙동강 방어선", "#2e66d8", 0.2, -70)))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), mark("busan", "blue", 0), LOCK("busan", 0.2, "부산항")), src=SRC["nhhc"])
sc(1, phl("marines_pusan", "1950. 8. 2", "부산항에 도착한 미 해병대"))
sc(1, phl("pusan_105", "1950. 8", "낙동강 방어선의 미군 포병"))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), mark("busan", "blue", 0), ring("busan", 12, "숨구멍 하나", YEL, 0.3)))
sc(1, PEN(line(NAK, 0, CYA), line(NAK_E, 0, CYA), badge([125.2, 36.2], "적 해군 · 사실상 없음", "#111", 0.2, -10)))
sc(1, PEN(line(NAK, 0, CYA), line(NAK_E, 0, CYA), badge([125.2, 36.2], "바다는 유엔군 차지", "#2e66d8", 0.2, -10), badge([130.0, 36.6], "동해도", "#2e66d8", 0.5, -10)))
sc(1, {"type": "globe", "from": [138, 35], "to": [129, 36.5], "route": [[139.69, 35.69], [126.62, 37.47]], "on": "도쿄에", "dur": 3,
       "pins": [{"ll": [139.69, 35.69], "text": "도쿄 · 유엔군 사령부"}, {"ll": [126.62, 37.47], "text": "인천", "at": 1.5}]})
sc(1, PEN(line(NAK, 0, CYA), line(NAK_E, 0, CYA), blue_a(SEA_IN, 0.1, 1.2)), clip=clip("맥아더의 구상 (요지)", "정면이 아니라\n[[등 뒤로]] 돌아간다", at=0.1))
sc(1, PEN(line(NAK, 0, CYA), line(NAK_E, 0, CYA), blue_a(SEA_IN, 0), blue_a(TO_SEOUL, 0.1), dash_b(CUT, 0.4)))
sc(1, phl("macarthur_plan", "1950. 8", "도쿄에서 인천 상륙을 논의하는 맥아더 장군"))
sc(1, GY(LOCK("incheon", 0.2, "상륙 지점 · 인천"), blue_a([[126.1, 37.2], [126.55, 37.45]], 0.4)), src=SRC["plan"])
sc(1, doc("작전계획 100-B · 크로마이트", [{"text": "상륙 지점 · 인천", "at": 0.1}, {"text": "상륙 날짜 · 9월 15일", "at": 0.4}], stamp="極 秘", org="유엔군 사령부", note="재구성 · 내용 요약"), date="1950. 8. 12", src=SRC["plan"])
sc(1, TL([{"date": "8. 12", "text": "작전 명령", "at": 0.0}, {"date": "9. 15", "text": "상륙", "on": "구월 십오일"}]), src=SRC["plan"])
sc(1, GY(LOCK("incheon", 0.1, "남은 시간 약 한 달")), hook={"hud": [HUD("약 1달", "상륙까지 남은 시간", on="한 달")]})
sc(1, GY(CHL(0.2), mark("incheon", "red", 0)), clip=clip("문제는 바다", "인천 앞바다 =\n[[세계에서 손꼽히는 큰 조수 차]]", at=0.3))
sc(1, phl("lst_lowtide", "1950. 9. 16", "썰물에 갯벌 위로 드러난 상륙함들 · 인천"), hook={"hud": [HUD("약 9m", "밀물·썰물 차이", "29피트 · 미 해군 기록", on="아홉 미터", color=RED)]}, src=SRC["clark"])
sc(1, bars("바닷물 높이 차이 (m)", [{"label": "아파트 3층", "value": 9, "display": "약 9m", "color": "dark", "at": 0.1}, {"label": "인천 앞바다", "value": 8.8, "display": "약 8.8m", "color": "blue", "at": 0.4}]), src=SRC["clark"])
sc(1, IC(mark("wolmi", "red", 0), ring("wolmi", 5, "갯벌 최대 5km", YEL, 0.3, on="오 킬로미터")), src=SRC["clark"])
sc(1, GY2(CHL(0.1), LOCK([126.45, 37.31], 0.4, "좁은 물길")), src=SRC["clark"])
sc(1, GY2(CHL(0), mark("deokjeok", "red", 0.2), mark("yeongheung", "red", 0.4), mark("jawol", "red", 0.5)))
sc(1, GY2(CHL(0), LOCK("deokjeok", 0.1), LOCK("yeongheung", 0.4)))
sc(1, GY2(CHL(0), unit("deokjeok", "북한군", "red", 0.1), unit("yeongheung", "북한군", "red", 0.3)), src=SRC["nd"])
sc(1, GY2(CHL(0), WATCH(WATCH_DJ, 0.1), WATCH(WATCH_YH, 0.3)), src=SRC["nd"])
sc(1, AI("island_lookout", title="섬 꼭대기에서 내려다본 바다", sub="재연"), label=DRAMA)
sc(1, GY2(CHL(0), WATCH(WATCH_DJ, 0), WATCH(WATCH_YH, 0), badge("yeongheung", "현관 앞 감시 카메라", "#111", 0.3, -80)))
sc(1, GY(CHL(0), WATCH(WATCH_DJ, 0), WATCH(WATCH_YH, 0), ship([[125.7, 36.95], [126.1, 37.15]], "상륙 함대", "blue", 0.1, 3, color=KC), dash_r([[126.46, 37.24], [126.2, 37.15]], 0.6)))
sc(1, GY2(CHL(0), mark([126.52, 37.38], "red", 0.2, "기뢰?"), mark([126.585, 37.465], "red", 0.4, "해안포?")))
sc(1, GY2(CHL(0), WATCH(WATCH_DJ, 0), WATCH(WATCH_YH, 0), LOCK("incheon", 0.3, "인천으로 가는 문")))
sc(2, punch("누가 이 눈을 치웠을까?", "답은 의외의 곳에서"))
next_act()

# ===== 제2막 세 척의 새 배 =====
sc(1, JH(K([[128.9, 34.95], [128.68, 35.12]], "새 군함 3척", 0.1, 4)), chapter={"num": "제2막", "title": "세 척의 새 배"}, date="1950. 7. 15", legend=LEG, src=SRC["novel"])
sc(1, flat([127.5, 36.0], 9, pins=[fpin([128.68, 35.13], "진해", at=0)], title="금강산함 · 삼각산함 · 지리산함", pops=[pop("label", 0.5, 0.75, "PC-702 · 703 · 704", at=0.3)]))
sc(1, phl("pc810", "1950. 6. 16", "태평양 횡단을 앞둔 한국 해군 구잠함 (미국)"), src=SRC["novel"])
sc(1, W([{"kind": "ship", "x": 0.3, "y": 0.5, "w": 460, "label": "구잠함", "sub": "잠수함을 쫓는 배"}, {"kind": "sub", "x": 0.74, "y": 0.74, "w": 520, "flip": True, "label": "잠수함"}], bg="sea", title="구잠함"))
sc(1, W([UP(0.5, 600)], bg="blueprint", title="구잠함", counters=[{"to": 50, "unit": "m+", "label": "길이", "on": "오십 미터"}]))
sc(1, phl("sohn", "1951", "손원일 해군참모총장"), src=SRC["novel"])
sc(1, phl("pc701_pearl", "1950. 3", "같은 성금으로 먼저 들여온 백두산함 (참고)"))
sc(1, {"type": "globe", "from": [-150, 30], "to": [140, 30], "route": [[-122.3, 38.1], [-157.9, 21.3], [144.7, 13.4], [128.68, 35.13]], "on": "태평양을", "dur": 5,
       "pins": [{"ll": [-122.3, 38.1], "text": "미국"}, {"ll": [128.68, 35.13], "text": "진해"}]}, date="1950. 6", src=SRC["jiri"])
sc(1, JH(K([[128.68, 35.12], [128.75, 34.95], [128.4, 34.7]], None, 0.1, 4)))
sc(1, SC(K([[127.6, 34.3], [126.6, 34.6], [126.2, 35.2], [126.5, 35.95]], "지리산함", 0.1, 5), mark("mokpo", "blue", 0.3), mark("gunsan", "blue", 0.6)), date="1950. 7", src=SRC["jiri"])
sc(1, WS(K([[126.0, 35.0], [125.9, 36.2], [126.2, 37.0]], None, 0, 5), LOCK([125.7, 36.3], 0.3, "서해")))
sc(1, GY(CHL(0.1), badge("jawol", "섬 많고 물길 복잡", "#111", 0.2, -70)))
sc(1, GY(K([[126.0, 37.15], [126.25, 37.2], [126.35, 37.12]], None, 0, 4)), clip=clip("서해의 한국 해군", "작은 배로 섬 사이를\n[[누비는]] 해군", at=0.3))
sc(1, GY(K([[126.25, 37.2]]), mark("deokjeok", "red", 0.1), mark("yeongheung", "red", 0.2), mark("jawol", "red", 0.3)))
sc(1, GY(K([[126.25, 37.2]]), unit("deokjeok", "적", "red", 0), unit("yeongheung", "적", "red", 0.1)))
sc(1, GY(K([[126.25, 37.12], [126.3, 37.2]], None, 0, 3), WATCH(WATCH_DJ, 0.1), WATCH(WATCH_YH, 0.2)))
sc(2, stage([C("kr_point", 0.4, 520, at=0.05, face="angry", prop="officer", anim="bounce")], [pop("bubble", 0.66, 0.28, "또 저 섬이야!", at=0.1), pop("bubble", 0.66, 0.58, "다 보고 있잖아", at=0.5)]))
sc(1, GY(K([[126.3, 37.2]]), WATCH(WATCH_DJ, 0), WATCH(WATCH_YH, 0)))
sc(1, GY(K([[126.3, 37.2]]), LOCK("deokjeok", 0.1, "언젠가 되찾아야 할 섬"), LOCK("yeongheung", 0.4, "언젠가 되찾아야 할 섬")))
sc(1, GY(K([[126.3, 37.2]]), mark("deokjeok", "red", 0), badge([126.3, 37.2], "문제는 사람", RED, 0.2, -70)))
sc(1, GY(K([[126.3, 37.2]]), dash_b([[126.3, 37.2], [126.13, 37.235]], 0.2)), clip=clip("섬을 빼앗으려면", "총을 들고\n[[뭍에 오를 병력]]", at=0.3))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), badge("daegu", "육군 · 낙동강에 묶임", "#111", 0.2, -70)))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), mark([128.43, 34.85], "blue", 0.1), badge([128.43, 34.85], "해병대 · 남해안 전투", "#2e66d8", 0.2, -60)), src=SRC["nm"])
sc(1, GY(*[K([[126.0 + 0.08 * i, 37.1 + 0.02 * i]], None, 0) for i in range(3)], LOCK([126.08, 37.12], 0.3, "남은 사람은?")))
sc(1, phl("navy_deck", None, "6·25전쟁 당시 한국 해군 함정 갑판 (참고 사진)"))
sc(1, W([UP(0.3, 440, "군함", "승조원 일부"), {"kind": "ship", "x": 0.74, "y": 0.66, "w": 260, "label": "보트", "sub": "섬으로"}], shots=[{"from": 0, "to": [0.74, 0.62], "n": 1, "kind": "shell", "at": 0.3, "dur": 1.2}], bg="sea", title="육전대 만들기"))
sc(1, text("해군 육전대", "yellow", "군함 승조원으로 꾸린 상륙 부대"), src=SRC["nd"])
sc(1, GY(K([[126.3, 37.2]]), mark("deokjeok", "red", 0), dash_b([[126.3, 37.2], [126.13, 37.235]], 0.1), badge("deokjeok", "쉽지 않은 일", "#111", 0.3, -80)))
sc(2, stage([C("kr_shrug", 0.4, 500, at=0.05, face="sweat", prop="helmet", anim="shake")], [pop("label", 0.68, 0.3, "밧줄 매듭 ○ · 산악전 ✕", at=0.1), pop("bubble", 0.68, 0.6, "산은 처음인데…", at=0.5)]))
sc(1, W([UP(0.5, 560, "군함", "일손이 빠진 배")], bg="blueprint", title="빠지는 일손", count={"text": "승조원 -10명", "on": "일손"}))
sc(1, GY(K([[126.3, 37.2]]), unit([126.3, 37.2], "배 지키기", "blue", 0.1), dash_b([[126.3, 37.2], [126.13, 37.235]], 0.4)))
sc(1, GY(K([[126.3, 37.2]]), LOCK("deokjeok", 0.2, "해군의 선택")))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), badge("daegu", "빼 올 사람 없음", RED, 0.2, -70)))
next_act()

# ===== 제3막 케냐함의 회의 =====
sc(1, GY(K([[126.0, 37.05]], None, 0), ship([[125.9, 37.0]], "케냐함", "blue", 0, color=CC, size=1.4)), chapter={"num": "제3막", "title": "케냐함의 회의"}, date="1950. 8. 17", legend=LEG, src=SRC["ca"])
sc(1, AI("wardroom_meeting", title="영국 순양함 케냐함의 회의", date="1950. 8. 17", sub="재연"), label=DRAMA, src=SRC["ca"])
sc(1, WS(ship([[125.6, 36.6], [125.9, 37.0]], "영국", "blue", 0, 3, color=CC), ship([[125.8, 36.2], [126.0, 36.7]], "캐나다", "blue", 0.2, 3, color=CC), K([[126.1, 36.4], [126.2, 36.9]], "한국", 0.4, 3)), src=SRC["ca"])
sc(1, text("금강산함 함장 이희정 중령", "dark", "캐나다 공식사 영문 표기 Lee Hi Yung"), src=SRC["ca"])
sc(1, W([UD(0.5, 760, "애서배스칸", "캐나다 구축함 · 함장 웰랜드 중령")], bg="sea", title="애서배스칸"), src=SRC["ca"])
sc(1, GY(LOCK("deokjeok", 0.4, "다음 목표")), src=SRC["ca"])
sc(1, GY(mark("deokjeok", "red", 0), badge("deokjeok", "덕적도", RED, 0.1, -70)))
sc(1, punch("왜 하필 덕적도?"))
sc(1, GY(mark("incheon", "blue", 0), mark("deokjeok", "red", 0), dash_b([[126.62, 37.47], [126.12, 37.235]], 0.2)), hook={"hud": [HUD("약 50km", "인천 ↔ 덕적도", "직선 거리", on="오십 킬로미터")]})
sc(1, GY(CHL(0.1), mark("deokjeok", "red", 0), LOCK([126.2, 37.2], 0.4, "바닷길 입구")))
sc(1, GY(CHL(0), WATCH(WATCH_DJ, 0.1), ring(WATCH_DJ, 15, "내려다보이는 바다", YEL, 0.4)))
sc(1, GY(CHL(0), WATCH(WATCH_DJ, 0), ring(WATCH_DJ, 15, None, RED, 0), badge("deokjeok", "늘 감시당하는 바다", "#111", 0.4, -80)))
sc(2, stage([C("kr_point", 0.38, 520, at=0.05, face="determined", prop="officer", anim="bounce")], [pop("bubble", 0.64, 0.28, "덕적도부터!", at=0.1), pop("label", 0.66, 0.6, "섬 하나씩 차례로", at=0.5)]))
sc(1, GY(CHL(0), dash_b([[126.3, 37.15], [126.12, 37.235]], 0.1), dash_b([[126.3, 37.15], [126.465, 37.255]], 0.5)))
sc(1, W([UD(0.5, 760, "애서배스칸", "함포 지원")], bg="sea", title="캐나다 구축함의 약속"), src=SRC["ca"])
sc(1, GY(LOCK("deokjeok", 0.2, "이튿날 새벽")), date="1950. 8. 17", clock="밤")
sc(1, AI("sailors_rifles", title="소총을 받아 든 수병들", sub="재연"), label=DRAMA)
sc(1, phl("navy_703", "1950. 12", "전투 배치에 선 한국 해군 703함 승조원들 (참고)"))
sc(1, troops(12, side="kr", cols=6, title="해군 육전대", labels=[{"x": 0.5, "y": 0.8, "text": "약 120명 · 아이콘 1개 = 10명", "on": "백이십", "color": "blue"}]), src=SRC["ca"])
sc(1, GY(*[K([[126.0 + 0.08 * i, 37.1 + 0.02 * i]], None, 0) for i in range(4)]), clip=clip("월간중앙 연재 (요지)", "함정마다\n[[10명씩]] 차출", at=0.3, recreated=False), src=SRC["novel"])
sc(1, text("일등병조 박동진", "dark", "육전대 1소대 1분대장"), src=SRC["nd"])
sc(1, PEN(mark("mungyeong", "blue", 0.1), LOCK("mungyeong", 0.2, "문경 · 박동진의 고향")), date="1949", src=SRC["nm"])
sc(1, troops(10, side="kr", cols=10, title="1소대 1분대", labels=[{"x": 0.5, "y": 0.8, "text": "맨 앞 · 분대장 박동진", "on": "분대장", "color": "blue"}]), src=SRC["nd"])
sc(1, DJ(*[BO(p) for p in DJ_BOATS], LOCK("jinri", 0.2, "맨 앞에서 섬에 오르는 자리")))
sc(1, W([{"kind": "cannon", "x": 0.3, "y": 0.6, "w": 420, "label": "배 위의 대포", "sub": "섬에선 없음"}, {"kind": "cannon", "x": 0.74, "y": 0.62, "w": 320, "label": "소총 한 자루", "sub": "섬에 오르면 전부"}], bg="blueprint", title="섬에 오르는 순간"))
sc(1, stage([C("kr_shrug", 0.6, 500, at=0.05, face="worried+sweat", prop="helmet", flip=True, anim="tilt")], [pop("bubble", 0.3, 0.3, "이걸로 섬을?", at=0.1)]))
sc(1, AI("night_deck", title="잠 못 드는 밤", sub="재연"), label=DRAMA)
sc(1, DJ(mark("deokjeok", "red", 0), badge("deokjeok", "적 병력 · 알 수 없음", "#111", 0.2, -90)))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), *[red_a(a, 0.1) for a in NKP], badge("daegu", "하루가 다르게 나빠지는 전황", RED, 0.3, -70)))
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), *[red_a(a, 0) for a in NKP]), date="1950. 8")
sc(1, DJ(*[BO(p[:1]) for p in DJ_BOATS], CA()), clock="05:30 무렵", hudCta={"at": 0.1, "dur": 5})
next_act()

# ===== 제4막 덕적도의 새벽 =====
sc(1, DJ(CA(), *[BO(p[:1]) for p in DJ_BOATS]), chapter={"num": "제4막", "title": "덕적도의 새벽"}, date="1950. 8. 18", clock="06:00", legend=LEG, src=SRC["ca"])
sc(1, DJ(CA(), mark("djpeak", "red", 0), LOCK("djpeak", 0.3, "덕적도 산등성이")))
sc(1, W([UD()], shots=[{"from": 0, "to": [0.95, 0.4], "n": 3, "kind": "shell", "at": 0.2, "dur": 1.4}], bg="sea", title="먼저 입을 연 구축함"), src=SRC["ca"])
sc(1, DJ(CA(), shock([[126.095, 37.215], [126.1, 37.218]], 0.2), LOCK("seopo", 0.4, "서포리")), sfx=FAR(0.1), src=SRC["ca"])
sc(1, DJ(CA(), mark("seopo", "red", 0), badge("seopo", "북한 쪽 섬 지휘부", RED, 0.2, -80)), src=SRC["ca"])
sc(1, DJ(CA(), shock([[126.095, 37.215], [126.1, 37.212], [126.092, 37.22]], 0.1, 0.6)), hook={"hud": [HUD("94발", "애서배스칸의 고폭탄", "캐나다 기록", on="아흔네", color=RED)]}, src=SRC["ca"])
sc(1, AI("destroyer_fire", title="아흔네 발의 포탄", sub="재연"), label=DRAMA)
sc(1, DJ(CA(), shock([[126.095, 37.215]], 0), *[BO(p, at=0.1, dur=4) for p in DJ_BOATS]), sfx=WATER(0.2))
sc(1, AI("boats_beach", title="덕적도 해안에 오른 수병들", date="1950. 8. 18", sub="재연"), label=DRAMA, src=SRC["ca"])
sc(1, DJ(*[BO(p[1:]) for p in DJ_BOATS], mark("jinri", "blue", 0.1), blue_a([[126.15, 37.232], [126.13, 37.24], [126.115, 37.245]], 0.3)), src=SRC["ic"])
sc(1, DJ(mark("jinri", "blue", 0), red_a([[126.12, 37.238], [126.105, 37.25]], 0.1), unit([126.105, 37.25], "적", "red", 0.2)))
sc(1, DJ(mark("jinri", "blue", 0), blue_a([[126.135, 37.238], [126.11, 37.248]], 0.1, 1.2), badge([126.12, 37.243], "1분대 · 박동진", "#2e66d8", 0.3, -70)), src=SRC["nd"])
sc(1, AI("ridge_chase", title="산으로 쫓아 올라간 1분대", sub="재연"), label=DRAMA)
sc(1, DJ(mark("djpeak", "red", 0), badge("djpeak", "정규군 없음 · 내무서원", "#111", 0.2, -80)), src=SRC["novel"])
sc(1, DJ(mark("deokjeok", "blue", 0.1), LOCK("deokjeok", 0.3, "해 지기 전 점령")), clock="해 질 무렵", src=SRC["ca"])
sc(1, DJ(mark("deokjeok", "blue", 0)), hook={"hud": [HUD("0명", "공격한 쪽 사상자", "캐나다 기록", on="한 명도")]}, src=SRC["ca"])
sc(1, DJ(mark("deokjeok", "blue", 0), badge("deokjeok", "첫 상륙 · 성공", "#2e66d8", 0.2, -80)))
sc(1, DJ(mark("jinri", "blue", 0), mark("djpeak", "blue", 0.1), badge("djpeak", "수병들의 첫 상륙전", "#2e66d8", 0.2, -80)))
sc(1, DJ(CA(), BO([[126.15, 37.225], [126.07, 37.2]], None, 0.1, 3)), src=SRC["ca"])
sc(1, AI("aid_deck", title="구축함 위로 실려 온 섬 주민들", sub="재연"), label=DRAMA, src=SRC["ca"])
sc(1, DJ(CA(), badge(ATH, "주민 치료", "#2e66d8", 0.2, -80)), clip=clip("캐나다 공식사 (요지)", "배 위에서\n[[다친 주민들을 치료]]", at=0.3), src=SRC["ca"])
sc(1, DJ(mark("jinri", "blue", 0), mark("seopo", "blue", 0)), clip=clip("덕적도", "그 섬에는\n[[사람들이 살고 있었다]]", at=0.2))
sc(1, DJ(CA(), mark("deokjeok", "blue", 0)), date="1950. 8. 19", src=SRC["ca"])
sc(1, W([{"kind": "cannon", "x": 0.5, "y": 0.6, "w": 560, "label": "기관단총", "sub": "캐나다 해군이 빌려준 총"}], bg="blueprint", title="빌려준 총",
        counters=[{"to": 20, "unit": "정", "label": "기관단총", "on": "스무 정"}, {"to": 6000, "unit": "발", "label": "실탄", "on": "육천 발"}]), src=SRC["ca"])
sc(1, AI("smg_training", title="총 쓰는 법을 가르치는 캐나다 하사관", sub="재연"), label=DRAMA, src=SRC["ca"])
sc(1, stage([C("kr_salute", 0.4, 500, at=0.05, face="sparkle", prop="helmet", anim="bounce")], [pop("bubble", 0.66, 0.3, "이거면 된다!", at=0.2)]))
sc(1, W([{"kind": "cannon", "x": 0.5, "y": 0.6, "w": 560, "label": "기관단총", "sub": "가까운 거리 · 빗발치는 총알"}], shots=[{"from": 0, "to": [0.95, 0.55], "n": 5, "kind": "shell", "at": 0.2, "dur": 0.8}], bg="blueprint", title="기관단총"))
sc(1, GY2(mark("deokjeok", "blue", 0), LOCK("yeongheung", 0.3, "다음 섬")), src=SRC["ca"])
sc(1, GY2(mark("deokjeok", "blue", 0), dash_b([[126.12, 37.235], [126.465, 37.255]], 0.2)))
sc(1, GY2(CHL(0.1), mark("yeongheung", "red", 0.2), ring(WATCH_YH, 8, "물길 코앞", YEL, 0.4)))
sc(1, GY2(CHL(0), mark("yeongheung", "red", 0), badge("yeongheung", "영흥도", RED, 0.1, -70)))
next_act()

# ===== 제5막 영흥도의 수류탄 =====
sc(1, YH(*[BO(p, at=0.1 * i, dur=4) for i, p in enumerate(YH_BOATS)]), chapter={"num": "제5막", "title": "영흥도의 수류탄"}, date="1950. 8. 20", clock="새벽", legend=LEG, src=SRC["nd_ic"])
sc(1, YH(mark("yeongheung", "red", 0), LOCK("yeongheung", 0.2, "목표 · 영흥도")))
sc(1, GY(mark("incheon", "blue", 0), mark("yeongheung", "red", 0), dash_b([[126.62, 37.47], [126.465, 37.255]], 0.2)), hook={"hud": [HUD("20~30km", "인천 ↔ 영흥도", "직선 거리", on="이삼십")]})
sc(1, GY2(CHL(0.1), mark("yeongheung", "red", 0), LOCK([126.45, 37.31], 0.3, "섬 앞을 지나는 바닷길")))
sc(1, GY2(CHL(0), badge("yeongheung", "인천의 현관", "#111", 0.3, -80)))
sc(1, punch("기록마다 다르다"))
sc(1, YH(CA([[126.385, 37.228]], "캐나다 구축함"), badge([126.385, 37.228], "캐나다 공식사 1965", "#2e66d8", 0.2, -80)), src=SRC["ca"])
sc(1, YH(CA([[126.385, 37.228]], "캐나다 구축함"), shock([[126.452, 37.248], [126.47, 37.255], [126.48, 37.24]], 0.1, 0.7), *[BO(p, at=0.4, dur=3) for p in YH_BOATS]),
   clip=clip("캐나다 공식사 (요지)", "다섯 마을 포격 뒤\n[[저항 없이 상륙]]", at=0.4), src=SRC["ca"])
sc(1, YH(mark("yeongheung", "blue", 0.1)), clock="18:00", clip=clip("캐나다 공식사 (요지)", "저녁 6시까지\n[[섬을 장악]]", at=0.2), src=SRC["ca"])
sc(1, YH(mark("yeongheung", "blue", 0), badge("yeongheung", "비교적 순조로운 상륙?", "#2e66d8", 0.2, -80)))
sc(1, YH(mark("yhpeak", "red", 0), badge("yhpeak", "한국 쪽 기록 · 보훈처", RED, 0.2, -80)), src=SRC["nd"])
sc(1, YH(red_a([[126.47, 37.235], [126.455, 37.245]], 0.1), clash([126.458, 37.243], 0.3)), clip=clip("한국 쪽 기록 (요지)", "적의\n[[격렬한 저항]]", at=0.3), src=SRC["nd"])
sc(1, cmp("캐나다 기록", "저항 없이", "한국 기록", "격렬한 저항", "blue", "red"))
sc(1, YH(mark("naeri", "blue", 0), mark("yhpeak", "red", 0.2)), clip=clip("두 기록", "해안은 조용 ·\n[[섬 안쪽은 격전]]?", at=0.3))
sc(1, YH(mark("naeri", "blue", 0), unit("yhpeak", "적 진지", "red", 0.2, True)))
sc(1, YH(blue_a([[126.452, 37.248], [126.458, 37.242]], 0.1), badge([126.455, 37.245], "1분대", "#2e66d8", 0.3, -70)), src=SRC["nd"])
sc(1, AI("hillside_dugout", title="산비탈에 숨은 적 진지", sub="재연"), label=DRAMA, src=SRC["nd"])
sc(1, YH(unit("yhpeak", "적 진지", "red", 0), mark([126.456, 37.244], "blue", 0.1, "멈춰")), src=SRC["nd"])
sc(2, stage([C("kr_point", 0.4, 520, at=0.05, face="determined", prop="helmet", anim="enter")], [pop("bubble", 0.66, 0.3, "나 혼자 간다", at=0.1), pop("bubble", 0.66, 0.6, "엄호만 해 줘", at=0.55)]))
sc(1, AI("grenade_hand", title="수류탄을 쥔 손", sub="재연"), label=DRAMA)
sc(1, YH(unit("yhpeak", "적 진지", "red", 0), blue_a([[126.456, 37.244], [126.459, 37.239]], 0.1, 0.8)), src=SRC["nd"])
sc(1, AI("grenade_run", title="홀로 뛰어든 분대장", sub="재연"), label=DRAMA, src=SRC["nd"])
sc(1, YH(unit("yhpeak", "적 진지", "red", 0), clash([126.459, 37.239], 0.1, 0.8)), src=SRC["nd"])
sc(1, AI("hillside_dugout", kb="out", title="두 번째 수류탄", sub="재연"), label=DRAMA, src=SRC["nd"])
sc(1, black("일등병조 박동진", "1950. 8. 20 · 영흥도"), src=SRC["nd"])
sc(1, text("부분대장 이삼재", "dark", "분대장의 뒤를 이어"), src=SRC["nd"])
sc(1, YH(unit("yhpeak", "적 진지", "red", 0), shock([[126.458, 37.242]], 0.2, 0.6)), src=SRC["nd"])
sc(1, YH(unit("yhpeak", "적 진지", "red", 0), blue_a([[126.452, 37.248], [126.459, 37.239]], 0.2, 1.4)), src=SRC["nd"])
sc(1, AI("squad_charge", title="한꺼번에 돌격한 분대원들", sub="재연"), label=DRAMA, src=SRC["nd"])
sc(1, YH(mark("yeongheung", "blue", 0.1), LOCK("yeongheung", 0.3, "영흥도 탈환")), src=SRC["nd"])
sc(1, YH(mark("yeongheung", "blue", 0)), hook={"hud": [HUD("4명", "구출된 국군 포로", "한국 기록", on="네 명")]}, src=SRC["nd"])
sc(1, GY2(mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0.2)), hook={"hud": [HUD("3일", "두 섬 탈환", "8. 18 ~ 8. 20", on="사흘")]}, src=SRC["ca_nd"])
sc(1, GY2(CHL(0.1), mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0)), stamp={"text": "감시 초소 제거", "on": "치워진", "x": 0.5, "y": 0.35})
sc(1, TL([{"date": "8. 12", "text": "작전 명령", "at": 0.0}, {"date": "8. 18", "text": "덕적도", "at": 0.2}, {"date": "8. 20", "text": "영흥도", "on": "여드레"}]), src=SRC["plan"])
sc(1, YH(mark("yeongheung", "blue", 0), LOCK("simnipo", 0.3, "다음 사람들의 발판")))
next_act()

# ===== 제6막 섬에 남은 눈 =====
sc(1, SC(BO(SPY[:3], "고깃배", 0.1, 4), mark("busan", "blue", 0)), chapter={"num": "제6막", "title": "섬에 남은 눈"}, date="1950. 8. 18", clock="새벽", legend=LEG, src=SRC["xray"])
sc(1, AI("fishing_boat_night", title="고깃배로 꾸민 첩보선", sub="재연"), label=DRAMA, hook={"hud": [HUD("17명", "해군 첩보대", on="열일곱")]}, src=SRC["xray"])
sc(1, SC(BO(SPY[2:4], "첩보선", 0, 3), badge(SPY[3], "첩보대장 · 함명수 소령", "#2e66d8", 0.2, -70)), src=SRC["xray2"])
sc(1, GY(mark("incheon", "red", 0), dash_b(INFIL[0], 0.2)), clip=clip("임무", "인천과 서울의\n[[적 사정]]을 캐낸다", at=0.3), src=SRC["lim"])
sc(1, checklist("알아내야 할 것", [{"text": "해안포 위치", "on": "해안포"}, {"text": "물길의 기뢰", "on": "기뢰"}, {"text": "적 병력", "on": "병력"}]), src=SRC["xray2"])
sc(1, phl("macarthur_ship", "1950. 9", "상륙을 지켜보는 맥아더 장군 일행"))
sc(1, GY(mark("yeongheung", "blue", 0), *[dash_b(p, 0.1 * i) for i, p in enumerate(INFIL)], LOCK("incheon", 0.4, "작전명 · 엑스레이")), src=SRC["xray"])
sc(1, GY(mark("incheon", "red", 0), mark("wolmi", "red", 0.1), LOCK("incheon", 0.2, "적의 속을 들여다본다")))
sc(1, SC(BO(SPY, "첩보선", 0, 6)), date="1950. 8. 24", hook={"hud": [HUD("6일", "부산 → 영흥도", on="엿새")]}, src=SRC["xray"])
sc(1, AI("school_hq", title="섬 초등학교 교실의 첩보대 본부", sub="재연"), label=DRAMA, src=SRC["xray"])
sc(1, YH(mark("simnipo", "blue", 0), unit("naeri", "섬 청년 30여 명", "blue", 0.2)), src=SRC["xray"])
sc(1, GY(mark("yeongheung", "blue", 0), *[dash_b(p, 0.1 + 0.2 * i) for i, p in enumerate(INFIL)], mark("seoul", "red", 0.4), mark("suwon", "red", 0.6)), src=SRC["lim"])
sc(1, GY(mark("yeongheung", "blue", 0), dash_b([[126.98, 37.57], [126.5, 37.27]], 0.1), badge("yeongheung", "모여드는 정보", "#2e66d8", 0.4, -80)))
sc(1, GY(ship([[125.9, 36.95], [126.12, 37.2], [126.465, 37.255]], "클라크 일행", "blue", 0.1, 4, color=BT, size=0.6)), date="1950. 9. 1", src=SRC["clark"])
sc(1, YH(mark("simnipo", "blue", 0), badge("simnipo", "미 해군 클라크 대위", "#2e66d8", 0.2, -80)), clip=clip("맥아더 사령부", "상륙 지점을\n[[직접 확인하라]]", at=0.4), src=SRC["clark"])
sc(1, AI("tide_measure", title="물때와 갯벌을 재는 사람들", sub="재연"), label=DRAMA, src=SRC["clark"])
sc(1, IC(mark("wolmi", "red", 0), ring("wolmi", 5, "갯벌", YEL, 0.1)), clip=clip("클라크의 확인 (요지)", "일본 조석표는\n[[정확하다]]", at=0.3), src=SRC["clark"])
sc(1, TL([{"date": "물때", "text": "만조 시각", "at": 0.0}, {"date": "9. 15", "text": "상륙 날짜", "at": 0.3}, {"date": "새벽 · 저녁", "text": "상륙 시각", "on": "시각"}]))
sc(1, YH(unit("naeri", "섬 방위대", "blue", 0.1)), hook={"hud": [HUD("114명", "섬 방위대", "클라크 기록", on="백십사")]}, src=SRC["clark"])
sc(1, YH(mark("yeongheung", "blue", 0), unit("daebu", "북한군", "red", 0.2, True)))
sc(1, YH(unit("daebu", "북한군", "red", 0.1), LOCK("daebu", 0.3, "대부도")), src=SRC["clark"])
sc(1, YH(*[NJ([[JUNKS[0][0], JUNKS[0][1] - 0.008 * i], [JUNKS[1][0], JUNKS[1][1] - 0.008 * i]], None, 0.1, 4) for i in range(6)], unit("daebu", "북한군", "red", 0)),
   hook={"hud": [HUD("6척", "적 고깃배", "80~90명", on="여섯 척", color=RED)]}, src=SRC["clark"])
sc(1, AI("junk_fight", title="바다에서 막아 낸 고깃배들", sub="재연"), label=DRAMA, src=SRC["clark"])
sc(1, YH(unit("daebu", "북한군", "red", 0), mark("yeongheung", "blue", 0)), date="1950. 9. 14", clock="새벽", src=SRC["xray"])
sc(1, TL([{"date": "9. 14", "text": "오늘", "at": 0.0}, {"date": "9. 15", "text": "인천 상륙", "on": "하루"}]))
sc(1, AI("school_hq", kb="out", title="철수 명령", sub="재연"), label=DRAMA, src=SRC["xray"])
sc(1, YH(*[red_a(a, 0.1) for a in NK_ATK], unit("daebu", "북한군", "red", 0)), clock="02:00 무렵", src=SRC["xray"])
sc(1, YH(*[red_a(a, 0) for a in NK_ATK]), hook={"hud": [HUD("1개 대대", "기습한 북한군", "한국 기록", on="대대", color=RED)]}, src=SRC["lim"])
sc(1, YH(*[red_a(a, 0) for a in NK_ATK], BO(ESCAPE, "탈출", 0.1, 4)), hook={"hud": [HUD("11명", "배로 탈출", on="열한")]}, src=SRC["xray"])
sc(1, YH(*[red_a(a, 0) for a in NK_ATK], unit("simnipo", "남은 6명", "blue", 0.1)), src=SRC["xray"])
sc(1, AI("lonely_island", kb="out", title="적을 끌어들인 두 대원", sub="재연"), label=DRAMA, src=SRC["xray"])
sc(1, YH(*[red_a(a, 0) for a in NK_ATK], red_a([[126.5, 37.29], [126.49, 37.28]], 0.2), unit("simnipo", "포위", "blue", 0.1)), src=SRC["lim"])
sc(1, black(" "))
sc(1, black("상륙 작전을 지키려고"), src=SRC["lim"])
sc(1, black("임병래 중위 · 홍시욱 하사", "1950. 9. 14 · 영흥도"), src=SRC["xray2"])
sc(1, text("임병래 중위 · 홍시욱 하사", "dark", "평양 태생 장교 · 21살 하사"), src=SRC["lim"])
sc(1, AI("burned_village", kb="out", title="섬에 남은 또 하나의 기록", sub="재연"), label=DRAMA)
sc(1, YH(mark("yeongheung", "blue", 0)), hook={"hud": [HUD("50여 명", "북한군에게 살해된 주민", "클라크 관련 기록", on="오십여")]}, src=SRC["clark"])
sc(1, doc("진실화해위원회 조사 보고서", [{"text": "덕적도 · 영흥도 · 1950. 8 ~ 9", "at": 0.1}, {"text": "해군 육전대·첩보대에 의한 민간인 희생", "at": 0.5}], stamp="2010", org="진실·화해를위한과거사정리위원회", note="2010. 6 · 내용 요약"), src=SRC["truth"])
sc(1, YH(mark("yeongheung", "red", 0), mark([126.49, 37.278], "red", 0.1)), hook={"hud": [HUD("41명+", "위원회가 확인한 희생자", "진술은 100~150명", on="마흔한", color=RED)]}, src=SRC["truth"])
sc(1, GY2(mark("deokjeok", "red", 0), mark("yeongheung", "red", 0)), clip=clip("두 섬", "전쟁의 양쪽 끝에서\n[[모두 상처를 입은 섬]]", at=0.2))
sc(1, AI("dark_beach", kb="out", title="영웅담 하나로 남길 수 없는 섬", sub="재연"), label=DRAMA)
next_act()

# ===== 제7막 한 달 먼저 연 바닷길 =====
sc(1, GY(CHL(0), mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0)), chapter={"num": "제7막", "title": "한 달 먼저 연 바닷길"}, legend=LEG)
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, RS(0))
sc(1, RS(1, "서해를"))
sc(1, WS(K([[126.0, 35.5], [126.1, 36.6], [126.2, 37.15]], None, 0, 4), line(NAK, 0, CYA)))
sc(1, GY(WATCH(WATCH_DJ, 0), WATCH(WATCH_YH, 0), K([[126.25, 37.15]])))
sc(1, TL([{"date": "8. 12", "text": "상륙 계획", "at": 0.0}, {"date": "8. 18", "text": "첫 섬", "on": "엿새"}]), src=SRC["plan"])
sc(1, RS(2, "수병들"))
sc(1, troops(12, side="kr", cols=6, title="군함에서 떼어 낸 수병들", labels=[{"x": 0.5, "y": 0.8, "text": "해군 육전대 약 120명", "at": 0.3, "color": "blue"}]), src=SRC["ca"])
sc(1, AI("sailors_rifles", kb="out", title="밧줄을 잡던 손", sub="재연"), label=DRAMA)
sc(1, YH(mark("yhpeak", "blue", 0), badge("yhpeak", "박동진 · 1950. 8. 20", "#2e66d8", 0.2, -80)), src=SRC["nd"])
sc(1, RS(3, "함께"))
sc(1, W([UD(0.3, 560, "캐나다 구축함", "포탄 · 기관단총"), UP(0.75, 420, "한국 구잠함", "육전대")], bg="sea", title="함께 지킨 바다"), src=SRC["ca"])
sc(1, GY2(mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0), badge("yeongheung", "한국·영국·캐나다", "#2e66d8", 0.3, -80)))
sc(1, RS(4, "눈과"))
sc(1, YH(mark("yeongheung", "blue", 0), *[dash_b(p, 0.1 * i) for i, p in enumerate(INFIL)]), src=SRC["xray_lim"])
sc(1, GY(CHL(0.1), mark("wolmi", "red", 0.2, "해안포"), mark([126.52, 37.38], "red", 0.4, "물길")), clip=clip("섬을 거쳐 간 정보", "해안포 · 물길 ·\n[[물때]]", at=0.3))
sc(1, YH(mark("simnipo", "blue", 0)), clip=clip("1950. 9. 14", "정보를 지킨\n[[두 대원]]", at=0.2))
sc(1, punch("이 한 달은 무엇을 바꿨을까?"))
sc(1, GY(*[ship(FLEET[i:], None, "blue", 0.1 * i, 6, color=KC, size=0.8) for i in range(0, 4)]), date="1950. 9. 15", hook={"hud": [HUD("260척+", "인천 상륙 함대", on="이백육십", color=YEL)]}, src=SRC["plan"])
sc(1, GY(CHL(0), mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0), ship(FLEET[3:], None, "blue", 0, 4, color=KC, size=0.8)))
sc(1, phl("wolmi_bombard", "1950. 9. 13", "인천 물길로 올라가 월미도를 포격하는 미 구축함들"))
sc(1, phl("inchon_lcvp", "1950. 9. 15", "인천으로 향하는 상륙정"))
sc(1, phl("seawall", "1950. 9. 15", "인천 해안 방벽을 넘는 미 해병대"))
sc(1, PEN(blue_a(TO_SEOUL, 0.1), mark("seoul", "blue", 0.4), LOCK("seoul", 0.5, "서울 수복")), date="1950. 9. 28")
sc(1, FR(line(NAK, 0, CYA), line(NAK_E, 0, CYA), *[blue_a([[a[1][0], a[1][1]], [a[0][0], a[0][1]]], 0.1) for a in NKP]), src=SRC["nhhc"])
sc(1, GY(CHL(0), mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0), mark("incheon", "blue", 0), badge("incheon", "두 섬만의 승리는 아니다", "#111", 0.3, -80)))
sc(1, GY(CHL(0), mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0), LOCK("incheon", 0.3, "문고리를 먼저 잡은 사람들")))
SOMBER = nid()
sc(1, AI("lighthouse_dark", title="꺼져 있던 등대", sub="재연"), label=DRAMA)
sc(1, GY2(mark("palmi", "blue", 0.2), LOCK("palmi", 0.3, "팔미도")), date="1950. 9. 14 밤")
sc(1, GY2(mark("palmi", "blue", 0), ring("palmi", 3, "다음 편 · 팔미도의 불빛", YEL, 0.2)))
sc(1, text("을지무공훈장 추서", "dark", "임병래 중위 · 홍시욱 하사 · 1954"), src=SRC["xray2"])
sc(1, phl("pkg", None, "임병래함·홍시욱함과 같은 급 유도탄고속함 (참고)"), src=SRC["xray2"])
sc(1, YH(mark("yeongheung", "blue", 0), badge("yeongheung", "해군 영흥도 전적비", "#2e66d8", 0.2, -80)), src=SRC["memo"])
sc(1, text("2016년 8월의 전쟁영웅", "dark", "일등병조 박동진 · 국가보훈처"), src=SRC["nd"])
sc(1, GY2(mark("deokjeok", "blue", 0.1), mark("yeongheung", "blue", 0.2)))
sc(1, GY(CHL(0.1), mark("deokjeok", "blue", 0), mark("yeongheung", "blue", 0), LOCK("incheon", 0.4, "인천")))
sc(1, AI("sea_flowers", title="그 섬을 기억하며", sub="재연"), label=DRAMA)
sc(1, {"type": "endcard", "title": "덕적도·영흥도에서\n쓰러진 사람들을 기억하며", "q": pin("pkg_sea")}, tail=1.0)
assert CUR["i"] == len(ACTS[7]), (CUR, len(ACTS[7]))

# ===== 재연 일러스트 =====
REUSE = {"sea_flowers": "ep39-koreastrait"}
TAIL = ", cinematic photorealistic reenactment, August 1950 Korea west coast islands, muted desaturated film color, 35mm documentary still, film grain, faces not identifiable, absolutely no flags, no banners, no text, no letters, no numbers, no hull numbers, no modern buildings, no modern boats."
SAIL = "clearly East Asian Korean young sailors in 1950 plain white navy jumpers and plain steel helmets, no insignia, no stars"
DD = "a grey 1945 British-style destroyer warship with two gun turrets and one funnel"
NEW = {
    "boats_dawn": "Dawn over a calm grey sea in August 1950, several small open wooden motor boats packed with " + SAIL + " holding rifles heading toward a dark green hilly island, seen from behind the boats, wide shot",
    "destroyer_fire": "Early morning at sea, " + DD + " firing its forward guns toward a small hilly island, orange muzzle flashes and smoke, seen from the side at a distance, calm sea",
    "dark_beach": "A deserted rocky beach of a small Korean island at grey dawn, pine trees on a dark hill, calm sea, empty, somber mood, no people",
    "lonely_island": "A small hilly Korean island seen from the sea at dusk, dark silhouette of pine trees, thin smoke rising from behind the hill, gloomy cloudy sky, no people",
    "burned_village": "A small poor 1950 Korean fishing village with thatched-roof houses on an island, a few houses burned with thin smoke, empty dirt paths, grey sky, no people, somber",
    "island_lookout": "Seen from behind, the silhouette of a soldier in a plain khaki 1950 uniform and soft field cap standing on a rocky hilltop of an island with binoculars, looking down at a wide sea with tiny ships, no red stars, no insignia",
    "wardroom_meeting": "1950, inside the dim wardroom of a British cruiser, several naval officers in white and khaki uniforms leaning over a large blank sea chart on a table, seen from behind and above, faces not visible, no writing on the chart",
    "sailors_rifles": "Night on the deck of a small warship in August 1950, " + SAIL + " receiving old rifles from a wooden crate under a dim lamp, seen from behind, tense mood",
    "night_deck": "Night on the open deck of a small warship anchored off a dark island, a few " + SAIL + " sitting quietly against the rail looking at the island, moonlight on the water, seen from behind",
    "boats_beach": "Morning in August 1950, " + SAIL + " jumping from small wooden boats and wading ashore onto a pebbly island beach with rifles, smoke rising behind the village, seen from the sea behind them",
    "ridge_chase": "Morning in August 1950, " + SAIL + " climbing a steep pine-covered island ridge with rifles, crouching low, seen from behind and below",
    "aid_deck": "1950, on the grey steel deck of a destroyer, sailors in white uniforms tending to injured Korean villagers in plain white clothes lying on blankets, bandages, seen from a distance, faces not visible, no blood",
    "smg_training": "1950 on a warship deck, a foreign navy petty officer in a dark uniform showing a group of " + SAIL + " how to hold a submachine gun, seen from behind, daylight",
    "hillside_dugout": "A dark earthen dugout bunker hidden among rocks and low pine trees on a steep island hillside, a rifle barrel faintly visible in the opening, gloomy light, no people visible",
    "grenade_hand": "Close-up of a young man's hand gripping an old round hand grenade, a navy jumper sleeve, blurred pine hillside behind, dramatic light, no blood",
    "grenade_run": "August 1950, the dark silhouette of a lone sailor in a plain steel helmet running uphill through low pine trees toward a hillside bunker, smoke and dust around, seen from far behind",
    "squad_charge": "August 1950, a small group of " + SAIL + " charging uphill together through smoke on a pine-covered island slope, seen from behind, dust and gunsmoke",
    "fishing_boat_night": "Night in August 1950, an old wooden Korean fishing boat with a small sail motoring quietly along a dark coast, a few men in plain civilian clothes on deck, moonlit sea, seen from a distance",
    "school_hq": "1950, inside an old empty rural Korean wooden classroom used as a secret headquarters, a dim oil lamp on a desk, a hand-drawn blank map pinned on the wall, a radio set, no people, no writing",
    "tide_measure": "1950, two men in a small wooden boat on the edge of a vast muddy tidal flat at low tide measuring the water depth with a long pole, wide grey sky, seen from far away",
    "junk_fight": "Night at sea in September 1950, several old wooden Korean junk sailboats exchanging rifle fire, small muzzle flashes over dark water, seen from a distance",
    "lighthouse_dark": "Night in September 1950, a small white lighthouse on a rocky islet with its lamp still dark, calm black sea, faint stars, wide shot, no people",
}
NEW = {k: v + TAIL for k, v in NEW.items()}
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

# 출처: 숫자가 들어간 문장에 src가 없으면 기본 [1, 3] (캐나다 공식사 · 보훈처 전쟁영웅 기사 — research.md)
for s in S:
    if "src" not in s and any(ch.isdigit() for l in s["lines"] for ch in (l if isinstance(l, str) else l["t"])):
        s["src"] = [1, 3]

# 지도 위 배 이름표 정리: 같은 배 끝점에 badge·lock이 있으면 그 배 이름표는 뺀다 (겹침 방지)
for s_ in S:
    v_ = s_["visual"]
    if v_.get("type") != "map":
        continue
    pts_ = [tuple(it["p"]) if isinstance(it.get("p"), list) else tuple(P[it["p"]][:2]) for it in v_["items"] if it.get("k") in ("badge", "lock") and it.get("p") is not None]
    for it in v_["items"]:
        if it.get("k") == "ship" and it.get("label") and any(abs(it["path"][-1][0] - q[0]) < 0.06 and abs(it["path"][-1][1] - q[1]) < 0.06 for q in pts_):
            del it["label"]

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
         {"id": "tension", "from": sid(chap[2]), "to": sid(chap[3] - 1), "volume": 0.17},
         {"id": "march", "from": sid(chap[3]), "to": sid(chap[5] - 1), "volume": 0.16},
         {"id": "analysis", "from": sid(chap[5]), "to": prev_id(SOMBER), "volume": 0.16},
         {"id": "somber", "from": SOMBER, "to": ids[-1], "volume": 0.17}]
(HERE / "photo_pins.json").write_text(json.dumps(PINS, ensure_ascii=False, indent=1), encoding="utf-8")
board = {"title": "덕적도·영흥도 선제 작전", "subtitle": "한 달 먼저 연 인천의 바닷길 · 1950", "style": 2, "tts_mode": "act", "sfx_policy": "doc", "bgm_rel_db": -24, "sub_max": 28, "sync_limit": 0.5,
         # 2026-11-24 지도사 방식 화면·목소리 표준 (첫 편) — 채널 목소리 승현 · eleven_v3 · 배속 없음 · 쉼 0.65초
         "look": "archive", "sub_style": "dark", "map_tone": "day", "tts_model": "eleven_v3", "tempo": 1.0, "max_pause": 0.65, "card_max": 0.25,
         "voice": "0mlAtfsvMzFpppUuNWkV", "voice_settings": {"stability": 0.5, "similarity_boost": 0.78},
         "target_sec": 1230, "midrolls": MID, "places": P, "views": V, "music": music, "ai_images": AIMG, "scenes": S}
(HERE / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=1), encoding="utf-8")
cnt = collections.Counter(s["visual"]["type"] for s in S)
w = collections.Counter()
for s in S:
    w[s["visual"]["type"]] += sum(len(say(l)) for l in s["lines"]) + 8
CARDS = {"text", "black", "punch", "checklist", "reasons", "bars", "compare", "versus", "factors", "gauges", "weekbar", "hanja"}
tot = sum(w.values())
print("scenes", len(S), "chars", sum(len(say(l)) for s in S for l in s["lines"]), "mid", MID, "chap", [sid(i) for i in chap], "ai", len(AIMG), "pins", len(PINS))
print("types", dict(cnt))
print(f"추정 비율: 지도 {w['map'] / tot:.0%} · 카드 {sum(v for k, v in w.items() if k in CARDS) / tot:.0%}")

