# EP42 원산만 861일 해상 봉쇄(1951~1953) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
# ⚠️ storyboard.json을 손으로 고친 뒤에는 다시 돌리지 말 것 (수정 사항이 덮어써짐)
# 지도사 화면 표준 + DocuKit + 롱폼 표준 + 초반 후킹 표준 · 목소리 승현 eleven_v3 · 나레이션 말투 표준 · 지도 아이템 ship·beacon · 보드 raster_lod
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
    ("천구백오십삼년 칠월 이십칠일", "1953년 7월 27일"), ("천구백오십일년 이월 십육일", "1951년 2월 16일"), ("천구백오십일년 일월", "1951년 1월"), ("천구백오십일년 칠월", "1951년 7월"),
    ("천구백오십일년 봄", "1951년 봄"), ("천구백오십이년 일월", "1952년 1월"), ("천구백오십이년 봄", "1952년 봄"), ("천구백오십이년", "1952년"), ("천구백오십삼년", "1953년"),
    ("천구백오십년 시월", "1950년 10월"), ("천팔백육십삼년", "1863년"), ("천구백육십팔년 일월", "1968년 1월"),
    ("밤 아홉 시 오십구 분", "밤 9시 59분"), ("일 분 뒤", "1분 뒤"), ("밤 열 시", "밤 10시"), ("오전 열 시", "오전 10시"), ("오후 네 시 반", "오후 4시 반"), ("열두 시간", "12시간"),
    ("팔백육십일 일", "861일"), ("육이오 전쟁", "6·25 전쟁"), ("삼만에서 팔만 명", "3만에서 8만 명"), ("삼팔선", "38선"),
    ("시월 십일 무렵", "10월 10일 무렵"), ("시월 십이일", "10월 12일"), ("시월 십팔일", "10월 18일"), ("시월 이십육일", "10월 26일"), ("시월 이십일일", "10월 21일"),
    ("십이월 구일", "12월 9일"), ("이월 십이일", "2월 12일"), ("이월 십육일", "2월 16일"), ("이월 이일", "2월 2일"), ("이월 십사일", "2월 14일"), ("이월 이십사일", "2월 24일"),
    ("이십이일로", "22일로"), ("사월 초", "4월 초"), ("사월 말", "4월 말"), ("오월 이십일", "5월 20일"), ("오월 하순", "5월 하순"), ("오월 이십칠일", "5월 27일"),
    ("칠월 오일", "7월 5일"), ("칠월 십칠일", "7월 17일"), ("칠월 칠일", "7월 7일"), ("칠월 이십칠일", "7월 27일"), ("팔월 사일", "8월 4일"), ("팔월 이십일", "8월 20일"),
    ("팔월 일일", "8월 1일"), ("십일월 이십팔일", "11월 28일"), ("유월 구일", "6월 9일"), ("구월 십오일", "9월 15일"), ("일월 이일", "1월 2일"), ("사월 이십삼일", "4월 23일"),
    ("삼월부터 오월까지", "3월부터 5월까지"), ("칠월에는", "7월에는"), ("팔월 미 해군", "8월 미 해군"), ("삼월에 열네 개", "3월에 14개"), ("삼월 한 달", "3월 한 달"), ("삼월에는", "3월에는"),
    ("사월에는", "4월에는"), ("이 사월을", "이 4월을"),
    ("미 제십군단", "미 제10군단"), ("미 해병 제일사단", "미 해병 제1사단"), ("제구십오 기동부대", "제95 기동부대"), ("독립 제사십이중대", "독립 제42중대"),
    ("제칠함대", "제7함대"), ("제사십일 독립 코만도", "제41 독립 코만도"), ("해병 제팔대대", "해병 제8대대"), ("오백십육정", "516정"),
    ("삼천 개", "3천 개"), ("사천 개", "4천 개"), ("천 제곱킬로미터", "1천㎢"), ("열두세 명", "12~13명"), ("이백 명", "200명"), ("백십 명", "110명"), ("일곱 개", "7개"),
    ("팔백 미터", "800m"), ("일 점 육 킬로미터", "1.6km"), ("십육 킬로미터", "16km"), ("삼십일 일 가운데 삼십일 일", "31일 가운데 31일"), ("사십이 일", "42일"), ("팔십팔 년", "88년"),
    ("사천구백 발", "4,900발"), ("삼 주", "3주"), ("이백사십칠 번", "247번"), ("오백 개", "500개"), ("일곱 문", "7문"), ("다섯 문", "5문"), ("삼백 명", "300명"),
    ("백이십 킬로미터", "120km"), ("열네 개", "14개"), ("칠십여 명", "70여 명"), ("사십오 일", "45일"), ("십육 일", "16일"), ("십이 일", "12일"), ("칠백삼십 미터", "730m"),
    ("여덟 대", "8대"), ("서른한 번", "31번"), ("다섯 대", "5대"), ("팔만 명", "8만 명"), ("사단 네 개", "사단 4개"), ("다섯 명", "5명"), ("칠십오 밀리", "75mm"), ("여섯 명", "6명"),
    ("구십 퍼센트", "90%"), ("오백이십삼 발", "523발"), ("오백오십삼 발", "553발"), ("서른한 개", "31개"), ("열세 명", "13명"), ("십육 인치", "16인치"), ("삼백 발", "300발"),
    ("팔백팔십 발", "880발"), ("서해 다섯 개 섬", "서해 5개 섬"), ("트럭 오백 대", "트럭 500대"), ("서른한 명", "31명"), ("십오 년", "15년"),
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

# 좌표는 개략 (여도는 위키백과 브리스코 비행장 좌표 · 다른 섬·반도·포대는 지도 위치 근사 — research.md '확인 못 한 것')
P = {
    "wonsan": [127.446, 39.15, "원산"], "kalma": [127.515, 39.2, "갈마반도"], "kalmab": [127.49, 39.172, "갈마반도 밑동"], "hodo": [127.6, 39.268, "호도반도"],
    "yodo": [127.624, 39.233, "여도"], "sindo": [127.57, 39.212, "신도"], "daedo": [127.537, 39.219, "대도"], "sodo": [127.588, 39.2, "소도"], "hwangto": [127.53, 39.19, "황토도"],
    "ungdo": [127.553, 39.243, "웅도"], "inner": [127.5, 39.245, "만 안쪽 섬"], "hungnam": [127.62, 39.83, "흥남"], "hamhung": [127.53, 39.92, "함흥"],
    "pyongyang": [125.75, 39.03, "평양"], "seoul": [126.978, 37.566, "서울"], "pyeongtaek": [127.11, 36.99, "평택"], "kaesong": [126.55, 37.97, "개성"],
    "panmun": [126.677, 37.956, "판문점"], "yangdo": [129.38, 40.7, "양도"], "songjin": [129.2, 40.67, "성진"], "sea": [127.78, 39.2, "동해"],
}
V = {
    "kor": {"center": [127.7, 38.25], "span": 6.0}, "east": {"center": [127.85, 39.32], "span": 2.4}, "bay": {"center": [127.56, 39.212], "span": 0.42},
    "yo": {"center": [127.598, 39.23], "span": 0.18}, "wc": {"center": [127.49, 39.182], "span": 0.2},
}
P38 = [[124.8, 38.0], [125.8, 38.0], [126.6, 38.0], [127.4, 38.0], [128.2, 38.0], [128.65, 38.0]]
LINE51 = [[126.75, 37.0], [127.2, 37.05], [127.8, 37.15], [128.5, 37.3], [129.25, 37.4]]
MDL = [[126.15, 37.75], [126.7, 37.95], [127.1, 38.25], [127.55, 38.3], [127.95, 38.3], [128.3, 38.5], [128.4, 38.62]]
RAIL = [[[127.446, 39.15], [126.6, 39.1], [125.75, 39.03]], [[127.446, 39.15], [127.55, 39.55], [127.53, 39.92]], [[127.446, 39.15], [127.3, 38.6], [127.1, 38.1]]]
ENTRY = [[127.82, 39.2], [127.7, 39.205], [127.63, 39.205], [127.56, 39.192], [127.5, 39.185]]
ENTRY2 = [[127.82, 39.19], [127.7, 39.195], [127.62, 39.2], [127.55, 39.2]]
PATROL = [[127.72, 39.215], [127.66, 39.212], [127.62, 39.205], [127.66, 39.198], [127.72, 39.2]]
SAMPAN = [[127.49, 39.2], [127.515, 39.212], [127.533, 39.218]]
EVAC = [[127.624, 39.228], [127.66, 39.215], [127.75, 39.2], [127.85, 39.18]]
SWEEP = [[127.8, 39.19], [127.7, 39.2], [127.64, 39.205]]
CHINA_IN = [[[126.6, 40.6], [127.0, 39.9]], [[127.3, 40.6], [127.45, 39.95]], [[125.9, 40.5], [126.3, 39.8]]]
EVAC_E = [[127.62, 39.8], [128.4, 39.2], [129.1, 38.0], [129.4, 37.0]]
LEG = [{"icon": "kr", "text": "한국 해병대·유엔군"}, {"icon": "nk", "text": "북한군·중공군"}, {"icon": "route", "text": "봉쇄 함대"}]
SEAV = ("bay", "yo", "wc", "east")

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


QUESTION = "상륙 한 번 없이\n원산의 바다는 어떻게\n861일 동안 닫혀 있었을까?"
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


KOR = lambda *items, tilt=8, **kw: M("kor", *items, tilt=tilt, **kw)
EA = lambda *items, tilt=12, **kw: M("east", *items, tilt=tilt, **kw)
BAY = lambda *items, tilt=18, **kw: M("bay", *items, tilt=tilt, **kw)
YO = lambda *items, tilt=24, **kw: M("yo", *items, tilt=tilt, **kw)
WC = lambda *items, tilt=22, **kw: M("wc", *items, tilt=tilt, **kw)

KC = "#e3e9ef"   # 한국 함정
UC = "#eef3f8"   # 미·영 군함
NJ_ = "#b0553a"  # 북한 삼판선
K = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "blue", at, dur, color=KC, size=kw.pop("size", 0.7), **kw)
US = lambda path, label=None, at=0.0, dur=3.0, size=1.2, **kw: ship(path, label, "blue", at, dur, color=UC, size=size, **kw)
SP = lambda path, label=None, at=0.0, dur=3.0, **kw: ship(path, label, "red", at, dur, color=NJ_, size=0.45, **kw)
BAT = lambda p, at=0.1, text="해안포", on=None: unit(p, text, "red", at, on=on)
ISL = lambda at=0.0: [unit(k, P[k][2], "blue", at + 0.08 * i) for i, k in enumerate(["yodo", "sindo", "daedo", "hwangto"])]
FIRE3 = lambda at=0.2: shock([P["hodo"][:2], P["kalma"][:2], P["inner"][:2]], at, 0.8)
NIGHT = {"night": True}


def DD(n=2, at=0.0, dur=5.0, path=ENTRY, label=None):
    """구축함 대열 — 같은 길을 조금씩 물려 동시에 출발 (첫 프레임부터 보이게)"""
    return [US([[x + 0.025 * i, y - 0.002 * i] for x, y in path], label if i == 0 else None, at, dur) for i in range(n)]


def R4(n_on, on=None):
    names = ["섬이라는 마개", "바다를 쥔 함대", "오지 않을 상륙의 그림자", "섬을 지킨 사람들"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("861일을 버틴 네 가지 이유", items)


SRC = {"kinney": [1], "field10": [2], "wiki": [3], "hgram": [4], "wright": [5], "kmc": [6], "kmd": [7], "truman": [8], "ni": [9], "dtic": [10], "aks": [11],
       "field12": [12], "dc": [13], "photo": [14], "stp": [15], "ryodo": [16], "kmc2": [6, 7], "us": [2, 12]}

# ===== 콜드 오프닝 =====
sc(1, BAY(US([127.62, 39.19], "세인트폴함", 0), BAT("kalma", 0.3, "북한군 해안포대"), **NIGHT), date="1953. 7. 27", clock="21:59", legend=LEG, src=SRC["stp"],
   hook={"hud": [HUD("1953. 7. 27", "원산 앞바다", "밤", count=False)]}, sfx=WIND(0))
sc(1, phl("stpaul_last", "1953. 7. 27", "정전 직전 원산 부근에서 해안포대를 쏘는 세인트폴함"), src=SRC["stp"])
sc(1, BAY(US([127.62, 39.19], "세인트폴함", 0), LOCK("kalma", 0.3, "목표 · 해안포대"), **NIGHT), clock="21:59", hook={"hud": [HUD("21:59", "마지막 포격", "정전 발효 1분 전", on="아홉 시", color=YEL)]}, src=SRC["photo"])
sc(1, AI("gunfire_night", title="밤바다의 마지막 포성", sub="재연"), label=DRAMA, sfx=FAR(0.2))
sc(1, BAY(US([127.62, 39.19], None, 0), shock([P["kalma"][:2]], 0.0, 0.9), **NIGHT), clock="22:00", clip=clip("정전협정", "1953. 7. 27 밤 10시\n[[효력 발생]]", on="열 시", recreated=False))
sc(1, phl("armistice", "1953. 7. 27", "판문점 정전협정 서명"), src=SRC["stp"])
sc(1, BAY(*ISL(0), badge("wonsan", "언제 시작됐을까?", "#111", 0.3, -70), **NIGHT))
sc(1, BAY(*ISL(0.2), **NIGHT), hook={"hud": [HUD("861일", "원산 해상 봉쇄", "1951. 2. 16 ~ 1953. 7. 27", on="팔백육십일", color=RED)]}, src=SRC["kinney"])
sc(1, BAY(*DD(2, 0.1, 6), BAT("wonsan", 0.6, "원산항")), date="1951. 2. 16", src=SRC["field10"])
sc(1, TL([{"date": "1951. 2. 16", "text": "봉쇄 시작", "at": 0.1}, {"date": "1953. 7. 27", "text": "정전", "on": "정전까지"}], "861일"), src=SRC["kinney"])
sc(1, phl("stpaul_1951", "1951. 4. 20", "원산 앞바다에서 포격을 준비하는 세인트폴함"), clip=clip("미 해군 평가", "현대 해전사에서\n[[가장 긴 해상 봉쇄]]", at=0.3, recreated=False), src=SRC["wiki"])
sc(1, EA(badge("sea", "원산만 · 영흥만", "#2e66d8", 0.2, -40), LOCK("wonsan", 0.4)))
sc(1, BAY(*ISL(0), LOCK("wonsan", 0.3, "이상한 점 하나")))
sc(1, BAY(LOCK("wonsan", 0.2, "상륙 0번"), BAT("wonsan", 0.1, "원산")), stamp={"text": "상륙 0번", "on": "한 번도", "x": 0.5, "y": 0.42})
sc(1, BAY(*ISL(0.1), ring("yodo", 3, None, CYA, 0.5)), src=SRC["kmc"])
sc(1, troops(10, side="kr", cols=10, title="섬을 지킨 병력", labels=[{"x": 0.5, "y": 0.76, "text": "중대 하나 → 대대 하나", "on": "대대 하나", "color": "blue"}]), src=SRC["wright"])
sc(1, EA(unit("wonsan", "적군 수만 명", "red", 0.2, pulse=True), unit("yodo", "섬", "blue", 0.1)), src=SRC["us"])
sc(1, troops(40, side="nk", cols=10, title="원산 일대에 묶인 적", labels=[{"x": 0.5, "y": 0.76, "text": "3만 ~ 8만 명 (기록마다)", "on": "삼만에서", "color": "red"}]), src=SRC["us"])
sc(1, AI("island_trench", title="원산만 섬 위의 한국 해병", sub="재연"), label=DRAMA)
sc(1, stage([C("kr_point", 0.4, 500, at=0.05, face="smug", prop="helmet", anim="bounce")], [pop("bubble", 0.68, 0.3, "우리가 여기 있는 한!", at=0.1), pop("label", 0.68, 0.62, "맞은편엔 수만 명", at=0.5)]))
sc(1, BAY(*ISL(0), badge("wonsan", "질문 하나", "#111", 0.3, -80)))
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, black(" ", "정말 값어치가 있었을까?"))
sc(1, {"type": "titlecard", "title": "원산만 861일 해상 봉쇄", "sub": "상륙 한 번 없이 닫힌 바다 · 1951~1953", "at": 0, "q": pin("manchester_fire")}, flash=True)
next_act()

# ===== 제1막 기뢰 삼천 개의 바다 =====
sc(1, KOR(line(P38, 0.1, "#ff6a5a")), chapter={"num": "제1막", "title": "기뢰 3천 개의 바다"}, date="1950. 10", legend=LEG)
sc(1, KOR(line(P38, 0, "#ff6a5a"), blue_a([[127.0, 37.6], [126.2, 38.8]], 0.2), blue_a([[128.6, 37.8], [127.6, 39.0]], 0.4)), date="1950. 10")
sc(1, EA(blue_a([[128.4, 38.4], [127.5, 39.12]], 0.1), mark("wonsan", "blue", 0.6, "원산")), date="1950. 10. 10 무렵")
sc(1, EA(LOCK("wonsan", 0.3, "원산은 어떤 곳?")))
sc(1, BAY(LOCK("wonsan", 0.2, "말굽 모양 만 안쪽"), line([[127.47, 39.24], [127.58, 39.27], [127.66, 39.25]], 0.4, "#7fd3ff")))
sc(1, phl("refinery", "1950", "폭격 뒤의 원산 정유 공장"))
sc(1, EA(*[line(r, 0.1 + 0.2 * i, "#ffd400") for i, r in enumerate(RAIL)], mark("pyongyang", "red", 0.2), mark("hamhung", "red", 0.4)))
sc(1, EA(*[line(r, 0, "#ffd400") for r in RAIL], LOCK("wonsan", 0.3, "북쪽 동해안의 목")))
sc(1, phl("missouri_1950", "1950. 10. 25", "원산 바깥 항구에 닻을 내린 전함 미주리"))
sc(1, BAY(*[ship(p, None, "blue", 0.2 * i, 5, color=KC, size=0.5) for i, p in enumerate([SWEEP, [[x, y - 0.01] for x, y in SWEEP]])]), date="1950. 10. 10", src=SRC["wiki"])
sc(1, AI("minefield_sweep", title="원산 앞바다의 기뢰밭", date="1950. 10", sub="재연"), label=DRAMA)
sc(1, BAY(*[mark([127.62 + 0.03 * (i % 6), 39.16 + 0.018 * (i // 6)], "red", 0.05 * i) for i in range(18)]), hook={"hud": [HUD("3,000개+", "원산 앞바다 기뢰", "미 해군 기록", on="삼천", color=RED)]}, src=SRC["hgram"])
sc(1, flat([132, 40], 26, pins=[fpin([37.6, 55.75], "소련", flag="su", at=0.1), fpin([127.446, 39.15], "원산", flag="nk", at=0.6)], routes=[route([37.6, 55.75], [127.446, 39.15], "기뢰 4천 개+", at=0.4, color=RED)]), src=SRC["hgram"])
sc(1, BAY(ring("sea", 17, "약 1천㎢ (400제곱마일)", RED, 0.2)), src=SRC["ni"])
sc(1, BAY(*ISL(0.1), badge([127.7, 39.17], "섬 많고 물 얕은 바다", "#111", 0.4, -40)))
sc(1, BAY(ship([[127.72, 39.19], [127.68, 39.195]], "파이럿함", "blue", 0, 3, color=UC, size=0.6, sink=2.5), clash([127.68, 39.195], 2.4, 0.8)), date="1950. 10. 12", clock="12:09", src=SRC["hgram"])
sc(1, BAY(ship([127.68, 39.195], None, "blue", 0, 2, color=UC, size=0.6, sink=0.1), ship([[127.7, 39.205], [127.69, 39.203]], "플레지함", "blue", 0, 2, color=UC, size=0.6, sink=1.6), clash([127.69, 39.203], 1.5, 0.8)), src=SRC["wiki"])
sc(1, AI("sea_flowers", title="돌아오지 못한 수병들", sub="재연"), label=DRAMA, src=[3, 4])
sc(1, phl("smith", "1950", "제95 기동부대 사령관 앨런 스미스 소장 (왼쪽)"), src=SRC["hgram"])
sc(1, black(" "), clip=clip("스미스 소장의 전보 (요지)", "해군도 없는 나라에\n[[바다의 주도권]]을 빼앗겼다", at=0.1), src=SRC["hgram"])
sc(1, W([{"kind": "ship", "x": 0.3, "y": 0.5, "w": 520, "label": "강철 군함"}, {"kind": "galley", "x": 0.76, "y": 0.66, "w": 280, "label": "낡은 배", "sub": "기뢰를 뿌린 배"}], bg="sea", title="발이 묶인 함대"))
sc(1, phl("yms516", "1950. 10. 18", "자기 기뢰에 맞아 가라앉는 한국 해군 소해정 516정"), src=SRC["photo"])
sc(1, BAY(ship([127.66, 39.2], "516정", "blue", 0, 2, color=KC, size=0.5, sink=0.6), clash([127.66, 39.2], 0.5, 0.7)), date="1950. 10. 18")
sc(1, TL([{"date": "10. 20", "text": "상륙 예정", "at": 0.1}, {"date": "10. 25~26", "text": "실제 상륙", "on": "늦어졌습니다"}], "늦어진 상륙"), src=SRC["dtic"])
sc(1, EA(mark("wonsan", "blue", 0.1, "국군"), badge("wonsan", "이미 국군 손에", "#2e66d8", 0.3, -60)))
sc(1, phl("lst_wonsan", "1950. 10. 26", "원산에서 짐을 부리는 한·미 상륙함들"), date="1950. 10. 26")
sc(1, stage([C("us_shrug", 0.4, 500, at=0.05, face="worried", prop="helmet", anim="tilt")], [pop("bubble", 0.68, 0.3, "기다린 보람이…", at=0.2)]))
sc(1, EA(*[red_a(a, 0.1 + 0.2 * i) for i, a in enumerate(CHINA_IN)]), date="1950. 11~12")
sc(1, EA(blue_a(EVAC_E, 0.2), mark("hungnam", "blue", 0.1)), date="1950. 12")
sc(1, EA(mark("wonsan", "red", 0.2, "원산 철수")), date="1950. 12. 9", src=SRC["wiki"])
sc(1, BAY(unit("wonsan", "북한군", "red", 0.1), *[mark([127.62 + 0.03 * (i % 5), 39.17 + 0.02 * (i // 5)], "red", 0.3 + 0.04 * i) for i in range(10)]), src=SRC["wiki"])
sc(1, AI("shore_battery", title="해안 동굴 속 대포", sub="재연"), label=DRAMA)
sc(1, BAY(BAT("hodo", 0.1), BAT("kalma", 0.3), BAT("inner", 0.5), badge("wonsan", "바다 요새 원산", RED, 0.7, -70)))
sc(1, BAY(BAT("hodo", 0), BAT("kalma", 0), BAT("inner", 0), blue_a([[127.85, 39.19], [127.66, 39.2]], 0.3), badge([127.75, 39.17], "다시 들어가겠다는 사람", "#2e66d8", 0.6, -40)))
next_act()

# ===== 제2막 다시 원산으로 =====
sc(1, phl("smith", "1951", "제95 기동부대 사령관 앨런 스미스 소장 (왼쪽)"), chapter={"num": "제2막", "title": "다시 원산으로"}, date="1951. 1")
sc(1, BAY(*[mark([127.62 + 0.03 * (i % 5), 39.17 + 0.02 * (i // 5)], "red", 0) for i in range(10)], badge("wonsan", "넉 달 전 그 바다", "#111", 0.3, -70)))
sc(1, KOR(line(LINE51, 0.1, CYA), mark("seoul", "red", 0.3), mark("pyeongtaek", "blue", 0.5)), date="1951. 1", src=SRC["wiki"])
sc(1, stage([C("us_point", 0.38, 520, at=0.05, face="determined", prop="officer", anim="bounce")], [pop("bubble", 0.66, 0.28, "바다에서 할 일이 있다!", at=0.1)]))
sc(1, KOR(line(LINE51, 0, CYA), blue_a([[129.0, 37.8], [127.7, 39.15]], 0.2, 1.2), mark("wonsan", "red", 0.6, "적의 등 뒤")))
sc(1, BAY(*ISL(0.2)), clip=clip("스미스 제독 (요지)", "값을 매길 수 없을 만큼\n[[귀한 섬들]]", at=0.3), src=SRC["field10"])
sc(1, BAY(*[ship(p, None, "blue", 0.2 * i, 5, color=KC, size=0.5) for i, p in enumerate([SWEEP, [[x, y - 0.01] for x, y in SWEEP]])]), date="1951. 2. 12", src=SRC["field10"])
sc(1, BAY(*DD(2, 0.1, 6), shock([P["wonsan"][:2]], 2.5, 0.9)), date="1951. 2. 16", src=SRC["field10"])
sc(1, BAY(*DD(2, 0, 6), badge([127.7, 39.17], "봉쇄 1일째", RED, 0.3, -40)), hook={"hud": [HUD("1일째", "861일 중", on="첫날")]})
sc(1, TL([{"date": "1951. 2", "text": "시작", "at": 0.1}, {"date": "?", "text": "언제 끝날까", "at": 0.6}], "아무도 몰랐던 길이"))
sc(1, BAY(US([127.6, 39.205], "오즈번함", 0), clash([127.6, 39.205], 0.6, 0.6), dash_r([P["sindo"][:2], [127.6, 39.205]], 0.4)), date="1951. 2. 18", src=SRC["field10"])
sc(1, BAY(BAT("sindo", 0.2, "신도에서?"), US([127.6, 39.205], None, 0)), src=SRC["field10"])
sc(1, BAY(BAT("sindo", 0, "섬의 대포"), shock([P["sindo"][:2]], 0.3, 0.9), US([127.6, 39.205], None, 0)))
sc(1, BAY(*ISL(0.1), LOCK("sindo", 0.4, "섬부터")))
sc(1, phl("o_kmc_flag", "1950. 9", "한강으로 향하는 한국 해병대 (서울 수복 작전)"))
sc(1, EA(mark("yodo", "blue", 0.2), badge("yodo", "독립 제42중대 · 1951. 2. 2 편성", "#2e66d8", 0.4, -60)), date="1951. 2. 2", src=SRC["kmc"])
sc(1, troops(10, side="kr", cols=10, title="독립 제42중대", labels=[{"x": 0.5, "y": 0.76, "text": "많아야 200명 남짓", "on": "이백", "color": "blue"}]))
sc(1, YO(K([[127.68, 39.21], [127.635, 39.228]], "한국 해병", 0.1, 4), mark("yodo", "blue", 0.8, "여도")), date="1951. 2. 14", src=SRC["kmc2"])
sc(1, BAY(LOCK("yodo", 0.2, "만 입구의 가장 큰 섬"), mark("yodo", "blue", 0)), src=SRC["ryodo"])
sc(1, BAY(mark("yodo", "blue", 0), LOCK("sindo", 0.3, "다음 · 신도")))
sc(1, BAY(US([127.62, 39.2], None, 0), US([127.64, 39.205], None, 0), shock([P["sindo"][:2]], 0.1, 0.8), K([[127.62, 39.195], [127.575, 39.208]], "해병 110명", 0.5, 3)), date="1951. 2. 24", src=SRC["field10"])
sc(1, AI("island_snow_marines", title="눈 덮인 신도에 오른 한국 해병", date="1951. 2", sub="재연"), label=DRAMA)
sc(1, YO(unit("sindo", "신도 · 한국 해병", "blue", 0.1), mark("yodo", "blue", 0)), src=SRC["truman"])
sc(1, BAY(mark("sindo", "blue", 0, "신도")), clip=clip("상륙 날짜 · 기록마다", "미 해군 기록 2. 24\n[[사진 기록 2. 22]]", at=0.2, recreated=False), src=[2, 8])
sc(1, BAY(*ISL(0.1), unit("sodo", "소도", "blue", 0.5)), date="1951. 2~3", src=SRC["aks"])
sc(1, BAY(*[unit(k, P[k][2], "blue", 0.1 + 0.07 * i) for i, k in enumerate(["yodo", "sindo", "daedo", "sodo", "hwangto", "ungdo"])]), hook={"hud": [HUD("7개 섬", "영흥만 일대", "한국 쪽 기록", on="일곱", color=CYA)]}, src=SRC["kmc"])
sc(1, BAY(*ISL(0), badge([127.7, 39.17], "항구의 섬 모두 확보", "#2e66d8", 0.3, -40)), date="1951. 4 초", src=SRC["field10"])
sc(1, phl("stpaul_shell", "1951", "세인트폴함 포탄이 터지는 원산 해안"))
sc(1, BAY(*ISL(0), mark("wonsan", "red", 0)), clip=clip("미 해군 공간사 (요지)", "원산에 돌아왔다\n[[원산 안은 아니더라도]]", at=0.1), src=SRC["field10"])
sc(1, BAY(*ISL(0), LOCK("wonsan", 0.3, "도시 X · 항구의 목 O")))
sc(1, BAY(*ISL(0.1), tilt=10))
sc(1, BAY(*ISL(0), line([[127.62, 39.17], [127.62, 39.25]], 0.3, YEL), badge([127.66, 39.18], "만 입구", "#7a5a00", 0.5, -30)))
sc(1, AI("cork_bay", title="병목의 마개", sub="재연"), label=DRAMA, src=SRC["wright"])
sc(1, BAY(LOCK("yodo", 0.2, "마개"), mark("yodo", "blue", 0)))
sc(1, BAY(*ISL(0), SP([[127.75, 39.2], [127.66, 39.21]], "드나드는 배?", 0.1, 4), ring("yodo", 4, None, CYA, 0.4)))
next_act()

# ===== 제3막 섬 위의 해병 =====
sc(1, YO(mark("yodo", "blue", 0), LOCK("yodo", 0.3, "섬 위의 생활")), chapter={"num": "제3막", "title": "섬 위의 해병"}, date="1951 봄", legend=LEG)
sc(1, YO(mark("yodo", "blue", 0), badge("yodo", "폭 800m · 길이 1.6km", "#2e66d8", 0.3, -80)), src=SRC["wright"])
sc(1, BAY(dash_b([P["yodo"][:2], P["wonsan"][:2]], 0.2), badge([127.53, 39.2], "약 16km", "#111", 0.6, -30)), src=SRC["wright"])
sc(1, BAY(mark("yodo", "blue", 0), unit("hodo", "적의 해안", "red", 0.2), unit("kalma", "적의 해안", "red", 0.4), unit("wonsan", "적의 해안", "red", 0.6)))
sc(1, BAY(mark("yodo", "blue", 0), BAT("hodo", 0.1), BAT("kalma", 0.3), dash_r([P["hodo"][:2], P["yodo"][:2]], 0.5), dash_r([P["kalma"][:2], P["yodo"][:2]], 0.6)))
sc(1, AI("island_trench", kb="out", title="바위 틈 참호", sub="재연"), label=DRAMA)
sc(1, YO(mark("yodo", "blue", 0), shock([[127.6, 39.262], [127.61, 39.255]], 0.2, 0.9)), clock="아침", sfx=FAR(0.2))
sc(1, stage([C("kr_shock", 0.4, 500, at=0.05, face="shock+sweat", prop="helmet", anim="shake")], [pop("bubble", 0.68, 0.3, "또 온다 엎드려!", at=0.1), pop("ex", 0.6, 0.55, at=0.4)]))
sc(1, BAY(SP(SAMPAN, None, 0.1, 5), mark("daedo", "blue", 0), **NIGHT), clock="밤")
sc(1, BAY(SP(SAMPAN, "삼판선", 0, 4), clash("daedo", 2.0, 0.7), mark("daedo", "blue", 0), **NIGHT), date="1951. 3", src=SRC["field10"])
sc(1, BAY(*ISL(0), badge([127.55, 39.2], "되찾기 시도 실패", RED, 0.4, -40)), date="1951. 4 말", src=SRC["field10"])
sc(1, BAY(*ISL(0), *DD(2, 0.2, 6, PATROL)))
sc(1, phl("manchester_ammo", "1951. 5. 3", "원산항 안에서 탄약을 옮겨 싣는 맨체스터함"))
sc(1, BAY(*DD(2, 0, 6, PATROL), shock([P["wonsan"][:2], P["kalmab"][:2]], 0.2, 0.8)), date="1951. 3", hook={"hud": [HUD("31 / 31일", "3월 포격한 날", on="삼십일 일 가운데", color=RED)]}, src=SRC["field10"])
sc(1, phl("toledo_salvo", "1952. 3. 2", "원산항 일대를 포격하는 순양함 톨레도"))
sc(1, flat([-85, 34], 30, pins=[fpin([-90.88, 32.35], "빅스버그", at=0.2)], title="미국 남북전쟁"), src=SRC["kinney"])
sc(1, bars("쉬지 않고 포격한 날 (일)", [{"label": "빅스버그 1863", "value": 42, "display": "42일", "color": "dark", "at": 0.1}, {"label": "원산 1951~53", "value": 861, "display": "861일", "color": "red", "at": 0.6}]), src=SRC["kinney"])
sc(1, BAY(*DD(2, 0, 6, PATROL), badge("wonsan", "금세 기록 경신", RED, 0.3, -70)))
sc(2, TL([{"date": "1863", "text": "빅스버그 42일", "at": 0.1}, {"date": "1951", "text": "원산", "on": "팔십팔"}], "88년 만의 기록"), src=SRC["kinney"])
sc(1, BAY(*DD(2, 0, 6, PATROL), badge([127.7, 39.17], "바다의 대가", RED, 0.3, -40)))
sc(1, BAY(US([127.6, 39.205], "오즈번함", 0), shock([[127.6, 39.205]], 0.4, 0.9)), src=SRC["kinney"])
sc(1, AI("anchor_chain", title="닻줄을 끊어라", sub="재연"), label=DRAMA, src=SRC["kinney"])
sc(1, phl("hyman_guns", "1952. 2", "한국 해안을 겨눈 구축함의 5인치 포 (다른 구축함)"))
sc(1, phl("nj_salvo", "1951", "9문 일제사격을 하는 전함 뉴저지"), date="1951. 5. 20", src=SRC["wiki"])
sc(1, BAY(US([127.64, 39.19], "뉴저지함", 0, size=1.6), clash([127.64, 39.19], 0.6, 0.7)), src=SRC["wiki"])
sc(1, W([{"kind": "cannon", "x": 0.25, "y": 0.62, "w": 260, "label": "해안포", "sub": "산속 굴"}, {"kind": "ship", "x": 0.72, "y": 0.55, "w": 560, "label": "군함", "sub": "바다 위에 훤히"}], bg="sea", title="누가 더 맞히기 쉬울까?"))
sc(1, WC(BAT("kalma", 0.1, "굴 속 대포"), BAT("kalmab", 0.3, "굴 속 대포"), radar("kalma", 0.4, 0.5, "red")))
sc(1, W([{"kind": "ship", "x": 0.6, "y": 0.55, "w": 600, "label": "군함"}], shots=[{"from": [0.1, 0.4], "to": [0.6, 0.55], "n": 3, "kind": "shell", "at": 0.2, "dur": 1.2}], bg="sea", title="드러난 표적"))
sc(1, BAY(US([127.6, 39.205], "드러난 배", 0), BAT("kalma", 0), dash_r([P["kalma"][:2], [127.6, 39.205]], 0.2)), stamp={"text": "표적", "on": "배였던", "x": 0.5, "y": 0.42})
sc(1, phl("rocketmen", "1951", "원산항에 로켓을 쏘는 미 해군 로켓 사수들"))
sc(1, AI("rocket_ships", title="로켓함의 일제 발사", sub="재연"), label=DRAMA, hook={"hud": [HUD("4,900발+", "로켓 · 이틀", "미 해군 기록 (다른 기록 약 7,700발)", on="사천구백", color=YEL)]}, src=[2, 3])
sc(1, BAY(*ISL(0), badge("kalma", "3주 동안 침묵", "#111", 0.3, -60)), src=SRC["field10"])
sc(1, stage([C("us_idle", 0.4, 500, at=0.05, face="smug", prop="cap", anim="tilt")], [pop("bubble", 0.68, 0.3, "좀 조용해지려나?", at=0.2)]))
sc(1, BAY(*ISL(0), BAT("hodo", 0.3), BAT("kalma", 0.5)), hudCta={"at": 0.1, "dur": 5})
next_act()

# ===== 제4막 톱날 전투 =====
sc(1, KOR(line(P38, 0, "#ff6a5a"), mark("kaesong", "blue", 0.2, "개성 휴전회담")), chapter={"num": "제4막", "title": "톱날 전투"}, date="1951. 7. 10", legend=LEG)
sc(1, BAY(BAT("hodo", 0.1), BAT("kalma", 0.2), BAT("inner", 0.3), *ISL(0)))
sc(1, BAY(plane([[127.9, 39.4], [127.45, 39.15]], 8, 3, 0.1), shock([P["wonsan"][:2]], 1.5, 0.7)), date="1951. 7. 5", hook={"hud": [HUD("247회", "하루 출격", "함재기", on="이백사십칠", color=YEL)]}, src=SRC["field12"])
sc(1, phl("f9f_wonsan", "1951. 6. 6", "원산 상공을 나는 해군 전투기"))
sc(1, BAY(*DD(3, 0.1, 6), BAT("wonsan", 0.2, "원산항")), date="1951. 7. 17", clock="16:37", src=SRC["field12"])
sc(1, BAY(*DD(3, 0, 6), FIRE3(0.1), dash_r([P["hodo"][:2], [127.6, 39.205]], 0.2), dash_r([P["kalma"][:2], [127.58, 39.195]], 0.3), dash_r([P["inner"][:2], [127.6, 39.205]], 0.4)), sfx=FAR(0.1))
sc(1, BAY(BAT("hodo", 0.1, "호도반도"), BAT("kalma", 0.3, "갈마반도 끝"), BAT("inner", 0.5, "만 안쪽 섬"), *DD(3, 0, 6)), src=SRC["field12"])
sc(1, BAY(*DD(3, 0, 6), BAT("kalmab", 0.3, "새 포대!"), shock([P["kalmab"][:2]], 0.4, 0.8)), src=SRC["field12"])
sc(1, AI("destroyer_splashes", title="사방에서 날아오는 포탄", sub="재연"), label=DRAMA)
sc(1, punch("둥근 톱 전투", "Battle of the Buzz Saw · 1951. 7. 17"), src=SRC["field12"])
sc(1, BAY(*DD(3, 0, 6), *[mark([127.57 + 0.012 * (i % 6), 39.19 + 0.008 * (i // 6)], "red", 0.03 * i) for i in range(18)]), hook={"hud": [HUD("500+", "물기둥", on="오백", color=RED)]}, src=SRC["field12"])
sc(1, BAY(*DD(3, 0, 6), badge([127.7, 39.17], "결과는?", "#111", 0.3, -40)))
sc(1, bars("둥근 톱 전투 결과", [{"label": "물기둥", "value": 500, "display": "500개+", "color": "red", "at": 0.1}, {"label": "다친 사람", "value": 1, "display": "1명 (반창고)", "color": "blue", "on": "한 명"}]), src=SRC["field12"])
sc(1, stage([C("us_shock", 0.4, 500, at=0.05, face="shock+sweat", prop="cap", anim="bounce")], [pop("bubble", 0.68, 0.3, "다들 살았어!", at=0.1), pop("ex", 0.6, 0.55, at=0.3)]))
sc(1, BAY(US([127.66, 39.195], "헬레나함", 0.1, 4), US([127.7, 39.19], "뉴저지함", 0.3, 4, size=1.5), shock([P["hodo"][:2], P["kalma"][:2]], 0.8, 0.9)), src=SRC["field12"])
sc(1, BAY(mark("hwangto", "blue", 0, "황토도"), badge("hwangto", "영국 해병 박격포", "#2e66d8", 0.3, 60)), date="1951. 8. 4", src=SRC["wiki"])
sc(1, BAY(US([127.6, 39.205], "울만함", 0), *[BAT([127.48 + 0.02 * i, 39.24 - 0.01 * (i % 3)], 0.1 * i, "포") for i in range(7)]), date="1951. 8. 20", src=SRC["wiki"])
sc(1, bars("울만함의 교전", [{"label": "부순 해안포", "value": 5, "display": "5문", "color": "blue", "at": 0.1}, {"label": "맞은 포탄", "value": 0, "display": "0발", "color": "red", "on": "한 발도"}]), src=SRC["wiki"])
sc(1, BAY(BAT("hodo", 0.1), BAT("kalma", 0.4), *DD(1, 0, 6, PATROL)))
sc(1, WC(BAT("kalmab", 0.1, "쏘고"), BAT("kalma", 0.5, "숨고"), LOCK("kalmab", 0.8, "다시 나타난 포대")))
sc(1, KOR(line(P38, 0, "#ff6a5a"), mark("kaesong", "blue", 0.1, "휴전회담"), mark("wonsan", "red", 0.3)))
sc(1, KOR(mark("kaesong", "blue", 0), blue_a([[129.0, 37.8], [127.7, 39.15]], 0.0), badge("wonsan", "상륙 계획 사실상 폐기", RED, 0.4, -50)), src=SRC["field10"])
sc(1, BAY(*ISL(0.1), LOCK("yodo", 0.4, "왜 계속?")))
sc(1, KOR(mark("kaesong", "blue", 0), badge([128.6, 38.9], "미 제7함대 사령관 마틴 제독", "#2e66d8", 0.3, -40)), src=SRC["field12"])
sc(1, BAY(*ISL(0)), clip=clip("마틴 제독의 결정 (요지)", "섬은 [[협상용으로]]\n잡아 둔다", at=0.2), src=SRC["field12"])
sc(1, KOR(mark("kaesong", "blue", 0, "협상 테이블"), mark("yodo", "blue", 0.3, "판돈 · 원산만 섬")))
sc(1, stage([C("us_salute", 0.4, 500, at=0.05, face="smug", prop="officer", anim="tilt")], [pop("bubble", 0.68, 0.3, "잠깐만 들고 있자", at=0.2)]))
sc(1, BAY(*ISL(0), badge([127.7, 39.17], "공간사의 한마디", "#111", 0.3, -40)), src=SRC["field12"])
sc(1, BAY(*ISL(0), *DD(1, 0, 6, PATROL)), clip=clip("미 해군 공간사 (요지)", "그 잠깐은\n[[아주 긴 잠깐]]이 되었다", at=0.1), src=SRC["field12"])
sc(1, YO(mark("yodo", "blue", 0), unit("yodo", "영국 제41 코만도", "blue", 0.3)), date="1951. 7", src=SRC["dc"])
sc(1, troops(15, side="uk", cols=10, title="영국 해병 제41 독립 코만도", labels=[{"x": 0.5, "y": 0.76, "text": "한때 약 300명", "on": "삼백", "color": "blue"}]), src=SRC["kinney"])
sc(1, YO(mark("yodo", "blue", 0), badge("yodo", "섬 방어 지휘 · 미 해병 장교", "#2e66d8", 0.3, -80)), src=SRC["field10"])
sc(1, {"type": "flaggrid", "title": "여도의 사람들", "items": [{"flag": "kr", "name": "한국 해병", "on": "한국 해병과"}, {"flag": "uk", "name": "영국 해병", "on": "영국 해병"}, {"flag": "us", "name": "미 해병", "on": "미 해병에"}, {"flag": "?", "name": "첩보 요원", "on": "첩보"}]})
sc(1, YO(mark("yodo", "blue", 0), badge("yodo", "북적이는 작은 섬", "#111", 0.3, -80)), date="1951. 8", src=SRC["field12"])
sc(1, BAY(SP([[127.5, 39.185], [127.523, 39.19]], None, 0.1, 3), clash("hwangto", 1.5, 0.7), mark("hwangto", "red", 2.0, "황토도 피습")), date="1951. 11. 28", src=SRC["field12"])
sc(1, BAY(*ISL(0), FIRE3(0.2)))
next_act()

# ===== 제5막 여도의 활주로 =====
sc(1, EA(*[line(r, 0.1, "#ffd400") for r in RAIL]), chapter={"num": "제5막", "title": "여도의 활주로"}, date="1952", legend=LEG)
sc(1, EA(*[line(r, 0, "#ffd400") for r in RAIL], plane([[128.6, 39.6], [127.5, 39.4]], 4, 3, 0.2)), src=SRC["field12"])
sc(1, phl("corsairs_flight", "1952 무렵", "편대 비행하는 코르세어 전투기들"))
sc(1, EA(mark("yodo", "blue", 0.1, "여도"), ring("yodo", 30, None, CYA, 0.3), badge("yodo", "적진 안쪽 약 120km의 피난처", "#2e66d8", 0.5, -60)), src=SRC["wright"])
sc(1, AI("crosses_hill", title="섬 언덕의 십자가 14개", sub="재연"), label=DRAMA, src=SRC["wright"])
sc(1, YO(mark("yodo", "blue", 0), badge("yodo", "비상 활주로가 있었다면", "#111", 0.3, -80)))
sc(1, YO(mark("yodo", "blue", 0), LOCK("yodo", 0.3, "비상 활주로를 만들자")), src=SRC["field12"])
sc(1, YO(K([[127.68, 39.22], [127.63, 39.23]], "미 해군 건설대", 0.1, 4)), date="1952. 6. 9", hook={"hud": [HUD("약 75명", "건설대", "장교 3·사병 75 (공간사)", on="칠십여", color=CYA)]}, src=SRC["field12"])
sc(1, YO(mark("yodo", "blue", 0), badge("yodo", "시비 · 미 해군 상륙 건설 제1대대", "#2e66d8", 0.3, -80)), src=SRC["wright"])
sc(1, AI("airstrip_build", title="능선을 깎아 만드는 활주로", date="1952. 6", sub="재연"), label=DRAMA)
sc(1, YO(mark("yodo", "blue", 0), BAT("hodo", 0.1), dash_r([P["hodo"][:2], P["yodo"][:2]], 0.3), shock([P["yodo"][:2]], 0.6, 0.9)), src=SRC["field12"])
sc(1, stage([C("us_shock", 0.62, 500, at=0.05, face="sweat", prop="helmet", flip=True, anim="shake")], [pop("bubble", 0.3, 0.3, "한 삽 뜨고 엎드려!", at=0.1)]))
sc(1, bars("공사 기간 (일)", [{"label": "계획", "value": 45, "display": "45일", "color": "dark", "at": 0.1}]), src=SRC["field12"])
sc(1, bars("공사 기간 (일)", [{"label": "계획", "value": 45, "display": "45일", "color": "dark", "at": 0}, {"label": "실제 · 공간사", "value": 16, "display": "16일", "color": "blue", "on": "십육"}, {"label": "실제 · 다른 기록", "value": 12, "display": "12일", "color": "blue", "on": "십이"}]), src=[5, 12])
sc(1, YO(line([[127.617, 39.228], [127.63, 39.238]], 0.1, YEL), badge("yodo", "활주로 약 730m", "#7a5a00", 0.4, -80)), src=SRC["ryodo"])
sc(1, AI("corsair_landing", title="여도 활주로에 내리는 코르세어", date="1952. 7", sub="재연"), label=DRAMA, hook={"hud": [HUD("8대", "7월 비상 착륙", on="여덟", color=YEL)]}, src=SRC["field12"])
sc(1, stage([C("us_salute", 0.62, 500, at=0.05, face="sparkle+sweat", prop="glasses", flip=True, anim="bounce")], [pop("bubble", 0.3, 0.3, "살았다 여도다!", at=0.1)]))
sc(1, phl("ho3s_rescue", "1951. 2", "조종사를 건져 올리는 구조 헬기"))
sc(1, phl("ho3s_stpaul", "1951", "포격 관측을 마치고 세인트폴함에 내리는 헬기"), hook={"hud": [HUD("31번", "총알구멍 난 채 귀환", "Kinney 1954", on="서른한", color=RED)]}, src=SRC["kinney"])
sc(1, bars("구조 헬기 부대 (원산)", [{"label": "총알구멍 귀환", "value": 31, "display": "31번", "color": "red", "at": 0.1}, {"label": "잃은 헬기", "value": 5, "display": "5대", "color": "dark", "on": "다섯 대"}]), src=SRC["kinney"])
sc(1, YO(mark("yodo", "blue", 0), ring("yodo", 2, "바다 위의 마지막 문", CYA, 0.2)))
sc(1, BAY(unit("wonsan", "맞은편 육지는?", "red", 0.2)))
sc(1, EA(unit("wonsan", "적군 약 8만 명", "red", 0.1, pulse=True), mark("yodo", "blue", 0)), date="1952 봄", hook={"hud": [HUD("약 8만 명", "원산 일대 적군", "미 해군 보고", on="팔만", color=RED)]}, src=SRC["field12"])
sc(1, doc("원산 방어 도상 훈련", ["가정 · 유엔군 원산 상륙", "규모 · 4개 사단"], stamp="押 收", org="북한군 노획 문서", note="재구성 · 미 해군 공간사 요약"), src=SRC["field12"])
sc(1, EA(*[blue_a([[128.4 + 0.1 * i, 39.1 + 0.08 * i], [127.6, 39.18 + 0.02 * i]], 0.1 + 0.15 * i, 1.1) for i in range(4)], badge("wonsan", "가정 · 4개 사단 상륙", RED, 0.8, -60)))
sc(1, stage([C("nk_point", 0.4, 500, at=0.05, face="angry", prop="nkcap", anim="shake")], [pop("bubble", 0.68, 0.3, "반드시 온다! 바다를 지켜라!", at=0.1)]))
sc(1, EA(unit("wonsan", "묶인 대군", "red", 0.1, pulse=True), mark("yodo", "blue", 0), dash_b([[128.6, 39.0], [127.7, 39.18]], 0.3)), stamp={"text": "오지 않을 상륙", "on": "오지 않을", "x": 0.5, "y": 0.42})
sc(1, BAY(*ISL(0), badge([127.7, 39.17], "유엔군이 들인 것은?", "#111", 0.3, -40)))
sc(1, BAY(*DD(2, 0, 6, PATROL), *[ship([127.66 + 0.02 * i, 39.21 + 0.004 * i], None, "blue", 0.2 * i, 2, color=KC, size=0.45) for i in range(4)]), src=SRC["field12"])
sc(1, phl("key", "1953", "교대 지휘관에게 넘겨주던 '원산 열쇠'"), clip=clip("현장 지휘관의 별명", "[[원산 시장]]\n+ 금빛 열쇠", on="원산 시장", recreated=False), src=SRC["field12"])
sc(1, BAY(*DD(2, 0, 6, PATROL), badge([127.7, 39.17], "바다는 유엔군 차지", "#2e66d8", 0.3, -40)))
sc(1, BAY(*DD(1, 0, 6, PATROL), FIRE3(0.3)))
sc(1, BAY(US([127.66, 39.19], "바턴함", 0), clash([127.66, 39.19], 0.5, 0.7)), date="1952. 9. 15", src=SRC["wiki"])
sc(1, BAY(US([127.6, 39.2], None, 0), **NIGHT), date="1952. 10")
sc(1, BAY(US([127.58, 39.2], "루이스함", 0), clash([127.58, 39.2], 0.6, 0.7), dash_r([P["kalma"][:2], [127.58, 39.2]], 0.3)), date="1952. 10. 21", src=SRC["wiki"])
sc(1, AI("smoke_horizon", title="루이스함의 비극", sub="재연"), label=DRAMA, src=SRC["wiki"])
sc(1, AI("sea_flowers", kb="out", title="돌아오지 못한 수병들", sub="재연"), label=DRAMA)
next_act()

# ===== 제6막 가장 뜨거운 봄 =====
sc(1, KOR(line(MDL, 0.1, "#ff6a5a"), mark("panmun", "blue", 0.3, "판문점")), chapter={"num": "제6막", "title": "가장 뜨거운 봄"}, date="1953", legend=LEG)
sc(1, BAY(*ISL(0), FIRE3(0.2)), sfx=FAR(0.1))
sc(1, BAY(*ISL(0), *[dash_r([P[b][:2], P[t][:2]], 0.1 + 0.1 * i) for i, (b, t) in enumerate([("hodo", "yodo"), ("kalma", "daedo"), ("inner", "sindo"), ("kalmab", "hwangto")])]), date="1953. 1. 2", src=SRC["wiki"])
sc(1, bars("포탄이 노린 곳 (1953. 1~)", [{"label": "섬", "value": 90, "display": "약 90%", "color": "red", "at": 0.1}, {"label": "배", "value": 10, "display": "약 10%", "color": "blue", "at": 0.4}]), src=SRC["wiki"])
sc(1, BAY(*ISL(0), shock([P["yodo"][:2], P["sindo"][:2], P["daedo"][:2]], 0.1, 0.7)), date="1953. 3", hook={"hud": [HUD("523발", "3월 · 섬에 떨어진 포탄", on="오백이십삼", color=RED)]}, src=SRC["field12"])
sc(1, bars("섬과 배를 노린 포탄 (1953)", [{"label": "3월 · 섬", "value": 523, "display": "523발", "color": "red", "at": 0.1}, {"label": "4월 · 섬", "value": 1046, "display": "약 2배", "color": "red", "on": "두 배"}, {"label": "4월 · 배", "value": 553, "display": "553발", "color": "dark", "on": "오백오십삼"}]), src=SRC["field12"])
sc(1, phl("bremerton_fire", "1953", "북한 해안포의 물기둥 속 순양함 브레머턴"), date="1953. 4", src=SRC["wiki"])
sc(1, BAY(*[mark([127.65 + 0.03 * (i % 5), 39.18 + 0.02 * (i // 5)], "red", 0.06 * i) for i in range(10)]))
sc(1, bars("발견된 기뢰 (1953)", [{"label": "3월", "value": 14, "display": "14개", "color": "dark", "at": 0.1}, {"label": "4월", "value": 31, "display": "31개", "color": "red", "on": "서른한"}]), src=SRC["field12"])
sc(1, AI("minefield_sweep", kb="out", title="물에 떠 흘러오는 기뢰", sub="재연"), label=DRAMA)
sc(1, BAY(*DD(2, 0, 6, PATROL), *[mark([127.7 - 0.02 * i, 39.215 - 0.004 * i], "red", 0.2 * i) for i in range(5)]))
sc(1, BAY(*DD(2, 0, 6, PATROL), FIRE3(0.1)), hook={"hud": [HUD("7척", "3~5월 피격", "구축함 5 · 순양함 2", on="다섯 척", color=RED)]}, src=SRC["field12"])
sc(1, BAY(US([127.64, 39.19], "로스앤젤레스함", 0, size=1.5), clash([127.64, 39.19], 0.4, 0.7)), src=SRC["wiki"])
sc(1, BAY(mark("daedo", "blue", 0, "대도"), shock([P["daedo"][:2]], 0.2, 0.8)), date="1953. 4. 23", src=SRC["kinney"])
sc(1, BAY(*ISL(0), badge([127.55, 39.2], "섬 위의 해병들은?", "#111", 0.3, -40)))
sc(1, stage([C("kr_idle", 0.4, 500, at=0.05, face="angry+sweat", prop="helmet", anim="shake")], [pop("bubble", 0.68, 0.3, "곧 끝난다면서 왜 지금!", at=0.1)]))
sc(1, KOR(line(MDL, 0, "#ff6a5a"), mark("wonsan", "red", 0.2), badge("wonsan", "정전 앞 마지막 압박?", RED, 0.4, -50)))
sc(1, BAY(US([127.66, 39.205], "세인트폴함", 0), blue_a([[127.66, 39.215], [127.605, 39.262]], 0.3), LOCK("hodo", 0.6, "호도반도 상륙?")), src=SRC["field12"])
sc(1, BAY(LOCK("hodo", 0.0, "호도반도 상륙?")), stamp={"text": "불승인", "on": "받아들여지지", "x": 0.5, "y": 0.42}, src=SRC["field12"])
sc(1, phl("missouri_1953", "1953. 2. 7", "원산 해안 가까이 다가가 포격하는 전함 미주리"), date="1953. 5. 27")
sc(1, BAY(*DD(3, 0, 6, PATROL), *[mark([127.6 + 0.012 * (i % 6), 39.195 + 0.008 * (i // 6)], "red", 0.03 * i) for i in range(18)]), date="1953. 7. 7", hook={"hud": [HUD("300발+", "배 주변 포탄", on="삼백", color=RED)]}, src=SRC["wiki"])
sc(1, bars("1953. 7. 7", [{"label": "북한군 포탄", "value": 300, "display": "300발+", "color": "red", "at": 0.1}, {"label": "미 해군 응사", "value": 880, "display": "880발", "color": "blue", "on": "팔백팔십"}]), src=SRC["wiki"])
sc(1, phl("hwangto_splash", "1953. 6. 17", "원산 해안포와 교전하는 맨체스터함 · 오른쪽 작은 섬이 황토도"))
sc(1, KOR(line(MDL, 0.1, "#ff6a5a"), mark("panmun", "blue", 0.2, "판문점")), date="1953. 7. 27")
sc(1, phl("armistice", "1953. 7. 27", "판문점 정전협정 서명"), clock="10:00")
sc(1, TL([{"date": "10:00", "text": "서명", "at": 0.1}, {"date": "22:00", "text": "효력", "on": "열두 시간"}], "1953. 7. 27"))
sc(1, BAY(US([127.62, 39.19], "세인트폴함", 0), shock([P["kalma"][:2]], 0.4, 0.9), **NIGHT), clock="21:59", src=SRC["stp"])
sc(1, phl("stpaul_last", "1953. 7. 27", "정전 직전 원산 부근의 세인트폴함"))
sc(1, BAY(*ISL(0), US([127.62, 39.19], None, 0)), date="1953. 7. 28", clock="아침", sfx=WATER(0))
sc(1, phl("manchester_after", "1953", "포격을 마치고 원산을 떠나는 순양함 갑판"), src=SRC["kinney"])
sc(1, stage([C("us_idle", 0.62, 500, at=0.05, face="worried", prop="cap", flip=True, anim="tilt")], [pop("bubble", 0.3, 0.3, "진짜 끝난 건가?", at=0.2)]))
sc(1, BAY(*ISL(0), badge([127.7, 39.17], "또 하나의 결말", "#111", 0.3, -40)))
sc(1, doc("정전협정 (요지)", ["서해 5개 섬 · 유엔군 관할 유지", "그 밖의 북쪽 섬 · 유엔군 철수"], stamp="停 戰", org="1953. 7. 27", note="재구성 · 내용 요약"))
sc(1, BAY(unit("yodo", "여도", "blue", 0.1), unit("sindo", "신도", "blue", 0.3), badge("yodo", "861일 지킨 섬", "#2e66d8", 0.5, -60)))
sc(1, AI("evac_island", title="지켜 낸 섬을 떠나는 해병들", date="1953. 8", sub="재연"), label=DRAMA)
sc(1, YO(K(EVAC, "철수", 0.1, 6), mark("yodo", "red", 1.5)), date="1953. 8. 1", clock="저녁", src=SRC["ryodo"])
next_act()

# ===== 제7막 팔백육십일 일의 답 =====
SOMBER = None
sc(1, BAY(*ISL(0)), chapter={"num": "제7막", "title": "861일의 답"}, legend=LEG)
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, R4(1, "섬이라는"))
sc(1, BAY(*ISL(0.1), line([[127.62, 39.17], [127.62, 39.25]], 0.5, YEL)))
sc(1, BAY(*ISL(0), *DD(2, 0, 6, PATROL), **NIGHT))
sc(1, R4(2, "바다를 쥔"))
sc(1, BAY(*[ship(p, None, "blue", 0.2 * i, 5, color=KC, size=0.5) for i, p in enumerate([SWEEP, [[x, y - 0.01] for x, y in SWEEP]])], *DD(2, 1.0, 5)))
sc(1, phl("wisconsin", "1951~52", "16인치 포를 쏘는 전함 위스콘신"))
sc(1, R4(3, "그림자"))
sc(1, EA(*[blue_a([[128.4 + 0.1 * i, 39.1 + 0.08 * i], [127.6, 39.18 + 0.02 * i]], 0.1 * i, 1.1) for i in range(4)], unit("wonsan", "대비해야 했던 적", "red", 0.5)))
sc(1, troops(40, side="nk", cols=10, title="원산 일대에 묶인 적", labels=[{"x": 0.5, "y": 0.76, "text": "3만 ~ 8만 명 (기록마다)", "on": "삼만에서", "color": "red"}]), src=SRC["us"])
sc(1, punch("숫자로 놓고 보면"))
sc(1, troops(10, side="kr", cols=10, title="섬 위의 해병", labels=[{"x": 0.5, "y": 0.76, "text": "많아야 대대 하나", "on": "대대 하나", "color": "blue"}]), src=SRC["ryodo"])
sc(1, cmp("섬 위의 해병", "대대 하나", "맞은편의 적", "사단 여럿"), src=SRC["us"])
sc(1, R4(4, "섬을 지킨"))
sc(1, phl("o_kmc_pusan", "1950. 9. 12", "수송선을 기다리는 한국 해병대"), src=SRC["kmc"])
sc(1, flat([128.3, 39.7], 6, pins=[fpin([127.624, 39.233], "여도", flag="kr", at=0.1), fpin([129.38, 40.7], "양도", flag="kr", at=0.5)], title="해병 제8대대 · 1952. 1~"), date="1952. 1. 15", src=SRC["aks"])
sc(1, {"type": "flaggrid", "title": "함께한 사람들", "items": [{"flag": "uk", "name": "영국 코만도", "on": "영국 코만도와"}, {"flag": "us", "name": "미 해군 건설대", "on": "건설대"}, {"flag": "us", "name": "헬기 조종사", "on": "헬기"}]})
sc(1, punch("원산은 정말 마비됐을까?"))
sc(1, BAY(*ISL(0), badge("wonsan", "절반만 맞는 이야기", "#111", 0.3, -70)))
sc(1, EA(*[line(r, 0.1, "#ffd400") for r in RAIL], mark("yodo", "blue", 0), badge("wonsan", "철도·도로는 움직였다", RED, 0.5, -60)), src=SRC["field10"])
sc(1, phl("rail_ruins", "1951~52", "폭격으로 끊긴 북한 철도 · 그래도 밤마다 고쳐졌다"), hook={"hud": [HUD("밤마다 500대", "원산을 지나는 트럭 (추정)", "1951 봄", on="오백", color=RED)]}, src=SRC["field10"])
sc(1, BAY(*ISL(0), *DD(1, 0, 6, PATROL)), clip=clip("미 해군 공간사 (요지)", "처음부터 하지 말았어야\n했다는 [[회의론]]", at=0.1), src=SRC["field12"])
sc(1, BAY(*ISL(0)), clip=clip("미 해군 공간사 (요지)", "그만두면\n[[패배처럼 보인다]]", at=0.1), src=SRC["field12"])
sc(1, AI("memoir_book", title="한 구축함 함장의 기록", sub="재연"), label=DRAMA, src=SRC["kinney"])
sc(1, black(" "), clip=clip("킨니 중령 · 1954 (요지)", "우리는 [[무엇을]]\n얻고 있는가", at=0.1, recreated=False), src=SRC["kinney"])
sc(1, EA(unit("wonsan", "묶인 수만 명", "red", 0.1, pulse=True), mark("yodo", "blue", 0)))
sc(1, KOR(line(MDL, 0, "#ff6a5a"), unit("wonsan", "묶인 병력", "red", 0.1), dash_r([[127.45, 39.1], [127.5, 38.45]], 0.3), badge([127.5, 38.6], "전선으로 못 간 병력", RED, 0.6, -40)))
SOMBER = nid()
sc(1, EA(unit("wonsan", "적의 힘", "red", 0), mark("yodo", "blue", 0), ring("yodo", 25, "스펀지", CYA, 0.2)), stamp={"text": "스펀지", "on": "스펀지였던", "x": 0.5, "y": 0.42})
sc(1, AI("island_trench", title="섬 위의 해병들", sub="재연"), label=DRAMA)
sc(1, KOR(line(MDL, 0.1, "#ff6a5a"), mark("yodo", "red", 0.4, "오늘의 여도 · 휴전선 북쪽")))
sc(1, AI("crosses_hill", title="이름 없는 십자가들", sub="재연"), label=DRAMA)
sc(1, phl("wonsan_ruins", "1952", "1년 넘는 포격 뒤의 원산 시가"))
sc(1, KOR(line(MDL, 0, "#ff6a5a"), mark("seoul", "blue", 0.2, "서울")), date="1968. 1", src=[])
sc(1, black(" ", "다음 편 · 1·21 사태 31명"))
sc(1, {"type": "endcard", "title": "861일 동안 섬을 지킨\n사람들을 기억하며", "q": pin("manchester_after")}, tail=1.0)
assert CUR["i"] == len(ACTS[7]), (CUR, len(ACTS[7]))

# ===== 재연 일러스트 =====
# 다른 편 실사풍 그림 재사용 (파일·서명 복사) — 볼 캐릭터 그림은 쓰지 않음
REUSE = {"gunfire_night": "hungnam", "rocket_ships": "hungnam", "sea_flowers": "ep39-koreastrait", "smoke_horizon": "ep39-koreastrait",
         "memoir_book": "ep41-palmido"}
TAIL = (", cinematic photorealistic reenactment, Korean War 1951 to 1953 east coast of North Korea, muted desaturated film color, 35mm documentary still, film grain, "
        "faces not identifiable, absolutely no flags, no banners, no text, no letters, no numbers, no signs, no hull numbers, no insignia, no stars, no modern buildings, no modern boats.")
KMC = "clearly East Asian Korean young men as South Korean marines in 1951 olive drab US-style field jackets and M1 steel helmets, absolutely no collar tabs, no patches, no red, no stars"
NEW = {
    "island_trench": f"A narrow rocky trench with sandbags on the ridge of a small island in winter 1951, {KMC} crouching and watching across a grey bay toward a dark mountainous coastline where thin smoke rises, wide shot from behind",
    "island_snow_marines": f"February 1951, {KMC} gathered around a small campfire on a snow-covered rocky beach of a small island, grey calm sea, snowy pine trees, distant mountains, quiet cold morning",
    "minefield_sweep": "October 1950, a line of small wooden grey minesweepers sweeping a calm grey bay surrounded by mountains, a black spiked round naval contact mine floating cut loose at the water surface in the foreground, a tall white water column explosion in the distance",
    "shore_battery": "A hidden coastal artillery gun inside a dark cave mouth on a steep rocky mountainside overlooking a wide bay with small islands, camouflage branches, a puff of white muzzle smoke, no people visible, dusk light",
    "destroyer_splashes": "July 1951, a grey 1945 American destroyer steaming fast through a mountainous bay, many tall white water columns from enemy shells splashing all around it, smoke from its own forward guns firing toward the shore, wide shot",
    "airstrip_build": "June 1952, construction of a narrow dirt airstrip along the saddle between two low hills of a small rocky island, two yellow bulldozers and workers in olive fatigues and helmets, a white shell splash on the sea in the distance, mountains across the water",
    "corsair_landing": "July 1952, a dark blue single-engine 1950 propeller fighter plane with gull wings landing on a short dusty dirt airstrip on a small rocky island, dust trailing, a few small figures watching beside the strip, sea and mountains behind, plain unmarked plane",
    "crosses_hill": "Fourteen plain white wooden crosses on a windswept grassy hillside of a small island above a grey sea, overcast sky, distant mountains across the water, quiet and sad, no people",
    "anchor_chain": "Close-up of a heavy iron anchor chain running out through the hawse pipe on the steel forecastle deck of a 1945 destroyer, a young sailor's hands with a cutting tool, sparks, a shell splash rising beside the ship, tense",
    "cork_bay": "Aerial view of a horseshoe-shaped bay with a harbor town at the far inner corner and several small rocky islands lying across the bay entrance like a stopper, grey warships waiting outside, mountains around, clear morning",
    "evac_island": "August 1953 at dusk, a small grey landing craft pulling away from the beach of a small rocky island carrying tired soldiers sitting with their gear, the island and its low hills behind in soft evening light, calm sea",
}
NEW = {k: v + TAIL for k, v in NEW.items() if not k.startswith("_")}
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

# 출처: 숫자가 들어간 문장에 src가 없으면 기본 [2, 12] (미 해군 공간사 10·12장 — research.md)
for s in S:
    if not s.get("src") and any(ch.isdigit() for l in s["lines"] for ch in (l if isinstance(l, str) else l["t"])):
        s["src"] = [2, 12]
    if s.get("src") == []:
        s.pop("src")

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
board = {"title": "원산만 861일 해상 봉쇄", "subtitle": "상륙 한 번 없이 닫힌 바다 · 1951~1953", "style": 2, "tts_mode": "act", "sfx_policy": "doc", "bgm_rel_db": -24, "sub_max": 28, "sync_limit": 0.5,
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
CARDS = {"text", "black", "punch", "checklist", "reasons", "bars", "compare", "versus", "factors", "gauges", "weekbar", "hanja", "timeline", "document", "flaggrid"}
tot = sum(w.values())
print("scenes", len(S), "chars", sum(len(say(l)) for s in S for l in s["lines"]), "mid", MID, "chap", [sid(i) for i in chap], "ai", len(AIMG), "new", len(NEW), "pins", len(PINS))
print("types", dict(cnt))
print(f"추정 비율: 지도 {w['map'] / tot:.0%} · 카드 {sum(v for k, v in w.items() if k in CARDS) / tot:.0%} · stage {w['stage'] / tot:.0%}")
