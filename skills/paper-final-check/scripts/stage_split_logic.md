# 단계 분할 로직

8개 에이전트 보고서 통합 → Critical/Major/Minor 합산 → 사용자에 단계 분할 prompt 산출.

---

## 1. 분기 규칙

```
N_critical  = sum(보고서별 Critical 건수)
N_major     = sum(보고서별 Major 건수)
N_minor     = sum(보고서별 Minor 건수)
N_heavy     = N_critical + N_major   (Info 불포함 — N_info 는 산입 안 함, 아래 주석 참조)
```

**평가 순서 (위에서 첫 매치 즉시 반환 — 아래 행들은 상호배타가 아니므로 반드시 이 순서로 적용):**

```
1. N_critical == 0 and N_major == 0        → 0-stage (STAGE 미생성, PROFESSOR_EVAL 만)
2. N_critical == 0 and N_major <= 3        → 1-stage (Major+Minor 한 stage, 가벼움)
3. N_critical >= 7                         → 3-stage 강제
4. N_heavy (= N_critical + N_major) <= 8   → 2-stage
5. else (N_heavy >= 9)                     → 3-stage
```

| 순서 | 조건 | 분할 결과 |
|------|------|----------|
| 1 | `N_critical == 0 and N_major == 0` | **0-stage** (수정 불필요). PROFESSOR_EVAL.md 만 생성, STAGE prompt 미생성. 사용자에 "출간 직전 단계 완성도" 보고 |
| 2 | `N_critical == 0 and N_major <= 3` | **1-stage**: Major+Minor 한 stage (가벼움) |
| 3 | `N_critical >= 7` | **3-stage 강제**: Stage1=Critical, Stage2=Major, Stage3=Minor |
| 4 | `N_heavy <= 8` | **2-stage**: Stage1=Critical+Major (가벼움), Stage2=Minor |
| 5 | `N_heavy >= 9` (else) | **3-stage**: Stage1=Critical, Stage2=Major, Stage3=Minor |

표는 위에서부터 평가하여 **첫 매치 행에서 즉시 멈춘다**. 예: (Crit=7, Major=0) 은 순서 3 에서 3-stage 강제로 확정되고 순서 4 (`N_heavy<=8`) 는 평가하지 않는다.

`N_info`: CONFIRMED-Info 항목 건수. **stage 분할 산입 대상 아님** — STAGE prompt 에서 제외하고 보고서(관찰)에만 기재한다. N_heavy 정의에 Info 는 포함되지 않는다.

---

## 2. Stage 내 항목 정렬 순서

각 stage 안 항목은 다음 순서로 정렬:

1. **타입**: Critical → Major → Minor (단계가 mixed 일 때)
2. **prefix**: K, F, L, P, S, T, A, M (agent 순서)
3. **항목 번호**: C1, C2, ..., M1, M2, ..., m1, m2

이렇게 정렬해야 STAGE prompt 의 "적용할 항목 enumerate" 가 일관된 순서로 사용자에 제시됨.

---

## 3. STAGE prompt 내용 채우기

각 STAGE prompt 는 `templates/STAGE{N}_PROMPT.md` 템플릿을 토대로 다음을 채워 write. **템플릿 내 `{{SKILL_DIR}}` 토큰은 현재 머신의 절대 스킬 경로로 치환해 기록**한다 (STAGE prompt 는 새 세션에 붙여넣어 실행되며 그쪽엔 치환 로직이 없으므로 경로가 concrete 여야 한다):

> ⚠ **본 표는 stage-결정 대표 토큰 — 각 `STAGE{N}_PROMPT.md` 가 사용하는 모든 `{TOKEN}` 을 메인스레드가 빠짐없이 치환해야 한다 (미치환 `{TOKEN}` 누출 금지).** write 직전 해당 STAGE 템플릿을 grep (`\{[^}]+\}` — 공백·`+` 포함 복합 placeholder 까지 포착. 예: `{STAGE1_NEEDLES + STAGE2_NEEDLES}`) 하여 잔존 토큰이 없는지 확인할 것. **단, 다음 inert 토큰은 prose/예시/코드골격용 리터럴이므로 치환 대상에서 제외(화이트리스트)**: STAGE1 의 `{ID}`·`{DST}`, STAGE3 의 `{N}` (예시·코드골격 placeholder — 실제 값 없음). 아래 표는 권위 목록이 아니라 stage 분기에 직접 쓰이는 핵심 토큰의 의미 설명이다.

| 변수 | 채울 내용 |
|------|----------|
| `{{SKILL_DIR}}` | 이 스킬 루트 절대경로 (STAGE prompt 는 새 세션에 붙여넣어 실행되며 그쪽엔 치환 로직이 없으므로 concrete 필수) |
| `{DOCX_PATH}` | 점검 대상 docx 절대경로 |
| `{DOCX_DIR}` | `{DOCX_PATH}` 의 디렉터리 (CLAUDE.md·tracks·scripts 의 부모) |
| `{AUDIT_DIR}` | 본 audit 디렉터리 절대경로 |
| `{CURRENT_VERSION}` | `--simjongseol` 시 현 docx 버전 (예: v193). 일반 docx 면 미사용 |
| `{NEXT_VERSION}` | `--simjongseol` 모드에서 v{N+1}. 일반 docx 면 patched basename |
| `{ORIG_BASENAME}` | 일반 docx 모드의 원본 docx basename (확장자 제외). `--simjongseol` 면 미사용 |
| `{NEW_DOCX_PATH}` | patch 산출 docx 의 절대경로 (= patch script 의 DST) |
| `{CURRENT_DOCX_PATH}` | (STAGE3) 직전 stage 산출 docx 절대경로 (= 이번 stage 의 SRC) |
| `{IS_SIMJONGSEOL}` | true/false. 조건부 섹션 활성화 |
| `{ITEMS}` | 본 stage 의 항목 enumerate. 각 항목 다음 형식:<br>`### {prefix-id}. {title}` `**위치**: ...` `**현재**: ...` `**권고**: ...` `**근거**: ...` |
| `{NEEDLE_LIST}` | `{ITEMS}` 각 항목의 **현재(verbatim) needle** 들의 Python list literal. `{ITEMS}` 에서 도출 — 비우면 STAGE1 §2 사전 needle 확인이 공허 통과 |
| `{REPLACEMENT_NEEDLE_LIST}` | `{ITEMS}` 각 항목의 **replacement needle** 들의 Python list literal. `{ITEMS}` 에서 도출 — 비우면 STAGE1 §5.1 사후 검증이 공허 통과 |
| `{STAGE1_REPLACEMENT_NEEDLES}` | (STAGE2) 직전 Stage 1 의 §5.1 replacement needle list 직렬화. Stage 1 산출 needle 들이 Stage 2 패치 후에도 살아있는지 회귀 확인용 |
| `{STAGE1_NEEDLES + STAGE2_NEEDLES}` | (STAGE3) Stage 1+2 누적 replacement needle list 직렬화. 회귀 needle 토큰은 직전 stage 들이 산출한 needle list 를 그대로 직렬화한다 |
| `{N_ITEMS}` | 본 stage 항목 수 |
| `{STAGE_GOAL}` | "Critical 결함 6건 모두 해결" 같은 짧은 목표 |
| `{VERIFY_CMD}` | `--simjongseol` 시 `python scripts/snapshot.py v{N+1} --check`. 일반 docx 면 `python probe_template.py <next.docx> --audit-dir <verify_dir>`. **`--check` 는 STAGE1·2 용이며, STAGE3(마지막 stage)은 이 토큰을 쓰지 않고 `--all` 을 인라인으로 직접 기재한다 (milestone 산출물 생성).** |

---

## 4. AskUserQuestion 형식

분할 결정 후 사용자에 다음 형식으로 질문:

```
점검 결과:
- Critical: {N_critical}건
- Major: {N_major}건
- Minor: {N_minor}건

PROFESSOR_EVAL.md 평가: {grade_summary}

권고: {N}-stage 분할
- Stage 1: {summary_1} ({n_1}건)
- Stage 2: {summary_2} ({n_2}건)
{- Stage 3: ... ({n_3}건)}

적용 범위를 어떻게 할까요?
- [이대로 적용 (권고)]
- [Stage 1만 우선]
- [수동 분할 다시 조정]
```

승인 후 STAGE prompt 파일들 write. 사용자가 "Stage 1만 우선" 선택 시 Stage 1 prompt 만 write, 나머지는 미생성 (필요 시 사후 호출 가능).

---

## 5. 분할 결정 예시

### 예시 A — 가벼운 점검

- Critical 2건, Major 4건, Minor 8건
- N_heavy = 6 ≤ 8 → **2-stage**
- Stage 1: 6건 (Critical+Major)
- Stage 2: 8건 (Minor)

### 예시 B — 표준 점검 (v191 사례)

- Critical 6건, Major 11건, Minor ~30건
- N_critical < 7, N_heavy = 17 ≥ 9 → **3-stage**
- Stage 1: 6건 (Critical)
- Stage 2: 11건 (Major)
- Stage 3: ~30건 (Minor — 카테고리별 압축 가능)

### 예시 C — 매우 무거운 점검

- Critical 8건, Major 14건, Minor 40건
- N_critical ≥ 7 → **3-stage 강제**
- Stage 1: 8건 Critical (별도 stage 강제)
- Stage 2: 14건 Major
- Stage 3: 40건 Minor

### 예시 D — 출간 직전 (v148 사례)

- Critical 1건, Major 4건, Minor 12건
- N_heavy = 5 ≤ 8 → **2-stage**
- Stage 1: 5건
- Stage 2: 12건

### 예시 E — 완성도 매우 높음

- Critical 0건, Major 0건, Minor 5건
- N_critical+N_major = 0 → **0-stage**
- STAGE prompt 미생성. PROFESSOR_EVAL.md 만. 사용자에 "출간 가능 상태" 보고

---

## 6. patch script 생성 가이드 (STAGE prompt 안)

STAGE prompt 가 새 세션에서 실행될 때 patch script 작성 가이드:

### A. `--simjongseol` 모드

```python
# patch_v{N}_to_v{N+1}.py
import sys, io, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = glob.glob(os.path.join(PROJ, '*v{N}.docx'))[0]
dst = os.path.join(PROJ, '*v{N+1}.docx 의 적절한 basename')

with open(src, 'rb') as f:
    data = f.read()
d = Document(io.BytesIO(data))

# === edits ===
for p in d.paragraphs:
    if "needle text" in p.text:
        # run-level edit
        ...

d.save(dst)
print(f"Saved: {dst}")
```

그리고 `tracks/track_{ID}_{slug}.json` 신규 작성. **`target_version: "v{N+1}"` 필드 필수**:

```json
{
  "track_id": "...",
  "target_version": "v{N+1}",
  "paragraph_edits": [
    {"needle": "...", "replacement": "...", "rationale": "..."}
  ],
  "refs": [],
  "tables": []
}
```

### B. 일반 docx 모드

```python
# patch.py — basename_patched.docx 산출
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document

SRC = "<docx_path>"
DST = SRC.replace(".docx", "_patched.docx")

with open(SRC, 'rb') as f:
    data = f.read()
d = Document(io.BytesIO(data))

# edits ...

d.save(DST)
```

### C. 공통 verify (뒤 점검)

```bash
# --simjongseol
python scripts/snapshot.py v{N+1} --check

# 일반
python {{SKILL_DIR}}\scripts\probe_template.py "<next.docx>" --audit-dir "<verify_dir>"
# 그리고 needle grep + drawing_count.txt 의 sanity check 확인
```
