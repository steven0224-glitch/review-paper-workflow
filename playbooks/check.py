#!/usr/bin/env python3
"""반복 결함 결정론적 스캐너.

263개 트랙 이력 분석 결과, 같은 결함이 최대 14회까지 재발했다. 원인은 규칙의 부재가
아니라 **검사의 부재**였다 — 조사 띄어쓰기 규칙은 ai_isms_ko.md 에 표까지 갖춰 있었는데도
9회 재발했다. 이 스크립트는 그 규칙들을 "매칭 0건" 으로 판정 가능한 형태로 옮긴 것이다.

사용:
    python playbooks/check.py <fulltext.md>            # 전체 검사
    python playbooks/check.py <fulltext.md> --axis K   # 특정 축만
    python playbooks/check.py <fulltext.md> --json     # 기계 판독용
    python playbooks/check.py --selftest               # 규칙 자체 검증

fulltext.md 는 paper-final-check §1.3 산출물. 없으면 먼저 생성할 것.
종료코드: 0 = 전부 통과, 1 = 위반 있음, 2 = 실행 오류.

stdlib 만 사용한다.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ── 조사 목록 (받침 유무 양쪽) ──────────────────────────────────────────────
JOSA = (
    "은|는|이|가|을|를|의|에|에서|에게|와|과|로|으로|도|만|부터|까지|보다|"
    "이나|나|이라|라|으로써|로써|으로서|로서|이며|며|이고|고"
)

# ── 재발 감시 목록 ──────────────────────────────────────────────────────────
# 트랙 이력에서 실제로 여러 번 뒤집힌 값들. 등장 자체가 죄는 아니고,
# **한 문서 안에 변형이 2종 이상 나타나면** 그때가 재발이다.
WATCHLIST = [
    {
        "id": "royer-ldopa",
        "desc": "Royer L-DOPA titer — 14회 재발, 34버전 생존한 최악의 항목",
        "variants": [r"25\.3\s*mM", r"25\.4\s*mM", r"25\.98"],
        "note": "PDF 원문은 25.3. 25.4/25.98 은 파생·반올림 값이므로 산식과 함께 병기할 것.",
    },
    {
        "id": "royer-mmol",
        "desc": "Royer 분모 mmol — 1.577 vs 1.50 vs 1.31 vs 1.30",
        "variants": [r"1\.577", r"1\.50\b", r"1\.31\b", r"1\.30\b"],
        "note": "v224 에서 1.30 으로 정합. 다른 값이 함께 보이면 분모 정의를 확인할 것.",
    },
    {
        "id": "kim-pmma",
        "desc": "Kim PMMA — 90.6(비촉매)과 90.9(HMCM-22 촉매)의 조건 혼동",
        # 두 값은 원논문 Table(p.9)에 모두 실재하는 **다른 조건**의 값이다. 공존은 정상이며,
        # 위험한 것은 조건 라벨이 뒤바뀌는 것뿐이다. 그래서 역배정만 직접 겨냥한다.
        # (2026-07-20: 값 공존을 위반으로 보던 초기 규칙이 오탐을 냈고, 그대로 "통일"했다면
        #  맞던 값을 틀리게 바꿀 뻔했다 — OPEN_ITEMS.md §2.2 참조)
        # 문자 클래스에서 괄호를 제외하는 것이 핵심 — 괄호 안 병기
        # (`90.9%(비촉매+플라즈마 90.6%, …)`)는 조건을 정확히 구분한 정상 서술이다.
        "variants": [
            r"비촉매[^.\n()（）]{0,30}90\.9",
            r"90\.9[^.\n()（）]{0,20}비촉매",
            r"HMCM-22[^.\n()（）]{0,30}90\.6",
            r"촉매\s*(?:도입|조건)[^.\n()（）]{0,20}90\.6",
        ],
        "single_hit_is_violation": True,
        "note": "원논문 Table p.9 — Ex3(플라즈마+비촉매)=90.6%, Ap3(플라즈마+HMCM-22)=90.9%, "
                "Ap1(HY)=90.7%, Ap2(HZSM-5)=89.1%. 조건이 뒤바뀌면 위반이다. "
                "abstract 만 보고 판정하지 말 것 — reverify A-21 오판의 원인.",
    },
    {
        "id": "onoo-lifetime",
        "desc": "ONOO⁻ 수명 — 10⁻³ ↔ 10⁻⁷ 3방향 왕복",
        "variants": [r"10⁻³", r"10\^-3", r"10⁻⁷", r"10\^-7", r"수십\s*ms"],
        "note": "최종 확정 = 10⁻⁷ s ~ 1 s. 10⁻³ 이 보이면 v130 시절 값이 되살아난 것.",
    },
    {
        "id": "pet-crystallinity",
        "desc": "PET 결정도 — 30–40% / 30–50% / 40 / 50%",
        "variants": [r"30[–\-~]40\s*%", r"30[–\-~]50\s*%"],
        "note": "v136 에서 30–40% 로 확정.",
    },
    {
        "id": "chen-od",
        "desc": "Chen biofilm OD — PS/HDPE 값 swap 왕복 (수정이 오류를 주입한 사례)",
        # 두 값의 공존은 정상이다. 위험한 것은 배정이 뒤바뀌는 것인데 정규식으로는
        # 판정할 수 없다 — 그래서 값이 아니라 **잘못된 배정 패턴**만 직접 겨냥한다.
        "variants": [r"HDPE[^.\n]{0,40}0\.56", r"PS[^.\n]{0,40}0\.19"],
        "single_hit_is_violation": True,
        "note": "PDF 본문·Fig.1 기준 PS=0.56, HDPE=0.19. 역배정이 보이면 v145 오류가 되살아난 것 "
                "(abstract 만 swap 형태이므로 abstract 를 근거로 삼지 말 것).",
    },
]

# ── 규칙 정의 ───────────────────────────────────────────────────────────────
# axis: paper-final-check 8축 코드 (K/F/L/P/S/T/A/M)
# kind: "zero" = 매칭 0건이어야 통과 · "count" = 임계 초과 시 위반 · "custom" = 전용 함수


def _strip_code_and_tables(text: str) -> str:
    """표 덤프·코드블록을 제거해 산문만 남긴다 (오탐 억제)."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("|")]
    return "\n".join(lines)


def _sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?。])\s+|(?<=다\.)\s+|\n{2,}", text)
    return [p.strip() for p in parts if p.strip()]


def rule_josa_spacing(text: str) -> list[dict]:
    """규칙 1 — 영문·숫자·닫는괄호 뒤 조사는 붙여 쓴다. 9회 재발한 1위 항목."""
    pat = re.compile(rf"[A-Za-z0-9%\)\]]\s+({JOSA})\b")
    return [
        {"match": m.group(0).replace("\n", " "), "pos": m.start()}
        for m in pat.finditer(text)
    ]


def rule_callout_style(text: str) -> list[dict]:
    """규칙 5 — 본문 콜아웃은 `Fig. N` 정자 하나로 통일."""
    out = []
    for pat, label in (
        (r"\bFig\s+\d", "Fig N (마침표 없음)"),
        (r"\bFig\.\d", "Fig.N (공백 없음)"),
        (r"그림\s*\d", "그림 N (한글 표기)"),
        (r"\bFigure\s+\d", "Figure N (풀네임 혼용)"),
        (r"\bTable\s*\.\s*\d", "Table. N (불필요한 마침표)"),
    ):
        for m in re.finditer(pat, text):
            out.append({"match": m.group(0), "pos": m.start(), "why": label})
    return out


def rule_approx_marker(text: str) -> list[dict]:
    """규칙 17 — 산문 내 근삿값 마커는 '약' 으로 통일. ~ 와 ≈ 는 수식·범위 전용."""
    prose = _strip_code_and_tables(text)
    out = []
    for m in re.finditer(r"[≈∼]\s*\d|(?<![\d\-–])~\s*\d", prose):
        out.append({"match": m.group(0), "pos": m.start()})
    return out


def rule_long_sentence(text: str, limit: int = 200) -> list[dict]:
    """규칙 2 — 문장 200자 초과 금지. 만연체는 5회 재발."""
    out = []
    for s in _sentences(_strip_code_and_tables(text)):
        if len(s) > limit:
            out.append({"match": s[:60] + "…", "len": len(s)})
    return out


def rule_self_reference(text: str, total_limit: int = 10) -> list[dict]:
    """규칙 3 — '본 리뷰/본 종설/본 절' 자기언급 총량 제한. 7회 재발 + AI tell."""
    pat = re.compile(r"본\s*(리뷰|종설|절|연구|장|고)")
    hits = list(pat.finditer(text))
    out = []
    if len(hits) > total_limit:
        out.append(
            {
                "match": f"자기언급 총 {len(hits)}회 (한도 {total_limit})",
                "detail": ", ".join(sorted({h.group(0) for h in hits})),
            }
        )
    # 한 단락 2회 이상
    for i, para in enumerate(text.split("\n\n")):
        n = len(pat.findall(para))
        if n >= 2:
            out.append({"match": f"단락 {i}: 자기언급 {n}회", "detail": para[:60] + "…"})
    return out


def rule_figure_prose_callout(text: str) -> list[dict]:
    """규칙 4 — 모든 Figure/Table 은 본문 산문에서 최소 1회 호출. 4회 재발.

    Fig 과 Table 은 번호 공간이 분리돼 있으므로(Fig.2 와 Table 2 는 별개) 종류별로 대조한다.
    """
    captions: dict[tuple[str, str], None] = {}
    for m in re.finditer(r"^\s*(Fig\.?|Figure|Table|표|그림)\s*(\d+)", text, re.M):
        kind = "T" if m.group(1) in ("Table", "표") else "F"
        captions[(kind, m.group(2))] = None

    out = []
    for kind, num in sorted(captions, key=lambda k: (k[0], int(k[1]))):
        label = "Table" if kind == "T" else "Fig."
        # 캡션 줄을 제거한 나머지가 본문
        body = re.sub(r"^\s*(?:Fig\.?|Figure|Table|표|그림)\s*\d+.*$", "", text, flags=re.M)
        if kind == "T":
            found = re.search(rf"(?:Table|표)\s*{num}\b", body)
        else:
            found = re.search(rf"(?:Fig\.?|Figure|그림)\s*{num}\b", body)
        if not found:
            out.append({"match": f"{label} {num} — 캡션은 있으나 본문 산문 호출 없음"})
    return out


def rule_bracket_space(text: str) -> list[dict]:
    """규칙 A — 본문 중 인용 대괄호 앞 공백·DOI 콜론 공백. v208/v223 재발.

    참고문헌 목록의 행두 `[N]` 은 정상 표기이므로 제외한다 — 이 구분을 안 하면
    48건 중 대부분이 오탐이 되어 검사 자체가 무시당한다.
    """
    out = []
    for m in re.finditer(r"(?<=\S)[ \t]+\[\d+[\],]", text):
        line_start = text.rfind("\n", 0, m.start()) + 1
        prefix = text[line_start:m.start()].strip()
        if not prefix:            # 행두 → 참고문헌 항목
            continue
        if re.match(r"^\[\d+\]", prefix):   # 이미 [N] 로 시작하는 참고문헌 줄
            continue
        out.append({"match": repr(m.group(0)), "pos": m.start(), "why": "본문 인용 대괄호 앞 공백"})
    for m in re.finditer(r"[Dd][Oo][Ii]\s*:\s{2,}", text):
        out.append({"match": repr(m.group(0)), "pos": m.start(), "why": "DOI 콜론 뒤 과다 공백"})
    return out


def rule_watchlist(text: str) -> list[dict]:
    """규칙 18 — 재발 이력이 있는 정량값의 변형 공존 감시.

    기본 판정은 "변형 2종 이상 공존". 다만 값 자체가 아니라 잘못된 배정을 겨냥한
    항목(`single_hit_is_violation`)은 1건만 걸려도 위반이다.
    """
    out = []
    for item in WATCHLIST:
        found = []
        for pat in item["variants"]:
            n = len(re.findall(pat, text))
            if n:
                found.append((pat, n))
        threshold = 1 if item.get("single_hit_is_violation") else 2
        if len(found) >= threshold:
            kind = "역배정 감지" if item.get("single_hit_is_violation") else f"변형 {len(found)}종 공존"
            out.append(
                {
                    "match": f"[{item['id']}] {kind} — {item['desc']}",
                    "detail": " / ".join(f"{p}×{n}" for p, n in found),
                    "note": item["note"],
                }
            )
    return out


def rule_anchor_count(text: str) -> list[dict]:
    """규칙 9 — anchor·축 개수 표현이 문서 전체에서 단일해야 한다. 7회 재발.

    ref 인용 `[N]` 이 바로 앞에 붙은 숫자는 개수 표현이 아니므로 제외한다.
    `N축` 도 복합어(`6축 레이더`)와 개수 진술을 구분하기 위해 수사 형태만 센다.
    """
    out = []

    def _tally(pattern: str, group: int = 1) -> dict[str, int]:
        d: dict[str, int] = {}
        for m in re.finditer(pattern, text, re.I):
            # 직전이 ref 대괄호면 인용 번호다
            before = text[max(0, m.start() - 3):m.start()]
            if "]" in before or "[" in before:
                continue
            key = m.group(group)
            d[key] = d.get(key, 0) + 1
        return d

    anchors = _tally(r"(\d+)\s*(?:개|건)?\s*(?:anchor|앵커)")
    anchors.update(_tally(r"(?:anchor|앵커)\s*(\d+)\s*(?:개|건)"))
    if len(anchors) >= 2:
        out.append(
            {
                "match": f"anchor 개수 표현 불일치: {dict(sorted(anchors.items()))}",
                "note": "v208 에서 Abstract 'anchor 4건' vs §5 '3 anchor' 로 적발된 유형. "
                        "ref 번호가 섞였을 수 있으니 원문 위치를 확인할 것.",
            }
        )

    # 개수 진술로 읽히는 축 표현만 (숫자+축 뒤에 조사·공백이 오는 형태)
    axis = _tally(r"(\d+)\s*축(?=[\s의을를은는이가로,.]|$)")
    if len(axis) >= 2:
        dominant = max(axis.values())
        minor = {k: v for k, v in axis.items() if v < dominant}
        out.append(
            {
                "match": f"축 개수 표현 불일치: {dict(sorted(axis.items()))} "
                         f"(소수파 {sorted(minor)} 확인 필요)",
                "note": "6축 rubric ↔ Abstract 매핑 혼재가 v203a~v229 미해결 항목. "
                        "rubric 축 수와 Abstract 기여 축 수는 다를 수 있으니 의도된 차이인지 확인.",
            }
        )
    return out


RULES = [
    {"id": 1, "axis": "K", "name": "조사 띄어쓰기", "fn": rule_josa_spacing,
     "why": "9회 재발 — 규칙은 ai_isms_ko.md 에 있었으나 검사가 없었다"},
    {"id": 2, "axis": "K", "name": "문장 200자 초과", "fn": rule_long_sentence,
     "why": "만연체 5회 재발 (최대 캡션 1,079자)"},
    {"id": 3, "axis": "K", "name": "자기언급 과잉", "fn": rule_self_reference,
     "why": "7회 재발 + 카피킬러 AI작성률 29% 의 주요 원인"},
    {"id": 4, "axis": "F", "name": "도표 본문 호출 부재", "fn": rule_figure_prose_callout,
     "why": "4회 재발 — Table 4·Fig.5·Fig.7 이 캡션 단독으로 존재했다"},
    {"id": 5, "axis": "F", "name": "콜아웃 표기 흔들림", "fn": rule_callout_style,
     "why": "Fig 4 / Fig.5 / 그림 1 혼재"},
    {"id": 9, "axis": "L", "name": "anchor·축 개수 자기모순", "fn": rule_anchor_count,
     "why": "7회 재발 — v229 까지 미해결"},
    {"id": 17, "axis": "T", "name": "근삿값 마커 혼용", "fn": rule_approx_marker,
     "why": "약 48회 / ~ 16회 / ≈ 10회 공존이 적발됨"},
    {"id": 18, "axis": "M", "name": "재발 정량값 변형 공존", "fn": rule_watchlist,
     "why": "Royer L-DOPA 14회 재발, 34버전 생존"},
    {"id": 24, "axis": "A", "name": "인용 대괄호·DOI 공백", "fn": rule_bracket_space,
     "why": "v208 DOI 콜론 25건, v223 대괄호 13건"},
]


def run(text: str, axis: str | None = None) -> tuple[list[dict], int]:
    results = []
    violations = 0
    for rule in RULES:
        if axis and rule["axis"] != axis:
            continue
        hits = rule["fn"](text)
        results.append({**{k: rule[k] for k in ("id", "axis", "name", "why")},
                        "hits": hits, "n": len(hits)})
        violations += len(hits)
    return results, violations


def selftest() -> int:
    """규칙이 실제로 발동하는지 확인 — 죽은 검사가 배포되는 것을 막는다."""
    cases = [
        ("PET 를 분해한다", rule_josa_spacing, 1, "영문+공백+조사"),
        ("PET를 분해한다", rule_josa_spacing, 0, "정상 표기"),
        ("Fig 4 에서", rule_callout_style, 1, "마침표 없는 콜아웃"),
        ("Fig. 4 에서", rule_callout_style, 0, "정자 표기"),
        ("농도는 ~ 5 mM", rule_approx_marker, 1, "산문 내 틸드"),
        ("본 리뷰는 " * 12, rule_self_reference, 1, "자기언급 12회 (한도 초과)"),
        ("25.3 mM 과 25.4 mM 이 함께", rule_watchlist, 1, "Royer 변형 공존"),
        ("비촉매 조건에서 90.9%로 상승", rule_watchlist, 1, "Kim 조건 역배정"),
        ("anchor 4건 … 3 anchor", rule_anchor_count, 1, "anchor 개수 불일치"),
    ]
    failed = 0
    for text, fn, expect_min, desc in cases:
        got = len(fn(text))
        ok = (got >= expect_min) if expect_min else (got == 0)
        print(f"  {'ok  ' if ok else 'FAIL'} {desc:32s} 기대 {expect_min}, 실제 {got}")
        if not ok:
            failed += 1
    print(f"\nselftest: {len(cases) - failed}/{len(cases)} 통과")
    return 1 if failed else 0


def main() -> int:
    p = argparse.ArgumentParser(description="반복 결함 결정론적 스캐너")
    p.add_argument("fulltext", nargs="?", help="paper-final-check 산출 fulltext.md")
    p.add_argument("--axis", choices=list("KFLPSTAM"), help="특정 축만 검사")
    p.add_argument("--json", action="store_true", help="JSON 출력")
    p.add_argument("--selftest", action="store_true", help="규칙 자체 검증")
    p.add_argument("--max-show", type=int, default=8, help="규칙당 표시할 최대 건수")
    args = p.parse_args()

    if args.selftest:
        return selftest()
    if not args.fulltext:
        p.error("fulltext.md 경로가 필요하다 (또는 --selftest)")

    path = Path(args.fulltext)
    if not path.exists():
        print(f"[check] 파일 없음: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8", errors="replace")

    results, violations = run(text, args.axis)

    if args.json:
        print(json.dumps({"violations": violations, "rules": results},
                         ensure_ascii=False, indent=1))
        return 1 if violations else 0

    print(f"검사 대상: {path.name}  ({len(text):,}자)\n")
    for r in results:
        mark = "PASS" if r["n"] == 0 else "FAIL"
        print(f"[{mark}] 규칙 {r['id']:2d} [{r['axis']}] {r['name']} — {r['n']}건")
        if r["n"]:
            print(f"       사유: {r['why']}")
            for h in r["hits"][: args.max_show]:
                extra = h.get("why") or h.get("detail") or ""
                print(f"       · {h['match']}" + (f"  ({extra})" if extra else ""))
            if r["n"] > args.max_show:
                print(f"       … 외 {r['n'] - args.max_show}건")
            if r["hits"] and r["hits"][0].get("note"):
                print(f"       ⚠ {r['hits'][0]['note']}")
        print()

    print("─" * 64)
    if violations:
        print(f"위반 총 {violations}건. 규칙별 근거는 playbooks/RULES.md 참조.")
    else:
        print("전 규칙 통과. (자동 검사 가능한 항목에 한함 — 나머지는 8축 감사가 본다)")
    return 1 if violations else 0


if __name__ == "__main__":
    raise SystemExit(main())
