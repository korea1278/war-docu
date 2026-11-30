# EP38 백석산 전투(1951) 스토리보드 생성기 — 첫 생성용(기록). 나레이션은 script.md 문장을 순서대로 그대로 가져온다.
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
    ("천구백오십일년 시월 일일", "1951년 10월 1일"), ("천구백오십일년 칠월 십일", "1951년 7월 10일"), ("천구백오십일년 구월 십삼일", "1951년 9월 13일"),
    ("천구백오십일년 이월", "1951년 2월"), ("천구백오십일년", "1951년"), ("이천십팔년 오월", "2018년 5월"), ("이천이십삼년", "2023년"),
    ("시월 십일일", "10월 11일"), ("시월 이십오일", "10월 25일"), ("시월 이십팔일", "10월 28일"), ("시월 십오일", "10월 15일"), ("시월 십일", "10월 10일"),
    ("시월 일일", "10월 1일"), ("시월 육일", "10월 6일"), ("시월 구일", "10월 9일"),
    ("구월 이십사일", "9월 24일"), ("구월 이십오일", "9월 25일"), ("구월 이십육일", "9월 26일"), ("구월 이십칠일", "9월 27일"), ("구월 이십팔일", "9월 28일"),
    ("구월 삼십일", "9월 30일"), ("구월 십육일", "9월 16일"), ("구월 십팔일", "9월 18일"), ("구월 이일", "9월 2일"),
    ("팔월 이십육일", "8월 26일"), ("팔월 중순", "8월 중순"), ("팔월 말", "8월 말"),
    ("천백사십이 미터", "1,142m"), ("천백사십이고지", "1142고지"), ("천 미터", "1,000m"), ("약 이십 킬로미터", "약 20km"), ("약 십일 킬로미터", "약 11km"),
    ("팔백팔십삼고지", "883고지"), ("구백일고지", "901고지"), ("오백오십사고지", "554고지"), ("칠백사십삼고지", "743고지"), ("팔백구십이고지", "892고지"),
    ("팔백구십사고지", "894고지"), ("육백구십육고지", "696고지"), ("천육십 능선", "1060능선"), ("천오십고지", "1050고지"), ("천백삼십고지", "1130고지"), ("구부 능선", "9부 능선"),
    ("이십구번 도로", "29번 도로"), ("삼십일번 국도", "31번 국도"), ("삼팔선", "38선"),
    ("미 제구십육야전포병대대", "미 제96야전포병대대"), ("미 제십군단장", "미 제10군단장"), ("미 제십군단", "미 제10군단"), ("미 제이사단", "미 제2사단"),
    ("제팔사단", "제8사단"), ("제칠사단", "제7사단"), ("제오군단", "제5군단"), ("제십이사단", "제12사단"), ("제삼십이사단", "제32사단"), ("제육십팔군", "제68군"),
    ("제십연대", "제10연대"), ("제팔연대", "제8연대"), ("제오연대", "제5연대"), ("제삼연대", "제3연대"),
    ("제일대대", "제1대대"), ("제이대대", "제2대대"), ("제삼대대", "제3대대"), ("제이중대", "제2중대"), ("제삼중대", "제3중대"),
    ("오전 여섯 시", "오전 6시"), ("오전 아홉 시", "오전 9시"), ("세 시간", "3시간"), ("육십칠 년", "67년"), ("일 년", "1년"),
    ("스물두 살", "22살"), ("열아홉 살", "19살"), ("일흔한 살", "71살"), ("열아홉 명", "19명"), ("오백 구", "500구"),
    ("천사백육십 명", "1,460명"), ("포로 백일 명", "포로 101명"), ("이백사십사 명", "244명"), ("천백육십오 명", "1,165명"), ("실종 십사 명", "실종 14명"),
    ("육백삼십 명", "630명"), ("천사백 명", "1,400명"), ("삼천칠백 명", "3,700명"),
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



# 좌표는 개략 (백석산 두 봉우리·어은산·554·883·894·1060·1050·1130고지 등은 기록과 현재 지형 기준 근사 — EP12 heartbreak 1142고지 좌표 참고)
P = {
    "seoul": [126.978, 37.566, "서울"], "kaesong": [126.555, 37.97, "개성"], "panmun": [126.677, 37.956, "판문점"], "yanggu": [127.99, 38.106, "양구"],
    "hoengsong": [127.985, 37.49, "횡성"], "inje": [128.17, 38.07, "인제"],
    "baekseok": [127.953, 38.305, "백석산 1,142m"], "peakL": [127.946, 38.306, "왼쪽 봉우리"], "peakR": [127.959, 38.304, "오른쪽 봉우리"],
    "eoeun": [127.925, 38.345, "어은산"], "mundung": [128.004, 38.334, "문등리"], "heartbreak": [128.022, 38.3, "단장의 능선"],
    "bloody": [128.031, 38.254, "피의 능선"], "dosol": [128.1, 38.238, "도솔산"], "punchbowl": [128.14, 38.285, "펀치볼"],
    "h554": [127.998, 38.243, "554고지"], "h901": [127.975, 38.255, "901고지"], "h883": [127.958, 38.272, "883고지"],
    "h743": [127.928, 38.268, "743고지"], "h892": [127.94, 38.262, "892고지"], "h894": [127.966, 38.289, "894고지"], "h696": [127.943, 38.285, "696고지"],
    "r1060": [127.968, 38.298, "1060능선"], "h1050": [127.94, 38.322, "1050고지"], "h1130": [127.93, 38.334, "1130고지"],
    "songhyeon": [127.955, 38.235, "송현리 전적비"], "valley": [128.0, 38.3, "문등리 계곡"], "kansas": [127.95, 38.2, "캔자스선 남쪽"],
    "usx": [128.05, 38.14, "미 제10군단"], "rok7": [127.95, 38.255, "국군 제7사단"], "us2": [128.035, 38.235, "미 제2사단"], "usmc": [128.2, 38.25, "해병대"],
    "nk5": [127.96, 38.36, "북한군 제5군단"], "parallel": [127.5, 38.0, "38선"],
}
V = {
    "korea": {"center": [127.6, 37.9], "span": 4.4}, "east": {"center": [128.03, 38.2], "span": 0.9}, "sector": {"center": [127.99, 38.285], "span": 0.3},
    "south": {"center": [127.962, 38.27], "span": 0.2}, "baek": {"center": [127.952, 38.298], "span": 0.14}, "summit": {"center": [127.952, 38.305], "span": 0.1},
    "north": {"center": [127.94, 38.322], "span": 0.15}, "hoeng": {"center": [127.95, 37.62], "span": 1.2},
}
FRONT51 = [[126.65, 37.75], [126.95, 37.95], [127.3, 38.2], [127.7, 38.3], [127.95, 38.27], [128.2, 38.3], [128.45, 38.45], [128.6, 38.62]]
P38 = [[125.9, 38.0], [126.6, 38.0], [127.4, 38.0], [128.2, 38.0], [128.65, 38.0]]
R29 = [[127.99, 38.106], [127.985, 38.16], [127.995, 38.21], [128.0, 38.25], [128.004, 38.3], [128.004, 38.334]]
CHAIN = [[128.1, 38.238], [128.031, 38.254], [128.022, 38.3], [127.953, 38.305]]
HB_A1 = [[128.03, 38.262], [128.024, 38.292]]
HB_A2 = [[128.048, 38.268], [128.03, 38.296]]
FLANK = [[127.958, 38.304], [128.016, 38.3]]
VALLEY = [[128.0, 38.27], [128.002, 38.3], [128.004, 38.334]]
A554 = [[127.99, 38.215], [127.997, 38.24]]
A883 = [[127.955, 38.245], [127.958, 38.268]]
A743 = [[127.92, 38.248], [127.927, 38.265]]
A892 = [[127.935, 38.243], [127.939, 38.259]]
A696 = [[127.94, 38.268], [127.943, 38.282]]
A894 = [[127.966, 38.272], [127.966, 38.286]]
A_L = [[127.944, 38.288], [127.946, 38.303]]
A_R = [[127.966, 38.29], [127.96, 38.302]]
NK_C1 = [[127.95, 38.33], [127.947, 38.309]]
B1 = [[127.936, 38.282], [127.945, 38.303]]
B2 = [[127.972, 38.284], [127.96, 38.301]]
RECON = [[127.985, 38.29], [127.968, 38.303]]
NK_C2 = [[127.957, 38.328], [127.959, 38.307]]
R7_OUT = [[127.95, 38.27], [127.95, 38.21]]
R8_IN = [[127.962, 38.21], [127.955, 38.27]]
CN68 = [[127.93, 38.4], [127.932, 38.35]]
NK_BACK = [[127.95, 38.34], [127.95, 38.4]]
A1050 = [[127.942, 38.307], [127.94, 38.32]]
A1130 = [[127.935, 38.322], [127.931, 38.332]]
HOENG_CN = [[127.88, 37.78], [127.97, 37.56]]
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
QUESTION = "온 전선이 내려다보이는 바위산\n국군은 어떻게 되찾았나"
RED = "#c9242c"
YEL = "#ffd400"  # 29번 도로 · 싸움터를 잇는 선
WHT = "#ffffff"
CYA = "#4fa3ff"
LEG = [{"icon": "kr", "text": "국군"}, {"icon": "us", "text": "미군"}, {"icon": "nk", "text": "북한군"}, {"icon": "cn", "text": "중공군"}]
LEG_B = [{"icon": "kr", "text": "국군 제7·8사단"}, {"icon": "nk", "text": "북한군"}, {"icon": "route", "text": "공격로"}]


def M(view, *items, tilt=22, **kw):
    return m(view, view, list(items), tilt=tilt, **kw)


KR = lambda *items, tilt=10, **kw: M("korea", *items, tilt=tilt, **kw)
EA = lambda *items, tilt=14, **kw: M("east", *items, tilt=tilt, **kw)
SE = lambda *items, tilt=22, **kw: M("sector", *items, tilt=tilt, **kw)
SO = lambda *items, tilt=26, **kw: M("south", *items, tilt=tilt, **kw)
BK = lambda *items, tilt=30, **kw: M("baek", *items, tilt=tilt, **kw)
SU = lambda *items, tilt=34, **kw: M("summit", *items, tilt=tilt, **kw)
NO = lambda *items, tilt=26, **kw: M("north", *items, tilt=tilt, **kw)
HS = lambda *items, tilt=12, **kw: M("hoeng", *items, tilt=tilt, **kw)
PK = lambda at=0: [mark("peakL", "red", at), mark("peakR", "red", at)]
PK_L = lambda at=0: [mark("peakL", "blue", at), mark("peakR", "red", at)]
PK_B = lambda at=0: [mark("peakL", "blue", at), mark("peakR", "blue", at)]
CH = lambda at=0: line(CHAIN, at, YEL)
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





def RS(n_on, on=None):
    """이유 카드 4가지 — n_on번째(1~4)를 on 단어에 띄우고 그 앞은 이미 표시"""
    names = ["바통 터치", "양쪽 동시 공격", "안개와 전투기", "옆 산과의 맞물림"]
    items = []
    for i, nm in enumerate(names, 1):
        if i < n_on:
            items.append({"text": nm, "at": 0})
        elif i == n_on:
            items.append({"text": nm, "on": on})
        else:
            items.append({"text": nm, "later": True})
    return reasons("백석산을 되찾은 4가지", items)


SRC = {"ency": [1], "much": [2], "mpva": [3], "seoul": [4], "news": [5], "rfa": [6], "wiki": [7], "hoeng": [8], "tws": [9], "namu": [10], "kw": [11],
       "ency_namu": [1, 10], "much_mpva": [2, 3], "ency_mpva": [1, 3]}

# ===== 콜드 오프닝 =====
sc(1, BK(*PK(0.2), LOCK("baekseok", 0.3, "백석산")), date="1951. 10. 1", clock="새벽", legend=LEG_B, src=SRC["ency"],
   hook={"hud": [HUD("1951. 10. 1", "강원도 양구 북쪽", "새벽", count=False)]})
sc(1, AI("fog_climb", title="안개 속의 바위산", date="1951. 10. 1"), label=DRAMA, hook={"hud": [HUD("1,142m", "백석산 해발", on="천백사십이")]}, src=SRC["ency"], sfx=WIND(0))
sc(1, SU(*PK(0), blue_a(B1, 0.2)), src=SRC["namu"])
sc(1, SU(*PK(0), unit([127.94, 38.292], "제8사단 제10연대 제1대대", "blue", 0.1, True)), src=SRC["namu"])
sc(1, AI("bunker_crest", title="정상의 북한군 진지", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0), blue_a(B1, 0), dash_b([[127.945, 38.302], [127.94, 38.293]], 0.3)), date="1951. 9. 30", src=SRC["namu"])
sc(1, SU(*PK(0), ring("peakL", 0.35, "수류탄이 닿지 않는 거리", RED, 0.3)), src=SRC["namu"])
sc(1, SU(mark("peakL", "blue", 0.1), mark("peakR", "red", 0), dash_r(NK_C1, 0.4)), date="1951. 9. 25", src=SRC["ency"])
sc(1, AI("dusk_rocks", title="바위 뒤의 병사들", sub="재연"), label=DRAMA)
sc(1, AI("summit_charge", title="정상을 향해", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0), clash("peakL", 0.2)), hook={"hud": [HUD("약 3시간", "정상 혈전", "10. 1 오전", on="세 시간")]}, src=SRC["namu"])
sc(1, SU(*PK(0), plane([[127.85, 38.25], [127.946, 38.306], [128.05, 38.36]], 4, 3.0, 0.1)), sfx=SW(0.1))
sc(1, AI("jet_strike", title="정상에 쏟아진 폭탄", sub="재연"), label=DRAMA, src=SRC["ency"])
sc(1, SU(mark("peakL", "blue", 0.3), mark("peakR", "red", 0), blue_a(B1, 0.1, 1.2)))
sc(1, BK(*PK(0), LOCK("baekseok", 0.2, "백석산 1,142m")), stamp={"text": "白石山", "on": "백석산", "x": 0.5, "y": 0.4})
sc(1, punch("흰 돌의 산"))
sc(1, phl("kaesong", "1951", "개성 휴전회담장의 기자들"))
sc(1, KR(line(FRONT51, 0.1, "#ff6a5a"), mark("kaesong", "blue", 0.3), LOCK("kaesong", 0.4, "개성 · 휴전회담")), date="1951. 7. 10~", src=SRC["rfa"])
sc(1, phl("napalm_673", "1951. 9", "양구 동쪽 고지에 떨어진 네이팜"))
sc(1, black("“회담장의 말싸움 때문에\n의미 없이 피만 흘린 싸움”"), hook={"neg": {"text": "의미 없는 고지전", "at": 0.2, "xOn": "싸움이었다고요"}})
sc(1, SE(CH(0), *PK(0), mark("heartbreak", "red", 0.2), dash_r(FLANK, 0.4)), src=SRC["wiki"])
sc(1, SE(CH(0), *PK(0), mark("heartbreak", "red", 0), dash_r(FLANK, 0), LOCK("heartbreak", 0.2, "단장의 능선 · 보름 넘게 막힌 미군")), src=SRC["wiki"])
sc(1, black(" "))
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, AI("excavation", title="육십칠 년 뒤 정상의 흙 속", sub="재연"), label=DRAMA, src=SRC["seoul"])
sc(1, {"type": "titlecard", "title": "백석산 전투", "sub": "흰 돌의 산 · 1951", "at": 0, "q": pin("rok_soyang")}, flash=True)
next_act()

# ===== 제1막 말싸움과 피싸움 =====
sc(1, KR(mark("kaesong", "blue", 0.2), LOCK("kaesong", 0.3, "개성")), chapter={"num": "제1막", "title": "말싸움과 피싸움"}, date="1951. 7. 10", legend=LEG, src=SRC["rfa"])
sc(1, KR(line(FRONT51, 0.1, "#ff6a5a")), hook={"hud": [HUD("1년", "개전 뒤", "1950. 6. 25 → 1951. 7", count=False, on="일 년")]})
sc(1, KR(line(FRONT51, 0, "#ff6a5a"), mark("kaesong", "blue", 0), badge("kaesong", "유엔군 · 공산군 대표", "#111", 0.3, -60)), src=SRC["rfa"])
sc(1, punch("휴전회담"))
sc(1, KR(line(FRONT51, 0, "#ff6a5a"), line(P38, 0.3, WHT)), src=SRC["rfa"])
sc(1, KR(line(FRONT51, 0.1, YEL), badge([127.7, 38.3], "유엔군 · 지금의 전선", "#111", 0.4, -70)), src=SRC["rfa"])
sc(1, KR(line(FRONT51, 0, "#ff6a5a"), line(P38, 0.1, RED), badge("parallel", "공산군 · 38선", RED, 0.4, 60)), src=SRC["rfa"])
sc(1, cmp("유엔군", "지금의 전선", "공산군", "38선"))
sc(1, KR(line(FRONT51, 0, YEL), ring([127.95, 38.28], 30, "한 뼘이라도", RED, 0.3)))
sc(1, SE(CH(0.1), *[mark(p, "red", 0.1 + i * 0.15) for i, p in enumerate(["dosol", "bloody", "heartbreak", "baekseok"])]))
sc(1, EA(mark("yanggu", "blue", 0.1), LOCK("yanggu", 0.3, "강원도 양구")))
sc(1, phl("hwachon_yanggu", "1951. 7", "양구 부근 화천 저수지와 산줄기"))
sc(1, AI("autumn_ridge", title="병풍처럼 늘어선 봉우리", sub="재연"), label=DRAMA)
sc(1, EA(*[mark(p, "red", 0.1 + i * 0.15) for i, p in enumerate(["dosol", "bloody", "heartbreak"])]))
sc(1, EA(mark("dosol", "blue", 0.1), LOCK("dosol", 0.3, "도솔산 · 1951. 6")), date="1951. 6", src=SRC["rfa"])
sc(1, EA(mark("bloody", "red", 0.1), LOCK("bloody", 0.3, "피의 능선 · 1951. 8")), date="1951. 8. 18~9. 5", src=SRC["wiki"])
sc(1, phl("bloody_memorial", "2009", "양구 피의 능선 전투 기념비"))
sc(1, SE(mark("bloody", "blue", 0), blue_a([[128.03, 38.26], [128.022, 38.29]], 0.2)), date="1951. 9", src=SRC["wiki"])
sc(1, phl("heartbreak", None, "북쪽에서 본 단장의 능선"), src=SRC["wiki"])
sc(1, EA(CH(0.1), *[mark(p, "red", 0) for p in ["dosol", "bloody", "heartbreak"]]))
sc(1, SE(CH(0), mark("baekseok", "red", 0.2), LOCK("baekseok", 0.4, "백석산")))
sc(1, EA(line(R29[:1] + [[127.97, 38.2], [127.953, 38.305]], 0.1, WHT), mark("yanggu", "blue", 0), mark("baekseok", "red", 0.4)), hook={"hud": [HUD("약 20km", "양구 → 백석산", on="이십")]}, src=SRC["ency"])
sc(1, {"type": "profile", "title": "백석산", "pts": [[0, 420], [0.18, 640], [0.32, 883], [0.45, 980], [0.55, 1142], [0.62, 1060], [0.72, 1142], [0.85, 880], [1, 600]],
       "marks": [{"x": 0.55, "text": "1,142m"}, {"x": 0.32, "text": "883고지"}], "left": "남쪽", "right": "북쪽", "note": "모식도 · 높이는 대략"}, src=SRC["ency"])
sc(1, SE(*PK(0), radar("baekseok", 0.2, 1.0, "red")))
sc(1, EA(unit("usx", "미 제10군단", "blue", 0.2)))
sc(1, EA(unit("rok7", "국군 제7사단", "blue", 0.1), unit("us2", "미 제2사단", "blue", 0.2), unit("usmc", "해병대", "blue", 0.3)))
sc(1, EA(unit("us2", "미 제2사단", "blue", 0, True), unit("usmc", "해병대", "blue", 0, True)))
sc(1, SE(unit("rok7", "국군 제7사단", "blue", 0.2, True), mark("baekseok", "red", 0)))
sc(1, SE(unit("nk5", "북한군 제5군단", "red", 0.2, True), mark("baekseok", "red", 0)), src=SRC["namu"])
sc(1, SE(unit([127.95, 38.32], "제12사단", "red", 0.1), unit([127.975, 38.285], "제32사단", "red", 0.3)), src=SRC["ency"])
sc(1, EA(mark("dosol", "blue", 0), dash_r([[128.1, 38.25], [128.0, 38.29]], 0.2), badge("dosol", "도솔산의 그 사단들", "#111", 0.4, -70)), src=SRC["rfa"])
sc(1, SE(*PK(0), mark("h883", "red", 0.2), mark("h901", "red", 0.3), mark("h554", "red", 0.4)))
next_act()

# ===== 제2막 흰 바위산의 요새 =====
sc(1, BK(*PK(0.2), LOCK("baekseok", 0.3, "백석산")), chapter={"num": "제2막", "title": "흰 바위산의 요새"}, legend=LEG_B)
sc(1, AI("twin_peaks", title="흰 바위의 산", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0.2), LOCK("peakL", 0.3), LOCK("peakR", 0.5)))
sc(1, SU(*PK(0), badge("peakL", "왼쪽", "#111", 0.2, -60), badge("peakR", "오른쪽", "#111", 0.4, -60)))
sc(1, SU(*PK(0), red_a([[127.959, 38.304], [127.948, 38.3]], 0.2), red_a([[127.946, 38.306], [127.957, 38.3]], 0.4)))
sc(1, BK(*PK(0), unit("baekseok", "북한군 제32사단 지휘소", "red", 0.2)), src=SRC["namu"])
sc(1, SO(*PK(0), *[mark(p, "red", 0.1 + i * 0.15) for i, p in enumerate(["h883", "h901", "h554"])]), src=SRC["namu"])
sc(1, SO(*PK(0), LOCK("h883", 0.1), LOCK("h901", on="구백일"), LOCK("h554", on="오백오십사")), src=SRC["namu"])
sc(1, AI("watchtowers", title="성 앞의 망루", sub="비유"), label=DRAMA)
sc(1, SO(*PK(0), *[mark(p, "red", 0) for p in ["h883", "h901", "h554"]], badge("baekseok", "성벽", RED, 0.3, -70)))
sc(1, SE(mark("h554", "red", 0.1), LOCK("h554", 0.3, "첫 목표 · 554고지"), unit("rok7", "국군 제7사단", "blue", 0.2)), src=SRC["ency"])
sc(1, SE(mark("bloody", "blue", 0), mark("h554", "red", 0), badge("h554", "피의 능선 왼쪽", "#111", 0.3, -60)), src=SRC["ency"])
sc(1, punch("왜?"))
sc(1, SE(line(R29, 0.1, YEL), mark("h554", "red", 0), mark("mundung", "red", 0.4)), src=SRC["ency"])
sc(1, SE(line(R29, 0, YEL), badge([127.997, 38.2], "29번 도로 → 지금의 31번 국도", "#111", 0.3, -60)), src=SRC["ency"])
sc(1, phl("ksc", "1951. 10", "탄약 상자를 나르는 한국인 노무단"))
sc(1, SE(line(R29, 0, YEL), blue_a(A554, 0.2), unit([127.99, 38.215], "제8연대 제1대대", "blue", 0.3)), date="1951. 8 말", src=SRC["ency"])
sc(1, SE(line(R29, 0, YEL), blue_a(A554, 0), unit([127.985, 38.225], "전차공격대대", "blue", 0.2)), src=SRC["ency"])
sc(1, SE(line(R29, 0, YEL), mark("h554", "blue", 0.2), clash("h554", 0.1)), src=SRC["ency_mpva"])
sc(1, SE(mark("h554", "blue", 0), badge("h554", "날짜는 기록마다", "#111", 0.3, -60)))
sc(1, text("8월 26일 · 9월 2일", "dark", "백과사전 · 보훈부 전적비 기록"), src=SRC["ency_mpva"])
sc(1, SE(line(R29, 0, YEL), mark("h554", "blue", 0), mark("mundung", "red", 0), LOCK("mundung", 0.3, "문등리로 가는 길목")))
sc(1, SO(mark("h554", "blue", 0), mark("h901", "blue", 0.3), mark("h883", "red", 0)), date="1951. 8. 31", src=SRC["mpva"])
sc(1, SO(mark("h883", "red", 0), radar("h883", 0.2, 0.8, "red")))
sc(1, SO(mark("h883", "red", 0), LOCK("h883", 0.2, "진짜 관문 · 883고지", RED)))
sc(1, BK(mark("h883", "red", 0), *PK(0), line([[127.958, 38.272], [127.955, 38.29], [127.953, 38.305]], 0.3, "#ff6a5a")))
sc(1, SO(mark("h883", "red", 0), dash_b([[127.955, 38.245], [127.957, 38.262]], 0.2)), date="1951. 8. 16~", src=SRC["ency"])
sc(1, phl("nk_bunker", "1951", "능선 꼭대기의 북한군 벙커"))
sc(1, BK(*PK(0), radar("baekseok", 0.1, 1.0, "red")))
sc(1, AI("nk_observer", title="산 위의 관측병", sub="재연"), label=DRAMA)
sc(1, BK(*PK(0), ring("baekseok", 2.5, "내려다보이는 땅", RED, 0.2)))
sc(1, SO(*PK(0), dash_r([[127.953, 38.305], [127.958, 38.272]], 0.2), dash_r([[127.953, 38.305], [127.975, 38.255]], 0.3)))
sc(1, SO(*PK(0), ring("baekseok", 2.0, None, RED, 0), mark("h883", "blue", 0.2)))
sc(1, SO(*PK(0), shock([[127.958, 38.268], [127.962, 38.262], [127.954, 38.258]], 0.1)), sfx=FAR(0.1))
sc(1, {"type": "profile", "title": "가파른 경사", "pts": [[0, 500], [0.25, 700], [0.5, 950], [0.7, 1142], [1, 900]], "marks": [{"x": 0.7, "text": "정상"}], "left": "공격하는 쪽", "right": "지키는 쪽", "note": "모식도"})
sc(1, AI("porters_aframe", title="지게를 진 사람들", sub="재연"), label=DRAMA)
sc(1, phl("airdrop_rok", "1951. 9", "동부 산악 지대에서 공중 투하 식량을 받는 국군"))
sc(1, SO(*PK(0), dash_b([[127.95, 38.21], [127.957, 38.265]], 0.2), badge("h883", "사람의 등", "#111", 0.4, -60)))
sc(1, SO(*PK(0), blue_a(A883, 0.1), badge("h883", "몇 배의 대가", RED, 0.4, -60)))
sc(1, AI("stairs", title="계단 위와 아래", sub="비유"), label=DRAMA)
sc(1, SE(*PK(0), mark("heartbreak", "red", 0.2)), date="1951. 9")
sc(1, SE(*PK(0), mark("heartbreak", "red", 0), clash("heartbreak", 0.2)))
next_act()

# ===== 제3막 옆 산이 쥔 열쇠 =====
sc(1, SE(blue_a(HB_A1, 0.2), blue_a(HB_A2, 0.3), mark("heartbreak", "red", 0)), chapter={"num": "제3막", "title": "옆 산이 쥔 열쇠"}, date="1951. 9. 13", legend=LEG, src=SRC["wiki"])
sc(1, SE(mark("bloody", "blue", 0), line([[128.017, 38.275], [128.022, 38.3], [128.019, 38.33]], 0.2, "#ff6a5a")), src=SRC["wiki"])
sc(1, SE(line([[128.017, 38.275], [128.022, 38.3], [128.019, 38.33]], 0, "#ff6a5a")), hook={"hud": [HUD("약 11km", "능선의 길이", on="십일")]}, src=SRC["wiki"])
sc(1, SE(mark("bloody", "blue", 0), dash_r([[128.031, 38.256], [128.022, 38.29]], 0.2)), src=SRC["wiki"])
sc(1, AI("hq_tent", title="피의 능선 다음이니", sub="재연"), label=DRAMA)
sc(1, SE(blue_a(HB_A1, 0), badge("heartbreak", "며칠이면?", "#111", 0.3, -60)))
sc(1, phl("bunker2", "1951", "능선에 파인 북한군 벙커"))
sc(1, SE(blue_a(HB_A1, 0.1), dash_b([[128.024, 38.29], [128.03, 38.265]], 0.4), clash("heartbreak", 0.2)))
sc(1, phl("tunnel_27", "1952. 8", "단장의 능선 부근 참호 속 미군 보병"))
sc(1, SE(mark("heartbreak", "red", 0), LOCK("heartbreak", 0.3, "단장의 능선")))
sc(1, punch("단장", "창자가 끊어질 듯한 슬픔"))
sc(1, SE(mark("heartbreak", "red", 0), *PK(0), badge("baekseok", "?", RED, 0.3, -60)))
sc(1, SE(line(VALLEY, 0.1, CYA), LOCK("valley", 0.3)))
sc(1, SE(line(VALLEY, 0, CYA), *PK(0), LOCK("baekseok", 0.3, "계곡 건너편 · 백석산", RED)))
sc(1, SE(line(VALLEY, 0, CYA), *PK(0), dash_r(FLANK, 0.2), radar("baekseok", 0.3, 1.0, "red")))
sc(1, SE(line(VALLEY, 0, CYA), *PK(0), blue_a(HB_A1, 0.1), dash_r(FLANK, 0.2), badge("heartbreak", "드러난 옆구리", RED, 0.5, -60)))
sc(1, AI("stadium", title="관중석에서 날아오는 돌", sub="비유"), label=DRAMA)
sc(1, punch("골문만으로는 못 이긴다"))
sc(1, EA(unit("usx", "미 제10군단장", "blue", 0.2)), src=SRC["ency"])
sc(1, SE(*PK(0), dash_r(FLANK, 0), mark("heartbreak", "red", 0)), clip=clip("한국민족문화대백과사전 「백석산전투」 (요지)", "북괴군이 백석산을 확보하고 있는 한\n미 제2사단 지역에서 [[소기의 목적]]을\n달성하기 어렵다", at=0.1), src=SRC["ency"])
sc(1, SE(*PK(0), dash_r(FLANK, 0), mark("heartbreak", "red", 0)), src=SRC["ency"])
sc(1, SE(*PK(0), mark("heartbreak", "red", 0)), stamp={"text": "열쇠", "on": "열쇠", "x": 0.42, "y": 0.42})
sc(1, SE(unit("rok7", "국군 제7사단", "blue", 0.1, True), *PK(0)), src=SRC["ency"])
sc(1, doc("작전 명령 (요지)", ["883고지 공격", "백석산 동시 공격"], "軍 秘", "미 제10군단", "재구성 · 내용 요약"), src=SRC["ency"])
sc(1, SO(blue_a(A743, 0.2), mark("h743", "blue", 0.5)), date="1951. 9. 16", src=SRC["ency"])
sc(1, SO(mark("h743", "blue", 0), blue_a(A892, 0.2), mark("h892", "blue", 0.5)), date="1951. 9. 17", src=SRC["ency"])
sc(1, SO(mark("h743", "blue", 0), mark("h892", "blue", 0), blue_a(A883, 0.2), clash("h883", 0.4)), src=SRC["ency"])
sc(1, SO(blue_a(A883, 0), dash_b([[127.958, 38.268], [127.956, 38.255]], 0.3), clash("h883", 0.1)), hook={"hud": [HUD("3일", "883고지 격전", count=False, on="사흘")]}, src=SRC["ency"])
sc(1, SO(mark("h883", "blue", 0.3), clash("h883", 0)), date="1951. 9. 18", stamp={"text": "883 함락", "on": "무너집니다", "x": 0.5, "y": 0.42}, src=SRC["mpva"])
sc(1, BK(mark("h883", "blue", 0), mark("h743", "blue", 0), mark("h892", "blue", 0), *PK(0)))
sc(1, AI("twin_peaks", kb="out", title="올려다보이는 두 봉우리", sub="재연"), label=DRAMA)
sc(1, BK(*PK(0), mark("h883", "blue", 0), blue_a([[127.956, 38.272], [127.952, 38.29]], 0.2)))
sc(1, AI("day_retake", title="정상으로 가는 길", sub="재연"), label=DRAMA)
sc(1, BK(*PK(0), radar("baekseok", 0.2, 0.9, "red")))
sc(1, BK(*PK(0), red_a([[127.95, 38.33], [127.952, 38.31]], 0.2)))
sc(1, SU(*PK(0), unit([127.952, 38.31], "정상에 모인 북한군", "red", 0.2, True)))
sc(1, BK(*PK(0), blue_a(A696, 0.2), blue_a(A894, 0.3)), date="1951. 9. 24", hudCta={"at": 0.5, "dur": 3.2}, src=SRC["ency"])
next_act()

# ===== 제4막 두 봉우리의 사흘 =====
sc(1, BK(*PK(0), blue_a(A696, 0.1), blue_a(A894, 0.2), blue_a(A_L, 0.3)), chapter={"num": "제4막", "title": "두 봉우리의 사흘"}, date="1951. 9. 24", legend=LEG_B, src=SRC["ency"])
sc(1, BK(*PK(0), blue_a(A894, 0), mark("h894", "red", 0.2), badge("h894", "실패", RED, 0.4, -60)), src=SRC["ency"])
sc(1, BK(*PK(0), mark("h696", "blue", 0.2), mark([127.952, 38.28], "blue", 0.4)), src=SRC["ency"])
sc(1, AI("hill342_peak", title="한 걸음씩", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0), blue_a(A_L, 0.2, 1.2), unit([127.944, 38.29], "제7사단 제8연대", "blue", 0.1)), date="1951. 9. 25", src=SRC["ency"])
sc(1, SU(mark("peakL", "blue", 0.3), mark("peakR", "red", 0), clash("peakL", 0.1)), src=SRC["ency"])
sc(1, SU(mark("peakL", "blue", 0), mark("peakR", "red", 0)), stamp={"text": "절반", "on": "절반", "x": 0.5, "y": 0.42})
sc(1, punch("그런데"))
sc(1, SU(mark("peakL", "blue", 0), mark("peakR", "red", 0), red_a([[127.959, 38.304], [127.947, 38.305]], 0.2)))
sc(1, SU(mark("peakL", "blue", 0), mark("peakR", "red", 0), red_a(NK_C1, 0.2)), tone="night", clock="밤")
sc(1, AI("night_assault", title="어둠 속의 역습", sub="재연"), label=DRAMA)
sc(1, AI("grenade_rocks", title="바위 틈의 수류탄", sub="재연"), label=DRAMA)
sc(1, SU(mark("peakL", "red", 0.3), mark("peakR", "red", 0), clash("peakL", 0)), date="1951. 9. 26", src=SRC["ency"])
sc(1, BK(*PK(0), mark("r1060", "blue", 0.2), LOCK("r1060", 0.3, "남동쪽 1060능선")), src=SRC["much_mpva"])
sc(1, BK(*PK(0), mark("r1060", "blue", 0), badge("peakL", "잃고", RED, 0.2, -60), badge("r1060", "얻고", "#111", 0.4, -60)))
sc(1, SU(*PK(0), blue_a(A_R, 0.2)), date="1951. 9. 27", src=SRC["ency"])
sc(1, SU(*PK(0), blue_a(A_R, 0), dash_b([[127.96, 38.302], [127.966, 38.292]], 0.3)), src=SRC["ency"])
sc(1, checklist("정상의 주인", [{"text": "9. 25 왼쪽 봉우리 · 국군", "at": 0.1}, {"text": "9. 26 왼쪽 봉우리 · 북한군", "at": 0.3, "bad": True}, {"text": "9. 27 오른쪽 봉우리 공격 실패", "at": 0.5, "bad": True}]), src=SRC["ency"])
sc(1, SE(*PK(0), mark("heartbreak", "red", 0.2)), date="1951. 9. 27")
sc(1, SE(*PK(0), blue_a(HB_A1, 0), dash_b([[128.024, 38.29], [128.03, 38.268]], 0.2), badge("heartbreak", "정면 공격 중지", RED, 0.4, -60)), src=SRC["tws"])
sc(1, AI("hq_tent", kb="out", title="작전을 다시 짜다", sub="재연"), label=DRAMA)
sc(1, SE(blue_a(HB_A1, 0), badge("heartbreak", "다시 짜는 작전", "#111", 0.3, -60)), src=SRC["tws"])
sc(1, SE(*PK(0), mark("heartbreak", "red", 0), badge("baekseok", "벽", RED, 0.2, -60), badge("heartbreak", "벽", RED, 0.4, -60)))
sc(1, phl("rok_lunch", "1951. 7. 17", "잠시 숨을 돌리는 국군 병사"))
sc(1, {"type": "timeline", "items": [{"date": "8. 18", "text": "공격 시작", "at": 0.00}, {"date": "8. 31", "text": "901고지", "at": 0.27}, {"date": "9. 18", "text": "883고지", "at": 0.53}, {"date": "9. 27", "text": "정상 공방", "at": 0.80}]}, src=SRC["mpva"])
sc(1, SE(unit("rok7", "국군 제7사단", "blue", 0, True), badge("rok7", "교대", "#111", 0.3, -60)))
sc(1, SE(*PK(0), unit("rok7", "제7사단", "blue", 0)), clock="12:00", date="1951. 9. 28", src=SRC["ency"])
sc(1, SE(*PK(0), blue_a(R8_IN, 0.2), unit([127.962, 38.23], "국군 제8사단", "blue", 0.3, True)), src=SRC["ency"])
sc(1, SE(*PK(0), dash_b(R7_OUT, 0.2), LOCK("kansas", 0.4)), src=SRC["ency"])
sc(1, text("육군본부 직할", "dark", "1951. 9. 30 · 제7사단"), src=SRC["ency"])
sc(1, AI("relay", title="바통을 넘기다", sub="재연"), label=DRAMA)
sc(1, phl("mortar_8div", "1951. 8. 14", "81mm 박격포를 조립하는 국군 제8사단 장병"))
sc(1, HS(mark("hoengsong", "red", 0.2), LOCK("hoengsong", 0.3, "횡성")), date="1951. 2", src=SRC["hoeng"])
sc(1, HS(mark("hoengsong", "red", 0), red_a(HOENG_CN, 0.2, 1.4), swarm(HOENG_CN, 0.1, 120, 0.15)), src=SRC["hoeng"])
sc(1, HS(mark("hoengsong", "red", 0), red_a(HOENG_CN, 0), badge("hoengsong", "몇 시간 만에", RED, 0.3, -60)), src=SRC["hoeng"])
sc(1, phl("rok5_feb", "1951. 2. 5", "횡성 북쪽 전선의 국군"), src=SRC["hoeng"])
sc(1, AI("dusk_rocks", kb="out", title="지워지지 않는 기억", sub="재연"), label=DRAMA)
sc(1, punch("이번에는 물러서지 않는다"))
sc(1, SE(*PK(0), unit([127.962, 38.25], "국군 제8사단", "blue", 0, True)))
sc(1, SE(*PK(0), unit([127.95, 38.32], "북한군", "red", 0.1)))
sc(1, SU(*PK(0), unit([127.952, 38.31], "북한군 제12사단", "red", 0.2, True)), src=SRC["mpva"])
sc(1, {"type": "versus", "left": {"n": 1, "label": "국군 제8사단", "color": "blue"}, "right": {"n": 1, "label": "북한군 제12사단", "color": "red"}, "at": 0.5})
next_act()

# ===== 제5막 수류탄이 닿지 않는 거리 =====
sc(1, BK(*PK(0), unit([127.955, 38.275], "제10연대 · 주공", "blue", 0.2, True)), chapter={"num": "제5막", "title": "수류탄이 닿지 않는 거리"}, date="1951. 9. 30", legend=LEG_B, src=SRC["ency"])
sc(1, BK(*PK(0), unit([127.955, 38.275], "제10연대", "blue", 0)), clock="새벽", src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0.2), unit([127.936, 38.284], "제1대대", "blue", on="제일대대")), src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0), blue_a(B2, 0.2), unit([127.972, 38.286], "제2대대", "blue", on="제이대대")), src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0), blue_a(B2, 0), unit([127.955, 38.28], "제3대대 · 대전차공격대대 (예비)", "blue", 0.2)), src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0), blue_a(B2, 0), LOCK("peakL", 0.2), LOCK("peakR", 0.3)))
sc(1, SU(*PK(0), red_a([[127.959, 38.304], [127.948, 38.3]], 0), red_a([[127.946, 38.306], [127.957, 38.3]], 0), badge("baekseok", "한꺼번에 묶기", "#111", 0.4, -70)))
sc(1, BK(*PK(0), blue_a(B1, 0.1), blue_a(B2, 0.1)), clock="06:00", hook={"hud": [HUD("오전 6시", "공격선 진출", "1951. 9. 30", count=False, on="여섯 시")]}, src=SRC["namu"])
sc(1, SU(*PK(0), shock([[127.946, 38.306], [127.959, 38.304], [127.952, 38.305]], 0.1)), sfx=FAR(0.1), src=SRC["namu"])
sc(1, phl("longtom", None, "보병을 지원 사격하는 포병"), src=SRC["much_mpva"])
sc(1, SU(*PK(0), blue_a(B1, 0.1, 1.2)), src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0), clash([127.945, 38.3], 0.2), unit([127.942, 38.297], "제2·제3중대", "blue", 0.3)), clock="09:00", src=SRC["namu"])
sc(1, SU(*PK(0), mark([127.945, 38.3], "blue", 0.2), badge([127.945, 38.3], "발판", "#111", 0.4, -60)))
sc(1, SU(*PK(0), red_a([[127.946, 38.306], [127.944, 38.299]], 0.2)))
sc(1, AI("grenade_rocks", kb="out", title="비 오듯 쏟아진 수류탄", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0), dash_b([[127.945, 38.3], [127.94, 38.292]], 0.2)), src=SRC["namu"])
sc(1, SU(*PK(0), ring("peakL", 0.35, "수류탄 사거리 밖", RED, 0.2)), src=SRC["namu"])
sc(1, punch("코앞에서 다시 멀어지다"))
sc(1, SU(*PK(0), blue_a(B2, 0.1), mark("peakR", "red", 0)), src=SRC["namu"])
sc(1, {"type": "profile", "title": "오른쪽 능선", "pts": [[0, 800], [0.3, 880], [0.6, 980], [0.85, 1100], [1, 1142]], "marks": [{"x": 1, "text": "오른쪽 봉우리"}, {"x": 0.4, "text": "제2대대"}], "left": "완만한 경사", "right": "정상", "note": "모식도"})
sc(1, SU(*PK(0), blue_a(B2, 0), radar("peakR", 0.2, 0.8, "red"), dash_r([[127.959, 38.304], [127.966, 38.293]], 0.3)), src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B2, 0), shock([[127.966, 38.292], [127.964, 38.296]], 0.1)))
sc(1, SU(*PK(0), blue_a(RECON, 0.2), unit([127.985, 38.29], "수색중대", "blue", 0.1)), src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(RECON, 0), badge([127.968, 38.303], "옆구리로", "#111", 0.3, -60)))
sc(1, SU(*PK(0), blue_a(RECON, 0), mark([127.968, 38.303], "red", 0.2), badge([127.968, 38.303], "막힘", RED, 0.3, -60)), src=SRC["namu"])
sc(1, AI("dusk_rocks", title="해가 기울다", sub="재연"), label=DRAMA, clock="저녁")
sc(1, SU(*PK(0), mark([127.944, 38.294], "blue", 0.1), mark([127.966, 38.292], "blue", 0.1)), src=SRC["ency"])
sc(1, SU(*PK(0), mark([127.944, 38.294], "blue", 0), mark([127.966, 38.292], "blue", 0), badge("baekseok", "돌격 준비", "#111", 0.3, -70)), src=SRC["ency"])
sc(1, SU(*PK(0), mark([127.944, 38.294], "blue", 0), mark([127.966, 38.292], "blue", 0)), tone="night")
sc(1, AI("night_wait", title="바위 뒤의 밤", sub="재연"), label=DRAMA, clock="밤")
sc(1, AI("night_wait", kb="out", title="저기가 정상인데", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0), ring("peakL", 0.35, None, RED, 0)), tone="night")
sc(1, SU(*PK(0), unit([127.952, 38.31], "북한군", "red", 0.1)), tone="night")
sc(1, SU(*PK(0), shock([[127.946, 38.306], [127.959, 38.304]], 0.1)), tone="night")
sc(1, AI("bunker_crest", kb="out", title="여기서 밀리면", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0)), tone="night")
sc(1, BK(*PK(0), mark([127.944, 38.294], "blue", 0), mark([127.966, 38.292], "blue", 0)), tone="night")
sc(1, BK(*PK(0)), date="1951. 10. 1", clock="새벽", hook={"hud": [HUD("1951. 10. 1", "다음 날", count=False, on="시월")]})
next_act()

# ===== 제6막 안개와 전투기 =====
sc(1, AI("fog_climb", kb="out", title="안개 낀 아침", date="1951. 10. 1"), label=DRAMA, chapter={"num": "제6막", "title": "안개와 전투기"}, src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0.2)), date="1951. 10. 1", clock="아침", legend=LEG_B, src=SRC["namu"])
sc(1, SU(*PK(0), blue_a(B1, 0), ring("peakL", 0.6, "안개의 장막", WHT, 0.2)))
sc(1, SU(*PK(0), blue_a(B1, 0), radar("peakL", 0.2, 0.8, "red"), badge("peakL", "보이지 않는 길", "#111", 0.4, -60)))
sc(1, SU(*PK(0), clash("peakL", 0.2)))
sc(1, SU(*PK(0), clash("peakL", 0), clash([127.944, 38.3], 0.3)), hook={"hud": [HUD("약 3시간", "정상 혈전", on="세 시간")]}, src=SRC["namu"])
sc(1, SU(*PK(0), plane([[127.85, 38.22], [127.946, 38.306], [128.06, 38.37]], 4, 3.2, 0.1)), sfx=SW(0.1), src=SRC["ency"])
sc(1, AI("jet_strike", kb="out", title="정상에 내리꽂힌 폭격", sub="재연"), label=DRAMA, src=SRC["ency"])
sc(1, {"type": "weapon", "bg": "blueprint", "units": [{"kind": "jet", "x": 0.5, "y": 0.42, "w": 640, "label": "근접항공지원", "sub": "아군 바로 앞의 적을 하늘에서"}], "title": "하늘의 지원"}, src=SRC["ency"])
sc(1, SU(*PK(0), mark([127.944, 38.298], "blue", 0), shock([[127.946, 38.306], [127.948, 38.304]], 0.1)))
sc(1, punch("지금이다"))
sc(1, SU(*PK(0), blue_a(B1, 0.1, 1.3)), sfx=SW(0))
sc(1, SU(mark("peakL", "blue", 0.2), mark("peakR", "red", 0), clash("peakL", 0)), stamp={"text": "왼쪽 봉우리", "on": "왼쪽", "x": 0.4, "y": 0.42}, src=SRC["ency"])
sc(1, SU(*PK_L(0), badge("peakL", "엿새 전의 그 자리", "#111", 0.3, -60)), src=SRC["ency"])
sc(1, SU(*PK_L(0), LOCK("peakR", 0.2, "남은 것 · 오른쪽 봉우리", RED)))
sc(1, SU(*PK_L(0), blue_a(B2, 0.1), badge([127.972, 38.286], "늦어진 쪽", "#111", 0.3, -60)), src=SRC["namu"])
sc(1, AI("summit_charge", kb="out", title="다시 오른쪽으로", sub="재연"), label=DRAMA)
sc(1, SU(*PK_L(0), blue_a(B2, 0.1, 1.2)), src=SRC["namu"])
sc(1, SU(*PK_L(0), blue_a(B2, 0), mark([127.961, 38.3], "blue", 0.2), badge([127.961, 38.3], "9부 능선", "#111", 0.3, -60)), src=SRC["namu"])
sc(1, SU(*PK_L(0), blue_a(B2, 0), red_a([[127.952, 38.318], [127.96, 38.305]], 0.2)), src=SRC["namu"])
sc(1, SU(*PK_L(0), blue_a([[127.946, 38.306], [127.956, 38.304]], 0.1), blue_a(B2, 0.2)))
sc(1, SU(*PK_B(0.3), clash("peakR", 0)), src=SRC["ency"])
sc(1, SU(*PK_B(0)), stamp={"text": "탈환", "on": "모두", "x": 0.5, "y": 0.42}, src=SRC["ency"])
sc(1, {"type": "timeline", "items": [{"date": "9. 24", "text": "첫 공격", "at": 0.00}, {"date": "9. 25", "text": "왼쪽 점령", "at": 0.27}, {"date": "9. 26", "text": "다시 빼앗김", "at": 0.53}, {"date": "10. 1", "text": "두 봉우리 탈환", "at": 0.80}]}, hook={"hud": [HUD("8일", "첫 공격부터", count=False, on="여드레")]}, src=SRC["ency"])
sc(1, NO(*PK_B(0), mark("eoeun", "red", 0.2), LOCK("eoeun", 0.4)), src=SRC["ency"])
sc(1, SE(*PK_B(0), line(VALLEY, 0.1, CYA), LOCK("valley", 0.3)))
sc(1, SE(*PK_B(0), line(VALLEY, 0, CYA), dash_b(FLANK, 0.2), radar("baekseok", 0.3, 1.0, "blue")))
sc(1, punch("그런데"))
sc(1, NO(*PK_B(0), mark("eoeun", "red", 0), red_a(NK_C2, 0.2)), src=SRC["ency_mpva"])
sc(1, NO(*PK_B(0), red_a(NK_C2, 0), clash("baekseok", 0.2)))
sc(1, SU(*PK_B(0)), date="1951. 10. 6", src=SRC["seoul"])
sc(1, text("노관수 이등중사", "dark", "국군 제8사단"), src=SRC["seoul"])
sc(1, text("스물두 살", "dark", "1951. 10. 6 전사"), src=SRC["seoul"])
sc(1, AI("helmets_row", title="쓰러진 젊은 병사들", sub="재연"), label=DRAMA, date="1951. 10. 9", src=SRC["news"])
sc(1, text("전승남 이등중사", "dark", "제8사단 제10연대 · 열아홉 살"), src=SRC["news"])
sc(1, NO(*PK_B(0), dash_r(NK_BACK, 0.2), unit("nk5", "북한군 제5군단", "red", 0)), date="1951. 10. 10", src=SRC["namu"])
sc(1, NO(*PK_B(0), red_a(CN68, 0.2), unit([127.93, 38.37], "중공군 제68군", "red", 0.3)), src=SRC["namu"])
sc(1, phl("objective_rok", "1951. 11", "고지를 점령한 국군 장병 (참고 사진)"))
sc(1, NO(*PK_B(0), blue_a(A1050, 0.1), mark("h1050", "blue", 0.5)), date="1951. 10. 11", hook={"hud": [HUD("6일", "1050고지 공격", count=False, on="엿새")]}, src=SRC["mpva"])
sc(1, NO(*PK_B(0), mark("h1050", "blue", 0), blue_a(A1130, 0.1), mark("h1130", "blue", 0.5)), date="1951. 10. 15", src=SRC["mpva"])
sc(1, SE(*PK_B(0), mark("heartbreak", "blue", 0.3), blue_a(HB_A1, 0.1), blue_a(HB_A2, 0.2)), date="1951. 10. 13~15", src=SRC["wiki"])
sc(1, SE(*PK_B(0), mark("heartbreak", "blue", 0), LOCK("heartbreak", 0.2, "단장의 능선 · 10. 13 점령")), src=SRC["wiki"])
next_act()

# ===== 제7막 바위산이 남긴 선 =====
sc(1, KR(mark("panmun", "blue", 0.2), LOCK("panmun", 0.3, "판문점 · 회담 재개")), chapter={"num": "제7막", "title": "바위산이 남긴 선"}, date="1951. 10. 25", legend=LEG, src=SRC["much_mpva"])
sc(1, SE(*PK_B(0), mark("h1130", "blue", 0), mark("heartbreak", "blue", 0)), date="1951. 10. 28", src=SRC["mpva"])
sc(1, {"type": "timeline", "items": [{"date": "8. 18", "text": "시작", "at": 0.00}, {"date": "10. 1", "text": "정상 탈환", "at": 0.40}, {"date": "10. 28", "text": "종료", "at": 0.80}]}, src=SRC["mpva"])
sc(1, punch("그 대가는?"))
sc(1, phl("mash_rok", "1951. 9", "국군 제3이동외과병원"), src=SRC["mpva"])
sc(1, troops(30, side="nk", cols=10, title="보훈부 전적비 기록 · 적", labels=[{"x": 0.5, "y": 0.76, "text": "사살 1,460 · 포로 101", "on": "천사백육십", "color": "red"}]), src=SRC["much_mpva"])
sc(1, bars("보훈부 전적비 기록 · 국군", [{"label": "전사", "value": 244, "display": "244명", "color": "red", "at": 0.1}, {"label": "부상", "value": 1165, "display": "1,165명", "color": "blue", "at": 0.4}, {"label": "실종", "value": 14, "display": "14명", "color": "blue", "at": 0.7}]), src=SRC["much_mpva"])
sc(1, SE(*PK_B(0), badge("baekseok", "기록마다 다른 숫자", "#111", 0.3, -70)))
sc(1, text("사살 630 · 생포 50 · 귀순 19", "dark", "양구문화원 『잊혀져 가는 6.25 양구 전투』"), src=SRC["kw"])
sc(1, phl("aid_rok", "1951. 11", "전방 구호소의 국군 의무대 (참고 사진)"), hook={"hud": [HUD("1,400명+", "국군 사상자", "전사·부상·실종", count=False, on="천사백")]}, src=SRC["much_mpva"])
sc(1, SE(mark("heartbreak", "blue", 0), badge("heartbreak", "미·프랑스군 사상 3,700여 명", "#111", 0.3, -60)), src=SRC["wiki"])
sc(1, black(" "), hook={"question": {"text": QUESTION, "at": 0.05}})
sc(1, BK(*PK_B(0), LOCK("baekseok", 0.2, "백석산")))
sc(1, RS(1, "네"), src=SRC["ency"])
sc(1, RS(1, "바통"), src=SRC["ency"])
sc(1, SO(*[mark(p, "blue", 0.1 + i * 0.1) for i, p in enumerate(["h554", "h901", "h743", "h892", "h883"])], *PK(0)))
sc(1, SU(*PK_B(0.2), blue_a(B1, 0), blue_a(B2, 0)))
sc(1, AI("relay", kb="out", title="이어 달린 두 사단", sub="재연"), label=DRAMA)
sc(1, RS(2, "양쪽"))
sc(1, SU(*PK(0), red_a([[127.959, 38.304], [127.948, 38.3]], 0), red_a([[127.946, 38.306], [127.957, 38.3]], 0.1)))
sc(1, SU(*PK(0), blue_a(B1, 0.1), blue_a(B2, 0.2)))
sc(1, SU(*PK(0), blue_a(B1, 0), blue_a(B2, 0), badge("baekseok", "묶어 둔 총탄", "#111", 0.3, -70)))
sc(1, RS(3, "안개"))
sc(1, AI("fog_climb", title="적의 눈을 가린 안개", sub="재연"), label=DRAMA)
sc(1, SU(*PK(0), plane([[127.85, 38.22], [127.946, 38.306], [128.06, 38.37]], 4, 3.0, 0.1)))
sc(1, SU(*PK(0), ring("peakL", 0.35, "그 거리", RED, 0.2)))
sc(1, RS(4, "넷째"))
sc(1, SE(*PK(0), mark("heartbreak", "red", 0), blue_a(HB_A1, 0.1), blue_a([[127.955, 38.27], [127.953, 38.295]], 0.2)), src=SRC["ency"])
sc(1, SE(*PK(0), mark("heartbreak", "red", 0), radar("baekseok", 0.1, 0.8, "red"), radar("heartbreak", 0.2, 0.8, "red")))
sc(1, SE(*PK(0), mark("heartbreak", "red", 0), dash_r([[127.97, 38.31], [128.01, 38.305]], 0.2), dash_r([[128.01, 38.31], [127.97, 38.31]], 0.4)))
sc(1, punch("그렇습니다"))
sc(1, BK(*PK_B(0), unit([127.955, 38.27], "제7사단 → 제8사단", "blue", 0.2)))
sc(1, AI("summit_view", title="이어 달린 끝에", sub="재연"), label=DRAMA)
sc(1, KR(line(FRONT51, 0.1, YEL), mark("baekseok", "blue", 0.3)))
sc(1, phl("armistice", "1953. 7. 27", "정전협정 서명"), src=SRC["mpva"])
sc(1, KR(line(FRONT51, 0, YEL), badge([127.95, 38.28], "군사분계선", "#111", 0.3, -70)), src=SRC["mpva"])
sc(1, EA(line(FRONT51, 0, YEL), mark("baekseok", "blue", 0), LOCK("baekseok", 0.3, "양구 북쪽 휴전선")), src=SRC["mpva"])
sc(1, phl("napalm_burst", None, "산 위에서 터지는 네이팜탄 (참고 사진)"))
sc(1, black("“의미 없는 고지전”"), hook={"neg": {"text": "의미 없는 고지전", "at": 0.1}})
sc(1, EA(line(FRONT51, 0, YEL), *PK_B(0)), stamp={"text": "병사들이 그은 선", "on": "그어졌던", "x": 0.5, "y": 0.42})
sc(1, AI("yuhak_dawn", title="육십칠 년 뒤", sub="재연"), label=DRAMA, date="2018. 5", src=SRC["seoul"])
sc(1, AI("excavation", kb="in", title="정상에서 흙을 걷어 내다", sub="재연"), label=DRAMA, src=SRC["seoul"])
sc(1, SU(mark("peakL", "blue", 0.2), LOCK("baekseok", 0.3, "1142고지 정상")), src=SRC["seoul"])
sc(1, text("2023. 7 신원 확인", "dark", "국방부 유해발굴감식단 · 213번째"), src=SRC["seoul"])
sc(1, text("노관수 이등중사", "dark", "1951. 10. 6 전사 · 스물두 살"), src=SRC["seoul"])
sc(1, AI("letters_table", title="1950년의 결혼", sub="재연"), label=DRAMA, src=SRC["seoul"])
sc(1, AI("letters_table", kb="out", title="스스로 입대하다", sub="재연"), label=DRAMA, src=SRC["seoul"])
sc(1, text("아들 일흔한 살", "dark", "아버지 얼굴을 보지 못한 채"), src=SRC["seoul"])
sc(1, SE(*PK_B(0), mark("songhyeon", "blue", 0.2)), hook={"hud": [HUD("500구+", "백석산 일대 발굴 유해", "2000~2023", count=False, on="오백")]}, src=SRC["seoul"])
sc(1, text("열아홉 명", "dark", "2023년까지 신원을 되찾은 사람"), src=SRC["seoul"])
sc(1, text("전승남 · 김판성", "dark", "2026 가족 품으로"), src=SRC["news"])
sc(1, AI("yuhak_dawn", kb="out", title="아직 이 산 어딘가에", sub="재연"), label=DRAMA)
SOMBER = nid()
sc(1, AI("twin_peaks", kb="out", title="흰 돌의 산", sub="재연"), label=DRAMA)
sc(1, AI("helmets_row", kb="out", title="바위 아래 잠든 병사들", sub="재연"), label=DRAMA)
sc(1, {"type": "endcard", "title": "백석산 바위 아래 잠든\n모든 병사를 기억하며", "q": pin("airdrop_rok")}, tail=1.0)
assert CUR["i"] == len(ACTS[7]), (CUR, len(ACTS[7]))

# ===== 재연 일러스트 =====
REUSE = {"helmets_row": "ep33-seobuksan", "autumn_ridge": "ep36-chosan", "night_assault": "ep33-seobuksan", "day_retake": "ep33-seobuksan",
         "hill342_peak": "ep33-seobuksan", "yuhak_dawn": "ep33-seobuksan", "letters_table": "ep34-jindong"}
TAIL = ", cinematic photorealistic reenactment, autumn 1951 Korean War, muted desaturated film color, 35mm documentary still, film grain, faces not identifiable, absolutely no flags, no banners, no text, no letters, no numbers."
ROK = "clearly East Asian Korean young men as South Korean soldiers in 1951 olive drab US-style fatigues and M1 steel helmets, absolutely no collar tabs, no patches, no red, no stars"
NKS = "North Korean soldiers in plain khaki 1951 uniforms and soft field caps, no insignia, no red stars"
NEW = {
    "fog_climb": "Early dawn in October 1951, thick white fog over a steep rocky granite mountain ridge in Korea with autumn brown grass and a few bare trees, a line of " + ROK + " climbing slowly in single file up the rocks with rifles, seen from below and behind, small figures disappearing into the fog",
    "bunker_crest": "A rocky granite mountain summit in Korea in autumn 1951, log-and-earth bunkers with dark machine gun slits dug between big white boulders, sandbags, shell craters, thin smoke, grey morning sky, no people visible",
    "dusk_rocks": "Dusk in autumn 1951, a few " + ROK + " pressed flat behind large white granite boulders on a steep Korean mountainside just below a rocky summit, holding rifles and hand grenades, orange sky behind the ridge, seen from behind",
    "summit_charge": "Autumn 1951, " + ROK + " charging up the last rocky slope toward a white granite summit through drifting smoke after a bombing, rifles with bayonets, seen from behind and below, small figures, debris and dust in the air",
    "jet_strike": "Autumn 1951 over a rocky Korean mountain summit, two plain silver straight-winged jet fighter-bombers with absolutely no markings, no stars, no numbers and no roundels diving low and pulling up after dropping bombs, huge explosions and black smoke erupting on the summit rocks, seen from a lower ridge",
    "twin_peaks": "A massive rocky Korean mountain with two white granite peaks side by side on its summit in autumn 1951, brown autumn forest on its slopes, scars of shell craters on the bare rock, layers of misty mountain ridges behind, seen from a lower ridge far away, no people",
    "watchtowers": "A medieval stone fortress wall on a high mountain far in the distance, several small stone watchtowers standing one after another on the lower hills in front of it, misty morning, painterly but realistic, no people, no flags",
    "nk_observer": "Autumn 1951, a " + NKS + " lying on a white granite rock at the top of a high Korean mountain looking down through old binoculars at a wide misty valley far below, seen from behind his shoulder, sandbags beside him",
    "porters_aframe": "Autumn 1951, a long line of Korean civilian porters in plain white and grey cotton clothes carrying heavy wooden ammunition boxes and rice sacks on traditional wooden A-frame carriers on their backs, climbing a very steep narrow mountain trail between rocks and autumn trees, seen from behind, no soldiers",
    "stairs": "A very steep old stone staircase climbing a mountainside, a small figure of a man at the top looking down, another small figure struggling up at the bottom with a heavy wooden box on his back, misty, painterly but realistic, faces not visible",
    "hq_tent": "Inside a 1951 army command tent at night, a large paper operations map of mountains pinned on a wooden board, a field telephone and a kerosene lamp on a folding table, an officer's hand in an olive drab sleeve pointing at a long ridge on the map, no faces",
    "stadium": "An old 1950s football stadium with wooden stands, a goal on a muddy pitch in the foreground, a few small stones lying on the grass near the goal thrown from the side stands, gloomy overcast day, no people visible, painterly but realistic",
    "grenade_rocks": "Autumn 1951, close fighting among large white granite boulders on a Korean mountain summit, hand grenades exploding in bursts of smoke and dirt between the rocks, a few dark silhouettes of soldiers ducking behind boulders, seen from far away",
    "relay": "Autumn 1951 on a narrow mountain trail in Korea, a column of tired " + ROK + " walking down the trail passing another fresh column of " + ROK + " walking up with heavy packs, autumn trees, seen from the side and far away, small figures",
    "night_wait": "Night in autumn 1951, a few " + ROK + " resting silently behind white granite boulders on a steep Korean mountainside, a dark rocky summit silhouetted against the starry sky above them, a faint flare in the distance, seen from behind",
    "summit_view": "Autumn 1951, a few small silhouettes of " + ROK + " standing on a white granite mountain summit looking out over endless layers of misty mountain ridges and a long deep valley below, golden morning light, seen from behind and far away",
    "excavation": "Today, on a forested Korean mountain summit among white granite rocks, a small team of modern South Korean soldiers in camouflage uniforms kneeling and carefully excavating the soil with small trowels and brushes inside a shallow square pit marked with string, an old rusted 1950s steel helmet partly unearthed, seen from behind, faces not visible",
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

# 출처: 숫자가 들어간 문장에 src가 없으면 기본 [1, 3] (백과사전 · 보훈부 — research.md)
for s in S:
    if "src" not in s and any(ch.isdigit() for l in s["lines"] for ch in (l if isinstance(l, str) else l["t"])):
        s["src"] = [1, 3]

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
board = {"title": "백석산 전투", "subtitle": "흰 돌의 산 · 1951", "style": 2, "tts_mode": "act", "sfx_policy": "doc", "bgm_rel_db": -24, "sub_max": 28, "sync_limit": 0.5,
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

