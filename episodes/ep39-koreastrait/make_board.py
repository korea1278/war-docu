# EP39 대한해협 해전(1950) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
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
    ("천구백오십년 유월 이십오일", "1950년 6월 25일"), ("천구백오십년 유월", "1950년 6월"), ("천구백오십년 일월", "1950년 1월"), ("천구백오십년 사월 십일", "1950년 4월 10일"),
    ("천구백사십구년 유월", "1949년 6월"), ("천구백사십구년 십이월", "1949년 12월"), ("천구백사십구년", "1949년"), ("천구백사십팔년", "1948년"),
    ("천구백육십일년", "1961년"), ("천구백육십년", "1960년"), ("이천십사년", "2014년"),
    ("유월 이십육일", "6월 26일"), ("유월 이십오일", "6월 25일"), ("유월 이십팔일", "6월 28일"), ("삼월 이십일", "3월 20일"), ("칠월 일일", "7월 1일"), ("팔월", "8월"),
    ("열한 시", "11시"), ("아홉 시 반", "9시 반"), ("아홉 시", "9시"), ("밤 열 시", "밤 10시"), ("새벽 네 시", "새벽 4시"), ("영 시 십 분", "0시 10분"), ("영 시 삼십 분", "0시 30분"),
    ("한 시 이십 분", "1시 20분"), ("한 시 반", "1시 반"), ("한 시 무렵", "1시 무렵"), ("세 시라는", "3시라는"), ("여섯 시", "6시"),
    ("칠팔백 명", "700~800명"), ("오백 명", "500명"), ("육백 명", "600명"), ("칠십 명", "70명"), ("백 발", "100발"), ("삼팔선", "38선"),
    ("십 퍼센트", "10%"), ("칠 퍼센트", "7%"), ("오 퍼센트", "5%"), ("사만 오천 달러", "4만 5천 달러"), ("만 오천 달러", "1만 5천 달러"), ("육만 달러", "6만 달러"),
    ("이차 세계대전", "2차 세계대전"), ("오십이 미터", "52m"), ("사백오십 톤급", "450톤급"), ("열 분의 일", "10분의 1"), ("삼 인치", "3인치"), ("칠 센티미터", "7cm"),
    ("스물한 살", "21살"), ("네 개 대대", "4개 대대"), ("칠육육 부대", "766부대"), ("천 톤급", "1,000톤급"), ("오십 킬로미터", "50km"), ("사십오 도", "45도"),
    ("십팔 노트", "18노트"), ("삼십삼 킬로미터", "33km"), ("사백 야드", "400야드"), ("삼백육십 미터", "360m"), ("이십여 분", "20여 분"), ("네 시간", "4시간"), ("십 년", "10년"),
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
P = {
    "seoul": [126.978, 37.566, "서울"], "jinhae": [128.68, 35.135, "진해"], "busan": [129.04, 35.1, "부산"], "ulsan": [129.31, 35.54, "울산"],
    "bangeojin": [129.43, 35.48, "방어진"], "pohang": [129.36, 36.03, "포항"], "mukho": [129.11, 37.55, "묵호"], "okgye": [129.05, 37.62, "옥계"],
    "jeongdong": [129.03, 37.69, "정동진"], "gangneung": [128.9, 37.75, "강릉"], "samcheok": [129.17, 37.44, "삼척"], "tsushima": [129.32, 34.45, "쓰시마"],
    "spot": [129.5, 35.46, "발견 지점"], "fight": [129.42, 35.2, "교전 해역"], "sink": [129.38, 35.12, "침몰 해역"], "kaesong": [126.555, 37.97, "개성"],
    "chuncheon": [127.73, 37.88, "춘천"], "ongjin": [125.4, 37.95, "옹진"], "honolulu": [-157.9, 21.3, "호놀룰루"], "newyork": [-74.0, 40.7, "뉴욕"],
    "fukuoka": [130.4, 33.59, "후쿠오카"], "pyeongtaek": [127.0, 36.99, "평택"], "pyongyang": [125.75, 39.03, "평양"],
}
V = {
    "pen": {"center": [128.3, 36.3], "span": 9.5}, "ne": {"center": [129.0, 37.45], "span": 3.0}, "se2": {"center": [129.1, 35.6], "span": 3.0},
    "se": {"center": [129.15, 35.25], "span": 1.8}, "sea": {"center": [129.5, 35.42], "span": 1.3}, "chase": {"center": [129.45, 35.28], "span": 0.9},
    "fight": {"center": [129.395, 35.125], "span": 0.45}, "cl": {"center": [129.39, 35.131], "span": 0.06}, "strait": {"center": [129.3, 34.85], "span": 2.6}, "jh": {"center": [128.85, 35.12], "span": 1.0},
    "bs": {"center": [129.06, 35.1], "span": 0.5}, "jp": {"center": [129.8, 34.6], "span": 5.0},
}
P38 = [[124.8, 38.0], [125.8, 38.0], [126.6, 38.0], [127.4, 38.0], [128.2, 38.0], [128.65, 38.0]]
INV = [[[126.75, 38.1], [126.95, 37.65]], [[127.75, 38.15], [127.73, 37.9]], [[128.7, 38.2], [128.85, 37.8]], [[125.6, 38.1], [125.45, 37.95]]]
LAND_GN = [[129.35, 37.95], [129.06, 37.71]]
LAND_SC = [[129.5, 37.6], [129.22, 37.46]]
NK_SOUTH = [[129.7, 37.9], [129.75, 37.0], [129.72, 36.2], [129.66, 35.7], [129.62, 35.6]]
R_OUT = [[128.68, 35.13], [128.75, 35.02], [128.95, 34.98], [129.12, 35.05], [129.28, 35.22], [129.42, 35.38], [129.49, 35.46]]
R_MUKHO = [[129.49, 35.46], [129.55, 35.9], [129.5, 36.5], [129.4, 37.0], [129.2, 37.45], [129.11, 37.55]]
E_IN = [[129.66, 35.72], [129.62, 35.6]]
E_TURN = [[129.62, 35.6], [129.6, 35.48], [129.56, 35.38]]
B_TURN = [[129.49, 35.46], [129.53, 35.5], [129.58, 35.52]]
E_FLEE = [[129.56, 35.38], [129.5, 35.28], [129.44, 35.2], [129.39, 35.13]]
B_CHASE = [[129.53, 35.45], [129.5, 35.33], [129.44, 35.24], [129.41, 35.16]]
TO_BUSAN = [[129.42, 35.2], [129.2, 35.13], [129.06, 35.1]]
E_FIGHT = [[129.44, 35.2], [129.4, 35.15], [129.38, 35.12]]
B_FIGHT = [[129.46, 35.22], [129.42, 35.17], [129.4, 35.14]]
B_HOME = [[129.4, 35.14], [129.48, 35.4], [129.52, 35.7], [129.42, 35.98], [129.37, 36.02]]
KS = [[129.3, 34.98], [129.38, 35.12]]
TFS = [[130.45, 33.6], [129.6, 34.4], [129.05, 35.1]]
SHIP_IN = [[[130.4, 33.6], [129.6, 34.6], [129.05, 35.1]], [[131.5, 34.1], [129.8, 34.8], [129.06, 35.11]]]
GLOBE_R = [[-74.0, 40.7], [-80.2, 25.8], [-79.6, 9.1], [-157.9, 21.3], [167.7, 8.7], [144.7, 13.4], [128.7, 35.1]]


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






QUESTION = "전투함 한 척 없던 한국 해군은\n어떻게 개전 첫날 밤\n부산 기습 상륙을 막아냈을까?"
RED = "#c9242c"
YEL = "#ffd400"
WHT = "#ffffff"
CYA = "#4fa3ff"
LEG = [{"icon": "kr", "text": "국군·한국 해군"}, {"icon": "nk", "text": "북한군"}, {"icon": "route", "text": "이동로"}]
LEG_S = [{"icon": "kr", "text": "백두산함"}, {"icon": "nk", "text": "북한 무장수송선"}, {"icon": "route", "text": "항로"}]


def M(view, *items, tilt=18, **kw):
    v = m(view, view, list(items), tilt=tilt, **kw)
    if view in ("se", "sea", "chase", "fight", "cl", "strait", "jh", "bs", "se2"):
        v["demSea"] = True
    return v


PEN = lambda *items, tilt=8, **kw: M("pen", *items, tilt=tilt, **kw)
NE = lambda *items, tilt=14, **kw: M("ne", *items, tilt=tilt, **kw)
SE2 = lambda *items, tilt=14, **kw: M("se2", *items, tilt=tilt, **kw)
SE = lambda *items, tilt=18, **kw: M("se", *items, tilt=tilt, **kw)
SEA = lambda *items, tilt=22, **kw: M("sea", *items, tilt=tilt, **kw)
CHS = lambda *items, tilt=24, **kw: M("chase", *items, tilt=tilt, **kw)
FT = lambda *items, tilt=28, **kw: M("fight", *items, tilt=tilt, **kw)
CL = lambda *items, tilt=30, **kw: M("cl", *items, tilt=tilt, **kw)
BC2 = [129.392, 35.1335]
EC2 = [129.388, 35.1305]
ST = lambda *items, tilt=14, **kw: M("strait", *items, tilt=tilt, **kw)
JH = lambda *items, tilt=18, **kw: M("jh", *items, tilt=tilt, **kw)
BS = lambda *items, tilt=22, **kw: M("bs", *items, tilt=tilt, **kw)
JP = lambda *items, tilt=10, **kw: M("jp", *items, tilt=tilt, **kw)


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


BC = "#e3e9ef"   # 백두산함 (밝은 회색)
EC = "#b0553a"   # 북한 수송선 (녹슨 붉은빛)
B = lambda path, label="백두산함", at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=BC, **kw)
E = lambda path, label="북한 무장수송선", at=0.0, dur=3.0, **kw: ship(path, label, "red", at, dur, smoke=True, color=EC, **kw)
B0 = [129.49, 35.46]
E0 = [129.62, 35.6]
EF = [129.38, 35.12]
BF = [129.4, 35.14]
WAKE = lambda at=0: [{"id": "water", "at": at}]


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


UB = lambda x=0.27, w=430, label="백두산함", sub="450톤급 · 길이 52m", **kw: dict({"kind": "ship", "x": x, "y": 0.62, "w": w, "label": label, "sub": sub}, **kw)
UE = lambda x=0.76, w=650, label="북한 무장수송선", sub="1,000톤급 · 약 600명", **kw: dict({"kind": "ship", "x": x, "y": 0.62, "w": w, "flip": True, "label": label, "sub": sub}, **kw)
GUN = lambda label="3인치 포 1문", sub="백두산함의 유일한 주포", **kw: dict({"kind": "cannon", "x": 0.5, "y": 0.62, "w": 640, "label": label, "sub": sub}, **kw)


def RS(n_on, on=None):
    """답 카드 4가지 — n_on번째(1~4)를 on 단어에 띄우고 그 앞은 이미 표시 (0이면 전부 번호만)"""
    names = ["두 달 반 일찍 온 단 한 척", "수평선을 놓치지 않은 눈", "확인과 결단", "코앞까지 파고든 근접전"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("부산을 지킨 4가지", items)


def TL(items, title=None):
    v = {"type": "timeline", "items": items}
    if title:
        v["title"] = title
    return v


SRC = {"ency": [1], "nhhc": [2], "wiki": [3], "choi": [4], "jang": [5], "pc823": [6], "nd": [7], "hani": [8], "seoul15": [9], "kim": [10], "tfs": [11],
       "segye": [12], "s96": [13], "s17": [14], "segye25": [15], "ency_choi": [1, 4], "ency_nhhc": [1, 2], "choi_s15": [4, 9], "times": [1, 4, 5, 9, 10]}

# ===== 콜드 오프닝 =====
sc(1, SEA(B(B0, at=0.1), E([[129.66, 35.74], E0], at=0.2, dur=4)), date="1950. 6. 25", clock="23:00", legend=LEG_S, src=SRC["choi"],
   hook={"hud": [HUD("1950. 6. 25", "울산 앞바다", "밤 11시", count=False)]}, sfx=WAKE(0))
sc(1, AI("night_sea", title="칠흑 같은 바다 위의 작은 군함", date="1950. 6. 25"), label=DRAMA)
sc(1, SEA(B(B0), E(E_TURN, at=0.1, dur=4), dash_b([B0, [129.58, 35.5]], 0.5)), src=SRC["ency"])
sc(1, AI("steamer_dusk", title="국기도 이름도 없는 배", sub="재연"), label=DRAMA, src=SRC["ency"])
sc(1, CHS(B(B_CHASE[:2], at=0, dur=3), E(E_FLEE[:2], at=0, dur=3), LOCK([129.53, 35.34], 0.5, "정체불명 선박")), src=SRC["choi"])
sc(1, AI("searchlight_deck", title="갑판을 뒤덮은 병사들", sub="재연"), label=DRAMA)
sc(1, CHS(B(B_CHASE[1]), E(E_FLEE[1]), badge(E_FLEE[1], "갑판 위 500명 이상", RED, 0.2, -80)), hook={"hud": [HUD("500명+", "갑판 위 무장 병력", "장교들의 눈대중", on="오백")]}, src=SRC["choi"])
sc(1, troops(60, side="nk", cols=12, title="북한군 특수부대 약 600명", labels=[{"x": 0.5, "y": 0.86, "text": "한국·미국 기록 · 아이콘 1개 = 10명", "on": "육백", "color": "red"}]),
   hook={"hud": [HUD("약 600명", "무장수송선 병력", "한국·미국 기록", on="육백", color=RED)]}, src=SRC["ency_nhhc"])
sc(1, SE(E(E_FLEE, at=0, dur=3), dash_r(TO_BUSAN, 0.3), LOCK("busan", 0.6, "목표: 부산")), src=SRC["ency"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0.1 + 0.1 * i) for i, a in enumerate(INV)], mark("seoul", "red", 0.5)), date="1950. 6. 25", src=SRC["nhhc"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], LOCK("seoul", 0.2, "온 나라의 눈이 쏠린 곳")), src=SRC["nhhc"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], mark("busan", "blue", 0.1), ring("busan", 25, "텅 빈 남쪽 끝", RED, 0.3)), src=SRC["nhhc"])
sc(1, stage([C("nk_point", 0.42, 520, at=0.05, face="smug", prop="officer", anim="bounce")], [pop("bubble", 0.66, 0.3, "날이 밝기 전에 부산!", at=0.25)]))
sc(1, SE(E(E_FLEE, at=0, dur=4), dash_r(TO_BUSAN, 0.2)), src=SRC["ency"])
sc(1, SEA(B(B0, at=0), E(E_TURN, at=0, dur=3), LOCK(B0, 0.4, "백두산함의 비밀")))
sc(1, W([GUN("3인치 포 1문", "실린 포탄 100발뿐")], count={"text": "포탄 100발", "on": "백 발"}, bg="blueprint", title="백두산함의 무장"), hook={"hud": [HUD("100발", "실린 포탄 전부", on="백 발", color=RED)]}, src=SRC["choi_s15"])
sc(1, SE(B(B0), badge(B0, "실탄 사격 0번", "#111", 0.3, -80)), hook={"hud": [HUD("0번", "실탄 사격 경험", on="한 번도", color=RED)]}, src=SRC["choi"])
sc(1, phl("pc701_first", None, "한국 해군 최초의 전투함 백두산함"), stamp={"text": "백두산함", "on": "백두산함", "x": 0.5, "y": 0.36}, src=SRC["ency"])
sc(1, SE(B(B0, at=0.1), mark("jinhae", "blue", 0.2), badge(B0, "단 한 척의 전투함", "#2e66d8", 0.4, -80)), hook={"hud": [HUD("1척", "대한민국 해군 전투함", "1950. 6", on="단 한 척")]}, src=SRC["ency"])
sc(1, AI("sewing_wives", title="삯바느질로 보탠 군함 값", date="1949"), label=DRAMA, src=SRC["nd"])
sc(1, black(" "))
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, AI("wheelhouse", title="끝까지 키를 놓지 않은 조타수", sub="재연"), label=DRAMA, src=SRC["kim"])
sc(1, {"type": "titlecard", "title": "대한해협 해전", "sub": "포탄 백 발의 배 한 척 · 1950", "at": 0, "q": pin("navy_703")}, flash=True)
next_act()

# ===== 제1막 배 한 척 없는 해군 =====
sc(1, PEN(mark("seoul", "blue", 0.2), LOCK("seoul", 0.3, "대한민국 정부 수립")), chapter={"num": "제1막", "title": "배 한 척 없는 해군"}, date="1948. 8", legend=LEG)
sc(1, JH(mark("jinhae", "blue", 0.1), LOCK("jinhae", 0.2, "진해 · 해군 기지")))
sc(1, JH(mark("jinhae", "blue", 0.1), badge("jinhae", "군함다운 군함 0척", RED, 0.3, -80)), src=SRC["ency"])
sc(1, phl("navy_ship", None, "6·25전쟁 당시 한국 해군 함정 (참고 사진)"), src=SRC["choi"])
sc(1, JH(mark("jinhae", "blue", 0), badge("jinhae", "기뢰를 치우는 소해정뿐", "#2e66d8", 0.2, -80)))
sc(1, JH(mark("jinhae", "blue", 0), LOCK("jinhae", 0.2, "대포를 단 배 · 사실상 없음")), src=SRC["ency"])
sc(1, JH(mark("jinhae", "blue", 0), badge("jinhae", "이름만 해군", "#111", 0.3, -80)))
sc(1, stage([C("kr_shrug", 0.4, 500, at=0.05, face="worried", anim="tilt")], [pop("q", 0.62, 0.3, at=0.3), pop("label", 0.62, 0.62, "소방차 없는 소방서", at=0.5)]))
sc(1, phl("sohn", "1951", "손원일 해군참모총장"), src=SRC["nd"])
sc(1, phl("sohn_helm", None, "어뢰정 키를 잡은 손원일 제독 (일본 사세보)"))
sc(1, JH(mark("jinhae", "blue", 0)), clip=clip("손원일 총장의 생각 (재구성)", "배가 없으면\n[[해군도 없다]]", at=0.1))
sc(1, JH(mark("jinhae", "blue", 0), badge("jinhae", "대장 진급 사양", "#111", 0.3, -80)), clip=clip("뉴데일리 2015 (요지)", "함선도 없는 해군 수장이 대장이라면\n[[외국 사람이 웃는다]]", at=0.3), src=SRC["nd"])
sc(1, JH(mark("jinhae", "blue", 0.1), LOCK("jinhae", 0.2, "함정건조기금 모금 시작")), date="1949. 6", src=SRC["nd"])
sc(1, AI("pay_envelopes", title="월급을 떼어 모은 돈", date="1949", sub="재연"), label=DRAMA, src=SRC["nd"])
sc(3, bars("월급에서 떼어 낸 몫", [{"label": "장교", "value": 10, "display": "10%", "color": "blue", "on": "십 퍼센트"}, {"label": "병조장", "value": 7, "display": "7%", "color": "blue", "on": "칠 퍼센트"},
                                {"label": "하사관·수병", "value": 5, "display": "5%", "color": "blue", "on": "오 퍼센트"}]), src=SRC["nd"])
sc(1, AI("pay_envelopes", kb="out", title="넉넉할 리 없던 월급", sub="재연"), label=DRAMA)
sc(1, AI("sewing_wives", title="해군 부인회", date="1949", sub="재연"), label=DRAMA, src=SRC["nd"])
sc(1, JH(mark("jinhae", "blue", 0), badge("jinhae", "삯바느질 · 빨래 · 뜨개질", "#2e66d8", 0.2, -80)), src=SRC["choi"])
sc(1, AI("sewing_wives", kb="out", title="한 땀 한 땀", sub="재연"), label=DRAMA)
sc(1, JH(mark("jinhae", "blue", 0)), hook={"hud": [HUD("1만 5천 달러", "장병·부인회 성금", "1949", on="만 오천")]}, src=SRC["choi"])
sc(1, cmp("장병·부인회 성금", "1만 5천 달러", "이승만 대통령", "+4만 5천 달러"), src=SRC["choi"])
sc(1, JH(mark("jinhae", "blue", 0)), hook={"hud": [HUD("6만 달러", "군함 구입 자금", "성금 + 정부 지원", on="육만")]}, src=SRC["nd"])
sc(1, punch("무엇을 샀을까?"))
sc(1, {"type": "globe", "from": [128, 32], "to": [-80, 38], "route": [[128.7, 35.1], [-122.4, 37.8], [-74.0, 40.7]], "on": "미국으로", "dur": 4,
       "pins": [{"ll": [128.7, 35.1], "text": "진해"}, {"ll": [-74.0, 40.7], "text": "뉴욕", "on": "미국으로"}]}, date="1949. 10", src=SRC["hani"])
sc(1, phl("pc815", None, "백두산함과 같은 급 구잠정 (참고 사진)"), src=SRC["pc823"])
sc(1, phl("pc_cradle", "1942 무렵", "2차대전 때 만들어지는 같은 급 구잠정 (참고)"), src=SRC["pc823"])
sc(1, W([{"kind": "ship", "x": 0.3, "y": 0.5, "w": 460, "label": "구잠정", "sub": "잠수함을 쫓는 배"}, {"kind": "sub", "x": 0.74, "y": 0.74, "w": 520, "flip": True, "label": "잠수함"}], bg="sea", title="구잠정"))
sc(1, phl("pc1237", "1948", "위에서 본 같은 급 구잠정 (참고)"), src=SRC["pc823"])
sc(1, text("엔사인 화이트헤드", "dark", "미국 상선사관학교 실습선 시절 이름"), src=SRC["pc823"])
sc(1, text("화이트헤드 = 흰 머리", "yellow"))
sc(1, W([UB(0.5, 520, "새 이름", "흰 머리의 산")], bg="blueprint", title="이름 짓기"))
sc(1, phl("pc701_pearl", "1950. 3", "백두산함 · 하와이 진주만"), stamp={"text": "백두산", "on": "백두산이었습니다", "x": 0.5, "y": 0.4}, src=SRC["ency"])
sc(1, W([UB(0.5, 560, "백두산함", "PC-461급 구잠정")], bg="blueprint", title="백두산함",
        counters=[{"to": 52, "unit": "m", "label": "길이", "on": "오십이"}, {"to": 450, "unit": "톤급", "label": "무게", "on": "사백오십"}]), src=SRC["seoul15"])
sc(1, bars("크기 비교 (톤)", [{"label": "백두산함", "value": 450, "display": "450톤급", "color": "blue", "at": 0.1}, {"label": "오늘날 구축함", "value": 4400, "display": "4,400톤급", "color": "dark", "at": 0.4}]), src=SRC["s17"])
sc(2, AI("rusty_ship", title="엔진 말고는 텅 빈 배", date="1949", sub="재연"), label=DRAMA, src=SRC["wiki"])
sc(1, phl("flag_stern", None, "함미에 태극기를 올리는 한국 수병 (참고 사진)"), date="1949. 12", src=SRC["choi"])
sc(1, text("1949. 12. 26", "dark", "대한민국 해군 최초의 전투함 취역 · 뉴욕"), src=SRC["wiki"])
next_act()

# ===== 제2막 태평양을 건넌 빈 배 =====
sc(2, {"type": "globe", "from": [-80, 30], "to": [140, 25], "route": GLOBE_R, "on": "몰고", "dur": 7,
       "pins": [{"ll": [-74.0, 40.7], "text": "뉴욕"}, {"ll": [-79.6, 9.1], "text": "파나마"}, {"ll": [-157.9, 21.3], "text": "하와이"}, {"ll": [144.7, 13.4], "text": "괌"}, {"ll": [128.7, 35.1], "text": "진해", "on": "진해까지는"}],
       "counter": {"to": 21400, "unit": "km", "label": "항구 사이 거리 합 (대략)"}}, chapter={"num": "제2막", "title": "태평양을 건넌 빈 배"}, date="1949. 12 ~ 1950. 4", src=SRC["choi"])
sc(1, {"type": "globe", "from": [-75, 38], "to": [-80, 20], "route": [[-74.0, 40.7], [-80.2, 25.8]], "on": "마이애미", "dur": 2.5,
       "pins": [{"ll": [-80.2, 25.8], "text": "마이애미", "on": "마이애미"}]}, src=SRC["choi"])
sc(1, phl("panama", None, "파나마 운하를 지나는 배 (참고 사진)"), src=SRC["choi"])
sc(1, phl("pearl", "1950년대", "하와이 진주만 (참고 사진)"), date="1950. 1", src=SRC["choi"])
sc(1, phl("pc701_pearl", "1950. 3", "진주만에서 3인치 포를 다는 백두산함", kb="out"), src=SRC["choi"])
sc(2, W([GUN("3인치 포", "포탄 지름 약 7.6cm")], bg="blueprint", title="삼 인치 포 한 문", counters=[{"to": 7.6, "unit": "cm", "label": "포탄 지름", "on": "칠 센티미터"}]), src=SRC["wiki"])
sc(1, phl("navy_gun", None, "6·25전쟁 당시 한국 해군 함정의 함포"))
sc(1, JH(B([128.98, 34.92]), badge([128.98, 34.92], "포 한 문이 이 배의 전부", "#2e66d8", 0.2, -80)))
sc(1, AI("pacific_voyage", title="하와이에서 두 달", date="1950. 1 ~ 3", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, {"type": "globe", "from": [-160, 20], "to": [165, 12], "route": [[-157.9, 21.3], [167.7, 8.7]], "on": "콰잘린", "dur": 3,
       "pins": [{"ll": [-157.9, 21.3], "text": "하와이"}, {"ll": [167.7, 8.7], "text": "콰잘린", "on": "콰잘린"}]}, date="1950. 3. 20", src=SRC["choi"])
sc(1, phl("apra", "1950", "괌 아프라 항"), src=SRC["choi"])
sc(2, AI("ammo_crates", title="모자란 돈 · 모자란 포탄", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, JH(B([128.98, 34.92]), badge([128.98, 34.92], "실은 포탄 100발", RED, 0.2, -80)), hook={"hud": [HUD("100발", "괌에서 실은 포탄", on="백 발", color=RED)]}, src=SRC["choi"])
sc(2, JH(B([128.98, 34.92]), badge([128.98, 34.92], "포격전이라면 금세 바닥", "#111", 0.5, -80)))
sc(1, JH(B([[128.98, 34.92], [128.8, 34.98], [128.7, 35.1]], at=0.1, dur=4)), date="1950. 4. 10", src=SRC["choi"])
sc(1, TL([{"date": "1949. 12", "text": "뉴욕", "at": 0.0}, {"date": "1950. 1~3", "text": "하와이", "at": 0.25}, {"date": "1950. 4. 10", "text": "진해", "at": 0.5}]), src=SRC["choi"])
sc(2, AI("rust_hammer", title="시뻘겋게 녹슨 배", date="1950. 4", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "녹 털기 · 방부 페인트", "#2e66d8", 0.2, -80)), src=SRC["choi"])
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "칠하고 또 칠한 페인트", "#2e66d8", 0.2, -80)))
sc(1, phl("pc701_sea", None, "백두산함"), src=SRC["choi"])
sc(1, JH(B([128.7, 35.1], at=0), LOCK("jinhae", 0.2, "다만 문제는 훈련")))
sc(2, JH(B([128.7, 35.1]), badge("jinhae", "가짜 포탄으로 장전 연습", "#111", 0.2, -80)), src=SRC["choi"])
sc(1, phl("navy_703", "1950. 12", "전투 배치에 선 한국 해군 703함 승조원들 (참고)"))
sc(2, stage([C("kr_shrug", 0.62, 500, at=0.05, face="worried+sweat", flip=True, anim="shake")], [pop("bubble", 0.32, 0.3, "이걸로 싸울 수 있을까?", at=0.15)]))
sc(1, JH(B([128.7, 35.1], at=0), badge("jinhae", "조준만 · 사격 0번", "#111", 0.2, -80)), src=SRC["choi"])
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "빈 스윙만 한 타자", "#111", 0.2, -80)))
sc(1, troops(35, side="kr", cols=7, title="백두산함 승조원 약 70명", labels=[{"x": 0.5, "y": 0.86, "text": "아이콘 1개 = 2명", "at": 0.3, "color": "blue"}]), src=SRC["choi"])
sc(1, text("조타수 김창학", "dark", "1929년생 · 스물한 살"), src=SRC["kim"])
sc(1, PEN(mark("pyeongtaek", "blue", 0.1), LOCK("pyeongtaek", 0.2, "평택 · 김창학의 고향")), date="1948", src=SRC["kim"])
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "첫 함장 박옥규 중령", "#2e66d8", 0.2, -80)), src=SRC["segye25"])
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "함장 최용남 중령", "#2e66d8", 0.2, -80)), src=SRC["seoul15"])
sc(1, JH(B([128.7, 35.1], at=0), mark("jinhae", "blue", 0)), date="1950. 4. 10 → 6. 25", hook={"hud": [HUD("2달 반", "진해 입항부터 전쟁까지", on="두 달 반")]}, src=SRC["choi"])
next_act()

# ===== 제3막 열려 있던 뒷문 =====
sc(1, PEN(line(P38, 0.1, "#ff6a5a")), chapter={"num": "제3막", "title": "열려 있던 뒷문"}, date="1950. 6. 25", clock="04:00", legend=LEG, src=SRC["nhhc"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0.1 + 0.12 * i) for i, a in enumerate(INV)]), src=SRC["nhhc"])
sc(1, phl("t34", "1950. 9", "북한군 T-34 전차 (격파된 모습 · 참고)"))
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], dash_r(NK_SOUTH, 0.4)), src=SRC["nhhc"])
sc(1, NE(dash_r(LAND_GN, 0.2), dash_r(LAND_SC, 0.4)), src=SRC["nhhc"])
sc(1, NE(red_a(LAND_GN, 0.1), mark("jeongdong", "red", 0.3), LOCK("jeongdong", 0.4, "정동진 해안")), clock="새벽", src=SRC["nhhc"])
sc(1, NE(red_a(LAND_GN, 0), mark("jeongdong", "red", 0)), hook={"hud": [HUD("4개 대대", "정동진 상륙", "미 해군 기록", on="네 개")]}, src=SRC["nhhc"])
sc(1, NE(red_a(LAND_GN, 0), red_a(LAND_SC, 0.1), mark("samcheok", "red", 0.3), LOCK("samcheok", 0.4, "삼척 일대 · 유격대")), src=SRC["nhhc"])
sc(1, NE(red_a(LAND_GN, 0), red_a(LAND_SC, 0), dash_r([[129.03, 37.69], [128.93, 37.45]], 0.2), badge([128.93, 37.5], "퇴로 차단", RED, 0.4, -60)), src=SRC["nhhc"])
sc(1, NE(red_a(LAND_GN, 0), red_a(LAND_SC, 0), badge("jeongdong", "766부대", RED, 0.2, -80)), src=SRC["s96"])
sc(1, AI("commandos_ship", title="바다로 내려온 특수부대", sub="재연"), label=DRAMA, src=SRC["nhhc"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), red_a(LAND_GN, 0), E(NK_SOUTH, "북한 무장수송선", at=0.1, dur=5)), src=SRC["nhhc"])
sc(1, W([UE(0.5, 760, "천 톤급 무장수송선", "기관총·포 무장 · 약 600명")], bg="sea", title="북한 무장수송선"), src=SRC["ency"])
sc(1, PEN(E(NK_SOUTH, at=0, dur=2), dash_r([[129.62, 35.6], [129.06, 35.1]], 0.3), LOCK("busan", 0.5, "목표: 부산")), src=SRC["ency"])
sc(1, JP(mark("busan", "blue", 0.1), LOCK("busan", 0.3, "왜 부산?")))
sc(1, phl("marines_pusan", "1950. 8. 2", "부산항에 도착한 미군 수송선 (참고)"))
sc(1, JP(mark("busan", "blue", 0), mark("fukuoka", "blue", 0.2), dash_b([[129.06, 35.1], [130.4, 33.59]], 0.3), badge("fukuoka", "일본 규슈", "#111", 0.5, -60)))
sc(1, ST(mark("busan", "blue", 0), mark("tsushima", "blue", 0.1), dash_b([[129.1, 35.05], [129.32, 34.6]], 0.2), badge([129.21, 34.84], "약 50km", "#111", 0.4, 0)))
sc(1, JP(*[dash_b(r, 0.1 + 0.15 * i) for i, r in enumerate(SHIP_IN)], LOCK("busan", 0.4, "들어올 문은 여기뿐")))
sc(1, BS(mark("busan", "blue", 0), ring("busan", 5, "텅 빈 방비", RED, 0.2)), src=SRC["nhhc"])
sc(1, PEN(mark("busan", "blue", 0), dash_b([[129.04, 35.1], [128.3, 36.3], [127.3, 37.4]], 0.2), badge([128.3, 36.3], "북쪽 전선으로", "#2e66d8", 0.4, -60)))
sc(1, BS(mark("busan", "blue", 0), dash_r([[129.3, 35.05], [129.06, 35.1]], 0.1)), hook={"hud": [HUD("600명", "이 정도로도 충분했다", on="육백", color=RED)]}, src=SRC["nhhc"])
sc(1, BS(mark("busan", "blue", 0), LOCK("busan", 0.2, "부산항 부두 시설")))
sc(1, BS(mark("busan", "red", 0), badge("busan", "물류 창고 정문이 막히면", "#111", 0.2, -80)))
sc(2, stage([C("nk_point", 0.6, 520, at=0.05, face="smug", prop="officer", flip=True, anim="tilt")], [pop("bubble", 0.3, 0.28, "앞에서 치고 뒤에서 잠근다", at=0.15)]))
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], dash_r([[129.62, 35.6], [129.06, 35.1]], 0.1), mark("busan", "red", 0.3), badge("busan", "앞뒤로 막힌 남쪽", RED, 0.5, -70)))
sc(1, JH(mark("jinhae", "blue", 0.1), LOCK("jinhae", 0.2, "해군본부 · 급한 첩보")), clock="06:00", src=SRC["jang"])
sc(1, NE(mark("okgye", "red", 0.1), LOCK("okgye", 0.3, "옥계 상륙 첩보")), src=SRC["jang"])
sc(1, JH(B([128.7, 35.1], at=0), LOCK([128.7, 35.1], 0.2, "백두산함 · 긴급 출동")), src=SRC["ency"])
sc(1, AI("sailors_run", title="배로 달려온 장병들", date="1950. 6. 25", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, SE2(B(R_OUT, at=0.1, dur=5), ship([[p[0] - 0.05, p[1] - 0.03] for p in R_OUT], "소해정 2척", "blue", 0.3, 5, size=0.6, color=BC)), clock="오후", src=SRC["ency_choi"])
sc(1, PEN(B(R_OUT[-1]), dash_b(R_MUKHO, 0.1), mark("mukho", "blue", 0.3), LOCK("mukho", 0.4, "목표: 묵호 앞바다")), src=SRC["ency"])
sc(1, PEN(B(R_OUT[-1]), dash_b(R_MUKHO, 0), E(NK_SOUTH, at=0.2, dur=4), badge([129.75, 36.6], "아무도 몰랐던 배", RED, 0.5, -40)))
sc(1, PEN(B([R_OUT[-1], [129.53, 35.8]], at=0, dur=4), E([NK_SOUTH[-2], NK_SOUTH[-1]], at=0, dur=4)))
sc(1, SE2(B([[129.4, 35.38], B0], at=0, dur=4), E([[129.68, 35.95], E0], at=0, dur=4)), hudCta={"at": 0.4, "dur": 3.2})
next_act()

# ===== 제4막 수평선의 검은 연기 =====
sc(1, SEA(B(B0), mark("bangeojin", "blue", 0.1), LOCK("bangeojin", 0.3, "울산 방어진 동쪽 앞바다")), chapter={"num": "제4막", "title": "수평선의 검은 연기"}, date="1950. 6. 25", clock="21:10", legend=LEG_S, src=SRC["choi"])
sc(1, SEA(B(B0), badge(B0, "하지 무렵 · 아직 밝은 수평선", "#111", 0.2, -80)), src=SRC["choi"])
sc(1, SEA(B(B0), badge(B0, "우현 견시병의 외침", "#2e66d8", 0.2, -80)), src=SRC["choi"])
sc(1, SEA(B(B0), dash_b([B0, E0], 0.1), E(E0, None, at=0.3), badge([129.56, 35.53], "우현 45도 · 검은 연기", "#111", 0.4, -40)), src=SRC["choi"])
sc(1, SEA(B(B0), E(E0, None), badge(B0, "당직사관 최영섭 소위", "#2e66d8", 0.2, -80)), src=SRC["choi"])
sc(1, AI("smoke_horizon", title="수평선의 검은 연기", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, SEA(B(B0), E(E0, "증기선?", at=0.1), radar(E0, 0.2, 0.7, "red")), src=SRC["choi"])
sc(1, SEA(B(B0), E(E0, None), dash_b([B0, [129.5, 35.62]], 0.1), badge([129.5, 35.62], "원래 목표: 묵호", "#2e66d8", 0.3, -40)), src=SRC["ency"])
sc(1, SEA(B(B0), E(E0, None), dash_b([B0, [129.5, 35.62]], 0)))
sc(1, stage([C("kr_point", 0.4, 520, at=0.05, face="determined", prop="officer", anim="bounce")], [pop("ex", 0.6, 0.28, at=0.2), pop("bubble", 0.68, 0.42, "그냥 보낼 순 없지", at=0.3)]))
sc(1, SEA(B(B_TURN, at=0.1, dur=3), E(E0, None)), src=SRC["choi"])
sc(1, SEA(B(B_TURN[-1]), E(E_IN, at=0, dur=3)), clock="21:30", src=SRC["choi"])
sc(1, SEA(B(B_TURN[-1]), E(E_IN[-1], "비슷한 크기의 배?")), src=SRC["choi"])
sc(1, SEA(B(B_TURN[-1]), E(E_TURN, "항로를 바꾸는 배", at=0, dur=3)), src=SRC["choi"])
sc(1, SEA(B(B_TURN[-1]), E([E_TURN[-1], E_FLEE[1]], None, at=0, dur=3)), src=SRC["choi"])
sc(1, CHS(B(B_CHASE[0]), E(E_FLEE[1], None), badge(E_FLEE[1], "국기 없음 · 이름 없음", RED, 0.2, -80)), src=SRC["ency"])
sc(2, stage([C("kr_plead", 0.4, 500, at=0.05, face="worried", prop="glasses", anim="tilt")], [pop("q", 0.6, 0.28, at=0.15), pop("bubble", 0.68, 0.45, "국기도 없이 남쪽으로?", at=0.25)]))
sc(1, AI("signal_lamp", title="불빛 신호", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(2, doc("국제 신호 (발광)", ["국적은?", "출항지는?", "목적지는?"], "", "백두산함", "재구성 · 내용 요약"), src=SRC["choi"])
sc(1, CHS(B(B_CHASE[0]), E(E_FLEE[1], None), badge(E_FLEE[1], "응답 없음", "#111", 0.2, -80)), src=SRC["jang"])
sc(1, CHS(B(B_CHASE[0]), E(E_FLEE[1], None), badge(B_CHASE[0], "정지하라", "#2e66d8", 0.2, -80)), clock="22:00", src=SRC["jang"])
sc(1, CHS(B(B_CHASE[0]), E(E_FLEE[1], None), badge(E_FLEE[1], "역시 응답 없음", "#111", 0.2, -80)), src=SRC["jang"])
sc(1, CHS(B(B_CHASE[0]), E(E_FLEE[1:], None, at=0.1, dur=4)), src=SRC["jang"])
sc(2, stage([C("nk_idle", 0.6, 520, at=0.05, face="sweat", flip=True, anim="shake")], [pop("bubble", 0.3, 0.3, "무조건 남쪽으로!", at=0.15)]))
sc(1, CHS(B(B_CHASE, at=0, dur=4), E(E_FLEE[2:], None, at=0, dur=4)), src=SRC["choi"])
sc(1, AI("searchlight_deck", kb="out", title="드러난 모습", sub="재연"), label=DRAMA, clock="23:00", src=SRC["choi"])
sc(1, troops(50, side="nk", cols=10, title="갑판 위의 무장 병사들", labels=[{"x": 0.5, "y": 0.86, "text": "빼곡히 선 병력", "on": "빼곡히", "color": "red"}]), src=SRC["choi"])
sc(1, W([UE(0.5, 820, "북한 무장수송선", "뱃머리 포 · 양옆 기관포")], bg="sea", title="수송선의 무장"), src=SRC["choi"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None)), hook={"hud": [HUD("500명+", "갑판 위 병력", "장교들의 판단", on="오백")]}, src=SRC["choi"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None)), hook={"hud": [HUD("700~800명?", "선실·화물칸까지", "승조원 추정", on="칠팔백", color=RED)]}, src=SRC["choi"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None), LOCK(E_FLEE[-1], 0.2, "정체?")))
sc(2, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None)), clip=clip("미 해군역사유산사령부 H-Gram 050 (요지)", "1949년 10월 남한 좌익이 빼앗아\n북으로 가져간 [[옛 미국 수송선]]", at=0.3), src=SRC["nhhc"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None), badge(E_FLEE[-1], "한국 기록으로는 확인 안 됨", "#111", 0.2, -80)))
sc(1, SE(E(E_FLEE[-1], None), dash_r(TO_BUSAN, 0.2), LOCK("busan", 0.4, "목적지: 부산")), src=SRC["ency"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None), dash_b([B_CHASE[-1], [129.3, 35.13]], 0.2), badge(B_CHASE[-1], "해군본부로 긴급 무전", "#2e66d8", 0.3, -80)), src=SRC["ency"])
sc(2, doc("백두산함 → 해군본부", ["약 600명 북한군 승선", "천 톤급 수송선 남하 중", "상륙 기도로 판단"], "긴급", "백두산함 함장", "재구성 · 내용 요약"), src=SRC["ency"])
sc(1, JH(mark("jinhae", "blue", 0), LOCK("jinhae", 0.2, "해군본부 → 국방부 장관")), src=SRC["ency"])
sc(2, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None)), clip=clip("국방부 장관 지시 (요지)", "적 공산군 함정으로 판단되면\n[[사격하라]]", at=0.5), src=SRC["ency"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None), LOCK(E_FLEE[-1], 0.3, "격침 명령")), date="1950. 6. 26", clock="00:10", stamp={"text": "격침 명령", "on": "격침", "x": 0.5, "y": 0.42}, src=SRC["jang"])
next_act()

# ===== 제5막 처음 쏘아 본 포탄 =====
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None)), chapter={"num": "제5막", "title": "처음 쏘아 본 포탄"}, date="1950. 6. 26", clock="00:10", legend=LEG_S, src=SRC["choi"])
sc(1, AI("gun_crew_night", title="주포에 달라붙은 포원들", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None), badge(B_FIGHT[0], "장전수 전병익", "#2e66d8", 0.2, -80)), src=SRC["choi"])
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None), badge(B_FIGHT[0], "한 발 한 발이 귀한 포탄", "#111", 0.2, -80)))
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None)), hook={"hud": [HUD("100발", "포탄 전부", on="백 발", color=RED)]}, src=SRC["choi"])
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None), badge(B_FIGHT[0], "실탄 사격 경험 0", "#111", 0.2, -80)), src=SRC["choi"])
sc(2, stage([C("kr_shock", 0.42, 500, at=0.05, face="coldsweat", anim="shake")], [pop("bubble", 0.66, 0.3, "정말 맞기는 할까?", at=0.15)]))
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None), LOCK(E_FIGHT[0], 0.3, "사격 목표")), clock="00:30", src=SRC["choi"])
sc(1, punch("사격 개시"))
sc(1, W([UB(), UE()], shots=[{"from": 0, "to": [0.72, 0.58], "n": 2, "kind": "shell", "on": "불을", "dur": 1.6}], title="첫 포탄"), src=SRC["choi"])
sc(1, AI("gun_fire_night", title="처음 쏘는 실탄", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, FT(B(B_FIGHT[0]), E(E_FIGHT[0], None), dash_r([E_FIGHT[0], B_FIGHT[0]], 0.1), shock([B_FIGHT[0]], 0.3)), src=SRC["choi"])
sc(1, AI("steamer_fire", title="뱃머리 대포와 기관포", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, FT(B(B_FIGHT[:2], at=0, dur=4), E(E_FIGHT[:2], None, at=0, dur=4)), hook={"hud": [HUD("18노트", "백두산함 최고 속력", on="십팔")]}, src=SRC["choi"])
sc(1, FT(B(B_FIGHT[1]), E(E_FIGHT[1], None)), hook={"hud": [HUD("약 33km/h", "시속으로 치면", on="삼십삼")]})
sc(1, FT(B(B_FIGHT[1:], at=0, dur=3), E(E_FIGHT[1:], None, at=0, dur=3), dash_b([B_FIGHT[-1], E_FIGHT[-1]], 0.5)), src=SRC["nhhc"])
sc(1, CL(B(BC2, None), E(EC2, None), ring(EC2, 0.37, "400야드 이내", RED, 0.2)), hook={"hud": [HUD("400야드", "두 배 사이 거리", "미 해군 기록", on="사백 야드", color=RED)]}, src=SRC["nhhc"])
sc(1, CL(B(BC2, None), E(EC2, None), ring(EC2, 0.37, None, RED, 0)), hook={"hud": [HUD("약 360m", "미터로 치면", on="삼백육십")]})
sc(1, CL(B(BC2, None), E(EC2, None), ring(EC2, 0.37, None, RED, 0), badge([129.39, 35.137], "축구장 세 개 길이", "#111", 0.2, -40)))
sc(1, AI("close_duel", title="코앞의 포격전", sub="재연"), label=DRAMA, src=SRC["nhhc"])
sc(1, FT(B(BF), E(EF, None), dash_r([EF, BF], 0.1), shock([BF], 0.3), badge(BF, "조타실 피격", RED, 0.4, -80)), src=SRC["choi"])
sc(2, AI("wheelhouse", kb="out", title="조타수 김창학", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, AI("helm_hands", title="놓지 않은 키", sub="재연"), label=DRAMA, src=SRC["kim"])
sc(1, FT(B(B_FIGHT[1:], at=0, dur=4), E(E_FIGHT[1:], None, at=0, dur=4), badge(BF, "흔들리지 않는 뱃길", "#2e66d8", 0.4, -80)))
sc(1, FT(B(BF), E(EF, None), badge(BF, "끝까지 키를 잡은 조타수", "#2e66d8", 0.2, -80)), src=SRC["seoul15"])
sc(1, FT(B(BF), E(EF, None), dash_r([EF, BF], 0.1), shock([BF], 0.3), badge(BF, "주포 갑판 피격", RED, 0.4, -80)), src=SRC["choi"])
sc(1, FT(B(BF), E(EF, None), badge(BF, "장전수 전병익 · 가슴에 파편", "#111", 0.2, -80)), src=SRC["choi"])
sc(1, FT(B(BF), E(EF, None), badge(BF, "전화수 김춘배 · 다리 부상", "#111", 0.2, -80)), src=SRC["choi"])
sc(1, AI("mess_room", title="갑판 아래 식당", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, FT(B(BF), E(EF, None), badge(BF, "군의관 김인현 중위", "#2e66d8", 0.2, -80)), src=SRC["choi"])
sc(2, FT(B(BF), E(EF, None), badge(BF, "뱃멀미 속의 응급수술", "#111", 0.2, -80)), src=SRC["choi"])
sc(1, FT(B(BF), E(EF, None), shock([EF, [EF[0] + 0.004, EF[1] + 0.003]], 0.1)))
sc(1, FT(B(BF), E(EF, None), clash(EF, 0.1)), hook={"hud": [HUD("20여 분", "숨 막히는 포격전", on="이십여 분")]}, src=SRC["choi"])
sc(1, W([UB(), UE()], shots=[{"from": 0, "to": [0.74, 0.5], "n": 1, "kind": "shell", "on": "함교", "dur": 1.2}], title="명중"), stamp={"text": "명중", "on": "꽂힙니다", "x": 0.72, "y": 0.3}, src=SRC["choi"])
next_act()

# ===== 제6막 대한해협에 가라앉다 =====
sc(1, FT(B(BF), E(EF, None), clash(EF, 0.1), shock([EF, [EF[0] + 0.006, EF[1] + 0.004]], 0.2)), chapter={"num": "제6막", "title": "대한해협에 가라앉다"}, clock="01:00 무렵", legend=LEG_S, src=SRC["choi"])
sc(1, AI("steamer_burning", title="검붉은 연기", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, FT(B(BF), E(EF, "좌현으로 기우는 배")), src=SRC["choi"])
sc(1, FT(B(BF), E([EF, [129.37, 35.1]], None, at=0, dur=4)), src=SRC["jang"])
sc(1, FT(B([BF, [129.385, 35.115]], at=0, dur=4), E([129.37, 35.1], None)), src=SRC["jang"])
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None), ship([[129.43, 35.15], [129.4, 35.125]], "고성정", "blue", 0.1, 3, size=0.6, color=BC), shock([[129.37, 35.1], [129.374, 35.104]], 0.4)), src=SRC["ency"])
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None), LOCK([129.385, 35.115], 0.3, "백두산함에 문제")))
sc(1, AI("gun_repair", title="멈춰 버린 주포", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None)), clock="01:20", hook={"hud": [HUD("01:20", "3인치 포 고장", on="한 시 이십 분", color=RED)]}, src=SRC["choi"])
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None), badge([129.385, 35.115], "포 수리 중", RED, 0.2, -80)), src=SRC["choi"])
sc(2, stage([C("kr_salute", 0.4, 500, at=0.05, face="determined", anim="bounce")], [pop("bubble", 0.66, 0.3, "이제 와서 놓칠 순 없다", at=0.15)]))
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], "점점 더 기우는 적선"), shock([[129.37, 35.1]], 0.3)))
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None), badge([129.378, 35.108], "바다로 뛰어든 병사들", RED, 0.3, -60)), src=SRC["nhhc"])
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None)), clip=clip("미 해군역사유산사령부 H-Gram 050 (요지)", "배로 헤엄쳐 오는 적 병사들에게\n[[소총으로 맞섰다]]", at=0.2), src=SRC["nhhc"])
sc(1, FT(B([129.385, 35.115]), E([129.37, 35.1], None, sink=0.4)), clock="01:30 무렵", stamp={"text": "격침", "on": "사라집니다", "x": 0.5, "y": 0.4}, src=SRC["seoul15"])
sc(2, TL([{"date": "01:00 무렵", "text": "한국민족문화대백과", "at": 0.0}, {"date": "01:30 무렵", "text": "서울신문 2015", "at": 0.2}, {"date": "01:38", "text": "백과 「김창학」", "at": 0.4}, {"date": "03:00", "text": "장학근 교수", "at": 0.6}], "기록마다 다른 침몰 시각"), src=SRC["times"])
sc(1, AI("sinking_dawn", title="날이 밝기 전에", sub="재연"), label=DRAMA)
sc(1, FT(B([129.385, 35.115]), badge([129.37, 35.1], "거의 모두 바다에", "#111", 0.2, -60)), src=SRC["nhhc"])
sc(1, SE(dash_r(TO_BUSAN, 0), mark("busan", "blue", 0.1), badge([129.2, 35.13], "부산 상륙 실패", RED, 0.3, -60)), stamp={"text": "작전 실패", "on": "끝나", "x": 0.5, "y": 0.4}, src=SRC["ency"])
sc(1, SEA(B(B0), E(E0, None), dash_b([B0, E0], 0)), hook={"hud": [HUD("약 4시간", "발견에서 침몰까지", on="네 시간")]}, src=SRC["kim"])
sc(1, FT(B([129.385, 35.115]), radar([129.37, 35.1], 0.1, 0.9, "blue", "잔해 수색")), hook={"hud": [HUD("약 4시간", "잔해 수색", on="네 시간")]}, src=SRC["choi"])
sc(1, AI("debris_search", title="잔해를 살피다", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, SE2(B(B_HOME, at=0.1, dur=5), mark("pohang", "blue", 0.4), LOCK("pohang", 0.5, "포항으로")), clock="06:00", src=SRC["choi"])
sc(1, AI("dawn_return", title="다친 전우를 싣고", sub="재연"), label=DRAMA, src=SRC["choi"])
sc(1, text("전병익 중사", "dark", "장전수 · 대한해협 해전 전사"), src=SRC["seoul15"])
sc(1, text("김창학 하사", "dark", "조타수 · 이틀을 더 버티다"), src=SRC["kim"])
sc(2, text("김창학 하사 · 스물한 살", "dark", "1950. 6. 28 숨지다"), src=SRC["kim"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], mark("seoul", "red", 0.1), LOCK("seoul", 0.2, "서울 함락")), date="1950. 6. 28")
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], mark("busan", "blue", 0.1), badge("busan", "지켜진 뒷문", "#2e66d8", 0.3, -70)))
sc(1, phl("refugees_road", "1950", "남쪽으로 향하는 피란 행렬"))
sc(1, phl("rok_july", "1950. 7. 5", "전선으로 향하는 국군"))
sc(2, SE(mark("busan", "blue", 0), mark("sink", "blue", 0.1), badge("sink", "1961. 4 승전 공표", "#2e66d8", 0.3, -70)), src=SRC["choi"])
next_act()

# ===== 제7막 지켜진 뒷문 =====
sc(1, SE(B(B0), mark("busan", "blue", 0.1)), chapter={"num": "제7막", "title": "지켜진 뒷문"}, legend=LEG_S)
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, RS(0))
sc(1, RS(1, "첫째"))
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "전쟁 두 달 반 전 도착", "#2e66d8", 0.2, -80)), date="1950. 4. 10", src=SRC["choi"])
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "월급과 바느질삯으로 산 배", "#2e66d8", 0.2, -80)), src=SRC["nd"])
sc(1, SE(B(B0), badge(B0, "사실상 유일한 전투함", "#2e66d8", 0.2, -80)), src=SRC["ency"])
sc(1, RS(2, "둘째"))
sc(1, SEA(B(B0), E(E0, None), dash_b([B0, E0], 0.1), badge(E0, "연기 한 줄", "#111", 0.3, -60)), src=SRC["choi"])
sc(1, SEA(B(B_TURN, at=0, dur=3), E(E0, None)), src=SRC["choi"])
sc(1, SEA(B(B0), dash_b([B0, [129.5, 35.62]], 0.1), E(E0, None), dash_r([E0, [129.56, 35.3]], 0.3), badge([129.53, 35.62], "엇갈렸다면?", "#111", 0.5, -40)))
sc(1, RS(3, "셋째"))
sc(1, TL([{"date": "21:10", "text": "연기 발견", "at": 0.0}, {"date": "22:00", "text": "정지 신호", "at": 0.15}, {"date": "23:00", "text": "병력 확인", "at": 0.3}, {"date": "00:10", "text": "격침 명령", "at": 0.45}], "두 시간 넘게 지켜본 뒤"), src=SRC["times"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None), badge(B_CHASE[-1], "보고 → 명령", "#2e66d8", 0.2, -80)), src=SRC["ency"])
sc(1, CHS(B(B_CHASE[-1]), E(E_FLEE[-1], None), badge(B_CHASE[-1], "쏠 때와 쏘지 않을 때", "#111", 0.2, -80)))
sc(1, RS(4, "넷째"))
sc(1, FT(B(BF), E(EF, None)), hook={"hud": [HUD("100발", "멀리서 쏠 여유 없음", on="백 발", color=RED)]})
sc(1, CL(B(BC2, None), E(EC2, None), ring(EC2, 0.37, "400야드 안쪽", RED, 0.2)), src=SRC["nhhc"])
sc(1, FT(B(BF), E(EF, None), clash(EF, 0.1)))
sc(1, FT(B(BF), E(EF, None), shock([BF, [BF[0] + 0.004, BF[1] - 0.002]], 0.2)))
sc(1, text("전사 2명", "dark", "전병익 중사 · 김창학 하사"), src=SRC["nhhc"])
sc(1, SE2(mark("busan", "blue", 0.1), LOCK("busan", 0.2, "이 하룻밤이 바꾼 것")))
sc(1, JP(plane(TFS, 3, 3.5, 0.1), mark("busan", "blue", 0)), date="1950. 7. 1", src=SRC["tfs"])
sc(1, JP(*[ship(r, None, "blue", 0.1 + 0.2 * i, 4, size=0.8, color=BC) for i, r in enumerate(SHIP_IN)], mark("busan", "blue", 0)), date="1950. 7. 2", src=SRC["tfs"])
sc(1, phl("lst_25th", "1950. 7", "한국으로 떠나는 미 제25사단 (일본 사세보)"))
sc(1, PEN(mark("busan", "blue", 0), line([[128.35, 36.15], [128.45, 35.8], [128.4, 35.45], [128.25, 35.15]], 0.1, YEL), line([[128.35, 36.15], [128.9, 36.15], [129.37, 36.05]], 0.1, YEL),
          badge("busan", "남은 마지막 항구", "#2e66d8", 0.3, -70)), date="1950. 8", src=SRC["nhhc"])
sc(1, phl("pusan_105", "1950. 8", "낙동강 방어선의 미군 포병"))
sc(1, BS(mark("busan", "red", 0.1), dash_r([[129.3, 35.05], [129.06, 35.1]], 0.2), LOCK("busan", 0.4, "만약 그날 밤")))
sc(2, SE(mark("busan", "blue", 0), E(E_FLEE[-1], None)), clip=clip("미 해군역사유산사령부 H-Gram 050 (요지)", "부산 상륙이 성공했다면\n[[전쟁의 결과]]가 달라졌을지도 모른다", at=0.3), src=SRC["nhhc"])
sc(1, PEN(line(P38, 0, "#ff6a5a"), *[red_a(a, 0) for a in INV], E(NK_SOUTH, at=0, dur=3), dash_r([[129.62, 35.6], [129.06, 35.1]], 0.2)))
sc(1, SE(B(BF), mark("busan", "blue", 0), badge(BF, "포탄 100발짜리 배 한 척", "#2e66d8", 0.2, -80)))
sc(1, punch("그렇습니다"))
sc(1, SE(B(B0), mark("busan", "blue", 0), badge(B0, "전쟁 내내 바다를 지키다", "#2e66d8", 0.2, -80)))
sc(1, JH(B([128.7, 35.1]), badge("jinhae", "1960 퇴역", "#111", 0.2, -80)), src=SRC["wiki"])
sc(2, AI("mast", title="남은 돛대 하나", sub="재연"), label=DRAMA, src=SRC["wiki"])
sc(1, phl("pkg", "2010년대", "김창학함과 같은 급 유도탄고속함 (윤영하함)"), date="2014", src=SRC["segye"])
sc(2, bars("같은 무게 (톤)", [{"label": "백두산함 (1950)", "value": 450, "display": "450톤급", "color": "blue", "at": 0.1}, {"label": "김창학함 (2014)", "value": 450, "display": "450톤급", "color": "blue", "at": 0.4}]), src=SRC["segye"])
sc(1, phl("pkg_sea", "2012", "바다를 달리는 유도탄고속함"), stamp={"text": "김창학함", "on": "김창학함", "x": 0.5, "y": 0.36}, src=SRC["segye"])
sc(1, AI("helm_hands", kb="in", title="스물한 살 조타수", sub="재연"), label=DRAMA)
sc(1, text("을지무공훈장 · 태극무공훈장", "dark", "김창학 하사 추서 · 최용남 중령"), src=[12, 9])
sc(1, SE(E(E_FLEE, "이름 없는 배", at=0, dur=3), dash_r(TO_BUSAN, 0.2)))
sc(1, SE(E(E_FLEE[-1], None), B(B_CHASE[-1], "백두산함", at=0.2)))
SOMBER = nid()
sc(1, SE(B(B0), mark("busan", "blue", 0), badge(B0, "월급으로 사고 목숨으로 지킨 배", "#2e66d8", 0.2, -80)))
sc(1, AI("sea_flowers", title="대한해협 깊은 곳", sub="재연"), label=DRAMA)
sc(1, SE2(mark("busan", "blue", 0.1), LOCK("busan", 0.2, "이 땅의 마지막 문")))
sc(1, AI("sea_flowers", kb="out", title="그 바다에 잠든 두 수병", sub="재연"), label=DRAMA)
sc(1, {"type": "endcard", "title": "대한해협에 잠든\n두 수병을 기억하며", "q": pin("pkg_fire")}, tail=1.0)
assert CUR["i"] == len(ACTS[7]), (CUR, len(ACTS[7]))

# ===== 재연 일러스트 =====
REUSE = {}
TAIL = ", cinematic photorealistic reenactment, June 1950 Korea, muted desaturated film color, 35mm documentary still, film grain, faces not identifiable, absolutely no flags, no banners, no text, no letters, no numbers, no hull numbers."
PCB = "a small slim grey 1944 American-built submarine chaser warship of about 450 tons with a single tall mast, a small bridge and one small deck gun on the bow"
STM = "a rusty dark old coastal steamer of about 1,000 tons with one tall smokestack belching black coal smoke"
SAIL = "clearly East Asian Korean young sailors in 1950 plain white navy jumpers and dark caps, no insignia"
NKS = "North Korean soldiers in plain khaki 1950 uniforms and soft field caps, no insignia, no red stars"
NEW = {
    "night_sea": "Night on a dark calm sea in June 1950, " + PCB + " floating alone under a cloudy sky, faint last light on the horizon, tiny figures on deck, wide shot",
    "steamer_dusk": "Late dusk on the open sea, " + STM + " heading south, dark silhouette against a dim grey-blue horizon, seen from far away across the water",
    "searchlight_deck": "Night at sea in June 1950, a bright white searchlight beam from the left falls on " + STM + ", its open deck densely crowded with dark silhouettes of many armed soldiers with rifles, seen from about 300 meters away, no faces visible",
    "sewing_wives": "Evening in 1949 Korea, inside a small room with a warm oil lamp, several Korean women in plain 1940s hanbok sewing clothes by hand, piles of cloth and knitting yarn on the floor, seen from behind and the side, faces not visible",
    "wheelhouse": "Night in June 1950, inside the small cramped wheelhouse of " + PCB + ", a young " + SAIL.replace("sailors", "sailor") + " gripping the ship's wooden steering wheel, seen from behind, dim red light, sea spray on cracked windows",
    "helm_hands": "Close-up of two young hands gripping a worn wooden ship's steering wheel in a dim wheelhouse at night in 1950, sea spray on the window behind, dramatic low light, no blood",
    "pay_envelopes": "1949 Korea, a wooden table with many small brown paper pay envelopes, a few old paper banknotes and coins being collected into a wooden donation box, a navy cap beside it, warm light, no people",
    "rusty_ship": "Winter 1949 at a grey New York harbor pier, " + PCB + " heavily rusted with peeling paint, empty decks, no gun mounted, cold misty morning, old warehouses behind",
    "ammo_crates": "A few old wooden ammunition crates for naval gun shells stacked on the steel deck of a small warship, one crate open showing brass 3-inch shells, harsh light, close-up",
    "rust_hammer": "Spring 1950 at a Korean naval pier in Jinhae, " + SAIL + " hammering rust off the grey steel hull of " + PCB + ", flakes of red rust, paint buckets, cherry blossoms on the hills behind",
    "commandos_ship": "Dusk in June 1950, " + NKS + " packed tightly on the open deck of " + STM + " at sea, rifles and ammunition boxes, seen from behind and above, no faces visible",
    "sailors_run": "Midday in June 1950 at a Korean naval pier, " + SAIL + " running up a narrow gangway onto " + PCB + ", carrying small bags, urgent mood, seen from behind",
    "smoke_horizon": "A thin line of black coal smoke rising from a tiny ship far away on the horizon of a dark grey sea at late dusk, wide calm water, seen from a small warship's deck rail",
    "signal_lamp": "Night at sea in June 1950, a " + SAIL.replace("sailors", "sailor") + " operating a signal lamp with shutters on the bridge wing of a small warship, a bright flash of light toward a dark ship on the horizon, seen from behind",
    "gun_crew_night": "Night at sea in June 1950, " + SAIL + " in steel helmets crowding around the single small deck gun on the bow of " + PCB + ", loading a shell, dark sea and spray, seen from behind",
    "gun_fire_night": "Night at sea in June 1950, " + PCB + " firing its single small bow deck gun, bright orange muzzle flash lighting the sea spray, seen from the side at a distance",
    "steamer_fire": "Night at sea, " + STM + " firing machine guns and a small bow gun, lines of orange tracer bullets crossing the dark water toward the viewer, seen from a distance",
    "close_duel": "Night at sea in June 1950, two ships very close to each other exchanging fire, " + PCB + " on the left and " + STM + " on the right, muzzle flashes and tracers between them, splashes in the water, wide shot",
    "mess_room": "Night in 1950, a small dim narrow mess room below deck of a small warship lit by a swinging lamp, an empty stretcher, bandages and a medical bag on a table, no people visible, no blood",
    "steamer_burning": "Night at sea, " + STM + " hit on its bridge, burning with dark red smoke and fire, starting to list to the left, seen from about 500 meters away, sparks over the water",
    "gun_repair": "Night at sea in June 1950, " + SAIL + " kneeling around the jammed small deck gun on the bow of a warship working with tools under a dim flashlight, seen from behind, tense mood",
    "sinking_dawn": "Before dawn on a dark calm sea, the stern of a sinking old steamer disappearing under the water, steam and smoke, floating debris and wooden planks, faint blue light on the horizon, wide shot, no people visible",
    "debris_search": "Before dawn on a grey sea in June 1950, " + PCB + " slowly moving among floating wreckage and wooden debris, a searchlight sweeping the water, wide shot",
    "dawn_return": "Early morning in June 1950, " + PCB + " sailing alone along a misty Korean east coast toward the sunrise, calm sea, soft golden light, wide shot",
    "mast": "An old grey steel ship's mast standing alone as a memorial on a green lawn in front of low buildings by a calm harbor, quiet morning, painterly but realistic, no people",
    "sea_flowers": "White chrysanthemum flowers floating on a calm deep blue sea in bright daylight, gentle waves, a far horizon, peaceful memorial mood, no people, no ships",
    "pacific_voyage": "1950, " + PCB + " sailing alone across the vast open Pacific Ocean at sunset, long swells, golden light, a small island far away, wide shot",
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

# 출처: 숫자가 들어간 문장에 src가 없으면 기본 [1, 4] (백과사전 · 최영섭 회고 — research.md)
for s in S:
    if "src" not in s and any(ch.isdigit() for l in s["lines"] for ch in (l if isinstance(l, str) else l["t"])):
        s["src"] = [1, 4]

# 지도 위 배 이름표 정리: 같은 배 끝점에 badge·lock이 있으면 그 배 이름표는 뺀다 (겹침 방지)
for s_ in S:
    v_ = s_["visual"]
    if v_.get("type") != "map":
        continue
    pts_ = [tuple(it["p"]) for it in v_["items"] if it.get("k") in ("badge", "lock") and isinstance(it.get("p"), list)]
    for it in v_["items"]:
        if it.get("k") == "ship" and it.get("label") and tuple(it["path"][-1]) in pts_:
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
board = {"title": "대한해협 해전", "subtitle": "포탄 백 발의 배 한 척 · 1950", "style": 2, "tts_mode": "act", "sfx_policy": "doc", "bgm_rel_db": -24, "sub_max": 28, "sync_limit": 0.5,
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

