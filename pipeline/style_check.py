"""말투 검사 — '~습니다/~입니다'가 끝없이 이어지는 딱딱한 대본 막기
(2026-11-30 사용자 지시 · war-docu·map-of-war 공통 · 기준 문서 docs/NARRATION_STYLE.md)

사용자가 올린 레퍼런스 영상(일본군 시점 이순신 해전, 35분)을 받아쓰기로 분석한 실측값을 기준으로
대본(script.md) 문장 끝(어미)을 세어 비율·연속을 검사한다. API 호출 없음(0원), 세션에서 바로 돌린다.

  레퍼런스 실측: ~니다 약 45~55% · ~죠 약 32~40% · ~니까요/~고요 등 3% (+ 질문·속마음 대사·사료 인용 다수)
  (받아쓰기라 문장부호가 일부 빠져 범위로 적음)
  우리 EP37(war-docu): ~니다 98% · ~죠 0%  /  세계사 EP05: ~니다 64% · ~죠 35%

검사 항목 (나레이션 문장만 — 속마음 대사·사료 인용 '~다/반말'은 따로 셈)
  1. ~니다 비율 ≤ 60%            (레퍼런스 54%)
  2. ~죠 계열 ≥ 25%              (레퍼런스 40% — 30~40%를 목표로)
  3. 해요체 꼬리(~니까요·~거든요·~는데요·~고요·~네요) ≥ 2%
  4. 질문(~까요?) ≥ 2%
  5. 같은 어미군 연속: ~니다 4문장 이상 연속 금지, ~었습니다/~였습니다/~했습니다 3연속 금지, ~죠 4연속 금지
  6. 속마음 대사·혼잣말(반말) 20분 편에 6개 이상 · 담화 표지(자/아니/즉/그런데 문제는/참고로/다만…) 15개 이상

결과: logs/style_check_<ep>.txt (+ 기준 미달은 logs/errors.txt 경고). 렌더는 멈추지 않는다.
  --strict 를 주면 기준 미달 때 exit 1 (대본 커밋 전 세션 점검용)

사용: python3 style_check.py <ep> [--strict]
      python3 style_check.py --file 아무파일.md   (레퍼런스·초안 텍스트 검사)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LIMITS = {
    "nida_max": 0.60,
    "jyo_min": 0.25,
    "yo_min": 0.02,
    "q_min": 0.02,
    "nida_run": 4,  # 이 이상 연속이면 경고
    "past_run": 3,
    "jyo_run": 4,
    "inner_min_per_20m": 6,
    "marker_min_per_20m": 15,
}

MARKERS = ["자 ", "자,", "아니 ", "아니,", "즉 ", "즉,", "그런데 문제는", "문제는", "참고로", "여담으로", "다만 ", "어쨌든", "그렇습니다",
           "결국 ", "한마디로", "쉽게 말해", "말하자면", "물론 ", "심지어", "게다가", "오히려", "아이러니하게도", "그러니까"]


def sentences_from_script(text: str):
    """make_board.py와 같은 방식: '## ' 막 아래 본문 줄을 . ? 뒤에서 자른다 (> 머리말·# 제목 제외)"""
    out = []
    parts = text.split("\n## ")
    body_parts = parts[1:] if len(parts) > 1 else parts
    for a in body_parts:
        for i, l in enumerate(a.split("\n")):
            if (len(parts) > 1 and i == 0) or not l.strip() or l.lstrip().startswith((">", "#", "|", "```")):
                continue
            out += [s for s in re.split(r"(?<=[.?!])\s+", l.strip()) if s]
    return out


def ending_class(s: str) -> str:
    t = re.sub(r"[\s.!…\"'”’」』)]+$", "", s.strip())
    q = t.endswith("?")
    t = t.rstrip("?").rstrip()
    # 따옴표로 시작하는 문장 = 사료 인용·대사
    if s.strip()[:1] in "\"“'‘「『":
        return "inner"
    if q:
        if re.search(r"(습니까|ㅂ니까|[가-힣]니까)$", t):
            return "q_nida"
        if re.search(r"(까요|나요|가요|ㄴ가요|죠|지요)$", t):
            return "q"
        return "inner_q" if re.search(r"(냐|니|지|까|야|어|아|나)$", t) else "q"
    if re.search(r"(었|았|였|했|겠)습니다$", t):
        return "past"
    if re.search(r"[가-힣]니다$", t):
        return "nida"
    if re.search(r"(죠|지요)$", t):
        return "jyo"
    if re.search(r"(니까요|거든요|는데요|ㄴ데요|던데요|고요|구요|네요|군요|어요|아요|해요|예요|이에요|래요|대요|세요|요)$", t):
        return "yo"
    if re.search(r"(다|어|아|야|지|자|라|냐|네|군|걸|잖아|거야|든|게)$", t):
        return "inner"  # 해라체·반말 = 사료 인용 또는 속마음 대사
    return "noun"  # 명사로 끝남 (… 바로 이순신의 함대.)


LABEL = {"nida": "~습니다·~입니다(현재·기타)", "past": "~었/였/했습니다(과거)", "jyo": "~죠", "yo": "해요체 꼬리(~니까요·~거든요 등)",
         "q": "질문(~까요?)", "q_nida": "질문(~습니까?)", "inner": "속마음·인용(~다·반말)", "inner_q": "속마음 질문(~냐?)", "noun": "명사로 끝남"}


def analyze(sents):
    cls = [ending_class(s) for s in sents]
    narr = [c for c in cls if c not in ("inner", "inner_q")]
    n = max(1, len(narr))
    cnt = {k: cls.count(k) for k in LABEL}
    nida = (cnt["nida"] + cnt["past"] + cnt["q_nida"]) / n
    jyo = cnt["jyo"] / n
    yo = cnt["yo"] / n
    qq = (cnt["q"] + cnt["q_nida"]) / n
    inner = cnt["inner"] + cnt["inner_q"]
    text = " ".join(sents)
    markers = sum(text.count(m) for m in MARKERS)
    # 연속 검사
    runs = []
    def scan(pred, limit, name):
        i = 0
        while i < len(cls):
            if pred(cls[i]):
                j = i
                while j < len(cls) and pred(cls[j]):
                    j += 1
                if j - i >= limit:
                    runs.append((name, i, j))
                i = j
            else:
                i += 1
    scan(lambda c: c in ("nida", "past", "q_nida"), LIMITS["nida_run"], f"~니다 {LIMITS['nida_run']}문장 이상 연속")
    scan(lambda c: c == "past", LIMITS["past_run"], f"~었/였/했습니다 {LIMITS['past_run']}연속")
    scan(lambda c: c == "jyo", LIMITS["jyo_run"], f"~죠 {LIMITS['jyo_run']}연속")
    return cls, cnt, dict(n=len(narr), nida=nida, jyo=jyo, yo=yo, q=qq, inner=inner, markers=markers), runs


def report(name, sents, minutes=None):
    cls, cnt, m, runs = analyze(sents)
    minutes = minutes or max(1.0, len("".join(sents)) / 7.6 / 60)  # 승현 v3 실측 약 7.6자/초
    scale = 20.0 / minutes
    fails = []
    if m["nida"] > LIMITS["nida_max"]:
        fails.append(f"~니다 비율 {m['nida']:.0%} (기준 {LIMITS['nida_max']:.0%} 이하)")
    if m["jyo"] < LIMITS["jyo_min"]:
        fails.append(f"~죠 비율 {m['jyo']:.0%} (기준 {LIMITS['jyo_min']:.0%} 이상)")
    if m["yo"] < LIMITS["yo_min"]:
        fails.append(f"해요체 꼬리 {m['yo']:.0%} (기준 {LIMITS['yo_min']:.0%} 이상 — ~니까요·~거든요·~는데요)")
    if m["q"] < LIMITS["q_min"]:
        fails.append(f"질문 {m['q']:.0%} (기준 {LIMITS['q_min']:.0%} 이상)")
    if m["inner"] * scale < LIMITS["inner_min_per_20m"]:
        fails.append(f"속마음 대사·인용 {m['inner']}개 (20분 환산 {LIMITS['inner_min_per_20m']}개 이상)")
    if m["markers"] * scale < LIMITS["marker_min_per_20m"]:
        fails.append(f"담화 표지(자·아니·즉·문제는·참고로…) {m['markers']}개 (20분 환산 {LIMITS['marker_min_per_20m']}개 이상)")
    nida_runs = [r for r in runs if r[0].startswith("~니다")]
    if len(nida_runs) > 3:
        fails.append(f"~니다 연속 구간 {len(nida_runs)}곳 (3곳 이하)")
    past_runs = [r for r in runs if r[0].startswith("~었")]
    if len(past_runs) > 3:
        fails.append(f"~었/였/했습니다 3연속 {len(past_runs)}곳 (3곳 이하)")
    lines = [f"# 말투 검사 — {name}", f"문장 {len(sents)} (나레이션 {m['n']} · 속마음/인용 {m['inner']}) · 추정 {minutes:.1f}분",
             "", "| 어미 | 개수 | 나레이션 대비 |", "|---|---|---|"]
    for k, lab in LABEL.items():
        lines.append(f"| {lab} | {cnt[k]} | {cnt[k] / max(1, m['n']):.0%} |")
    lines += ["", f"- ~니다 계열 {m['nida']:.0%} (목표 45~60% · 레퍼런스 약 45~55%)", f"- ~죠 {m['jyo']:.0%} (목표 25~40% · 레퍼런스 약 32~40%)",
              f"- 해요체 꼬리 {m['yo']:.0%} · 질문 {m['q']:.0%} · 담화 표지 {m['markers']}개", ""]
    lines.append("## 판정: " + ("통과 ✅" if not fails else f"기준 미달 {len(fails)}개 ⚠️"))
    lines += [f"- ⚠️ {f}" for f in fails]
    if runs:
        lines += ["", "## 고칠 곳 — 같은 어미가 이어지는 구간 (중간 문장을 ~죠·~니까요·질문·속마음 대사로 바꾸기)"]
        for nm, i, j in runs[:40]:
            lines.append(f"- [{nm}] 문장 {i + 1}~{j}: " + " / ".join(s[-18:] for s in sents[i:j]))
    return "\n".join(lines) + "\n", fails


def main(argv):
    strict = "--strict" in argv
    argv = [a for a in argv if a != "--strict"]
    if argv and argv[0] == "--file":
        p = Path(argv[1])
        txt, fails = report(p.name, sentences_from_script(p.read_text(encoding="utf-8")))
        print(txt)
        return 1 if (strict and fails) else 0
    ep = argv[0]
    p = ROOT / "episodes" / ep / "script.md"
    if not p.exists():
        print(f"[style] {p} 없음 — 건너뜀")
        return 0
    txt, fails = report(ep, sentences_from_script(p.read_text(encoding="utf-8")))
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    (logs / f"style_check_{ep}.txt").write_text(txt, encoding="utf-8")
    print(txt)
    if fails:
        try:
            sys.path.insert(0, str(Path(__file__).parent))
            from common import log_error

            log_error(f"{ep}: 말투 검사 기준 미달 {len(fails)}개 — {'; '.join(fails)[:400]} (logs/style_check_{ep}.txt)")
        except Exception:
            pass
    return 1 if (strict and fails) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
