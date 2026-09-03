# STAGE 3 적용 prompt — 새 세션에 그대로 입력

본 메시지를 새 Claude Code 세션에 그대로 붙여넣어 실행합니다. self-contained.

**전제**: Stage 1, Stage 2 가 완료되어 각 단계 산출 docx 가 생성되어 있다고 가정. 본 stage 는 마지막 polish.

3-stage 분할 결과의 마지막 stage. Minor 항목 적용. 양이 많을 수 있으므로 카테고리별 묶음 적용 권장.

---

## 사전 컨텍스트

- **점검 대상 docx (Stage 2 산출물)**: `{CURRENT_DOCX_PATH}`
- **현 버전**: `{CURRENT_VERSION}` (Stage 2 완료 후, 예: v195)
- **다음 버전**: `{NEXT_VERSION}` (예: v196)
- **이전 audit 디렉터리**: `{AUDIT_DIR}`
- **모드 (simjongseol 여부)**: `{IS_SIMJONGSEOL}` (true = `--simjongseol`, false = 일반 docx)
- **목표**: {STAGE_GOAL — "Minor {N}건 + polish" 같은 1줄}
- **항목 수**: {N_ITEMS}건

⚠ **Stage 1, 2 산출 docx 가 모두 존재하는지 사전 확인**. 둘 중 하나라도 부재 시 본 stage 중단.

---

## 적용할 항목 ({N_ITEMS}건)

{ITEMS — 본 stage 의 항목 enumerate. Minor 는 양이 많으므로 아래 카테고리별 묶음 형식 권장.}

### 카테고리 A — 한국어 문체 polish

다음 패턴들 일괄 적용 (정규식 치환 가능):

#### A.1 외국어/약어 + 조사 공백 제거

위치 list (P 번호 + 현재 텍스트 ≤15 단어 + replacement):

- `[P006]` "envelope 는 ..." → "envelope는 ..."
- `[P024]` "PET 라는 ..." → "PET이라는 ..."
- ... ({모든 K-m1 항목})

#### A.2 닫는 괄호 + 조사 공백 제거

- `[P019]` "(2020) 의 ..." → "(2020)의 ..."
- ... ({모든 K-m2 항목})

#### A.3 띄어쓰기

- `[P088]` "세가지" → "세 가지"
- ... 

### 카테고리 B — 약어 풀이 추가

- `[P083]` `LCA` → `LCA(Life Cycle Assessment)` 첫 등장 위치 풀이
- `[P085]` `GMO` → `GMO(Genetically Modified Organism)` 첫 등장
- ... ({모든 T-m1~m{N} 항목})

### 카테고리 C — 단위·표기 일관화

- "50일" / "50 d" 혼용 → 통일 (본문 "일", 표 "d" + 캡션 명기 권장)
- "약 9%" / "~9%" 혼용 → 통일
- ... ({모든 T-m 단위 항목})

### 카테고리 D — 인용 호출 형식

- L89 "Scally[7]·Chen[11]·Ji[12]" → "Scally 등[7]·Chen 등[11]·Ji 등[12]"
- ... ({모든 A-m 호출 형식 항목})

### 카테고리 E — Figure/Table 가독성

- `[Fig.1 캡션]` 패널 구조 명시 (좌: ..., 우: ...)
- `[Fig.5 캡션]` 축 라벨 명시
- ... ({모든 F-m 항목})

### 카테고리 F — 수치 표기 polish

- `[P012]` "10 h" vs `[P034]` "9.3 h" → 9.3 h 로 통일
- ... ({모든 M-m 항목})

### 카테고리 G — ACS Minor

- `[ref 6]` Royer advance online 라벨 "Articles ASAP" 명시
- `[ref 22]` ChemAnalyst Publisher/Location 행 추가 (선택)
- ... ({모든 A-m ACS 항목})

---

## 작업 순서

STAGE1_PROMPT.md §1~§6 과 동일 + 다음 변경점:

### 1. 카테고리별 묶음 patch

각 카테고리를 별도 patch function 으로 분리:

```python
def apply_korean_style(doc):
    """카테고리 A 일괄 적용"""
    edits = 0
    for p in doc.paragraphs:
        # 외국어+조사 공백 제거 (정규식)
        for run in p.runs:
            new_text = re.sub(
                r'([A-Za-z0-9\]\)%])\s+(는|은|를|을|이|가|에|의|로|으로|와|과|도|만|에서|에게|부터|까지)',
                r'\1\2',
                run.text
            )
            if new_text != run.text:
                run.text = new_text
                edits += 1
    return edits

def apply_abbreviation_definitions(doc):
    """카테고리 B"""
    edits = 0
    # 첫 등장 위치 grep → 풀이 추가
    ...
    return edits

# ...

for fn in [apply_korean_style, apply_abbreviation_definitions, ...]:
    n = fn(d)
    print(f"  {fn.__name__}: {n} edits")
```

### 2. needle 확인은 spot check

Minor 양이 많아 needle 일일이 검증하기보다 카테고리별 spot check (각 카테고리에서 3-5 개 무작위 선택해 검증):

```python
spot_needles = {
    "korean_style": ["envelope는", "PET이라는", "세 가지"],
    "abbrev_def": ["LCA(Life Cycle Assessment)", "GMO(Genetically Modified Organism)"],
    "citation_form": ["Scally 등[7]", "Chen 등[11]"],
    # ...
}

for cat, needles in spot_needles.items():
    print(f"{cat}:")
    for needle in needles:
        ok = needle in text_all
        print(f"  {'✓' if ok else '✗'} {needle!r}")
```

### 3. Stage 1, 2 회귀 방지 확인

Stage 3 가 Stage 1, 2 의 needle 들을 덮어쓰지 않았는지 (예: 학명 이탤릭 일괄 적용 후 Stage 1 의 균주명 수정이 살아있는지) 확인:

```python
stage12_needles = [{STAGE1_NEEDLES + STAGE2_NEEDLES}]

regressions = []
for needle in stage12_needles:
    if needle not in text_all:
        regressions.append(needle)

if regressions:
    print(f"⚠ REGRESSION: {len(regressions)} needles missing")
    for n in regressions:
        print(f"  - {n!r}")
else:
    print(f"✓ all {len(stage12_needles)} Stage 1+2 needles preserved")
```

### 4. 회귀 검사

Stage 3 는 **마지막 stage 이므로 검증 토큰(=`--check`) 을 쓰지 않고 아래 명령을 인라인으로 직접 실행**한다 (모드에 맞게 ①/② 중 하나).

① `--simjongseol`: `python {DOCX_DIR}/scripts/snapshot.py {NEXT_VERSION} --all`

(Stage 3 는 마지막 단계이므로 `--check` 가 아니라 `--all` 고정 — milestone 산출물 생성)

② 일반: `python {{SKILL_DIR}}\scripts\probe_template.py "{NEW_DOCX_PATH}" --audit-dir "{AUDIT_DIR}/verify_stage3"`

---

## 롤백 조건

STAGE1_PROMPT.md 와 동일 + Stage 1+2 needle preservation 검사 추가.

---

## 완료 보고

Stage 3 가 마지막 단계. 완료 후 다음을 보고:

- 적용된 카테고리 수 + 각 카테고리 edit count
- spot check 결과
- Stage 1+2 회귀 방지 결과
- 회귀 검사 결과 (snapshot.py --all 산출물 경로)
- 새 docx 경로 + 이전 버전과의 diff 통계 (paragraph 변경 수 등)

본 최종 docx 가 출판 가능 상태.
