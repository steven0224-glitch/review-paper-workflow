# STAGE 1 적용 prompt — 새 세션에 그대로 입력

본 메시지를 새 Claude Code 세션에 그대로 붙여넣어 실행합니다. self-contained — 이전 audit 컨텍스트 없이 동작.

---

## 사전 컨텍스트

- **점검 대상 docx**: `{DOCX_PATH}`
- **현 버전**: `{CURRENT_VERSION}` (예: v193)
- **다음 버전**: `{NEXT_VERSION}` (예: v194)
- **이전 audit 디렉터리**: `{AUDIT_DIR}` (FINAL_REPORT.md, agent1~8 보고서 모두 여기)
- **모드 (simjongseol 여부)**: `{IS_SIMJONGSEOL}` (true = `--simjongseol`, false = 일반 docx)
- **목표**: {STAGE_GOAL — "Critical 6건 모두 해결" 같은 1줄}
- **항목 수**: {N_ITEMS}건

> ⚠ **이 stage 가 유일 stage(1-stage)일 수도 있음** — 그 경우 본 prompt 의 "다음 단계" 의 후속 STAGE(STAGE2/3) 참조는 무시하고, 본 stage 완료로 전체 적용을 종료한다.

### `--simjongseol` 모드일 때 추가 컨벤션

- **CLAUDE.md**: `{DOCX_DIR}/CLAUDE.md` (반드시 사전 read)
- **tracks/README.md**: `{DOCX_DIR}/tracks/README.md`
- **새 트랙 작성 의무**: `tracks/track_{ID}_{slug}.json` + **`target_version: "{NEXT_VERSION}"` 필드 필수**
- **patch script 명명**: `scripts/patch_{CURRENT_VERSION}_to_{NEXT_VERSION}.py`
- **새 docx 명명**: `플라즈마_미생물_플라스틱분해_리뷰_{NEXT_VERSION}.docx` (또는 프로젝트 컨벤션 따름)
- **회귀 검사**: 새 docx 산출 직후 `python scripts/snapshot.py {NEXT_VERSION} --check`

### 일반 docx 모드일 때

- **patch script 명명**: `patch.py` 또는 `apply_stage1.py`
- **새 docx 명명**: `{ORIG_BASENAME}_stage1.docx` 또는 `{ORIG_BASENAME}_v{N+1}.docx`
- **검증**: `python {{SKILL_DIR}}\scripts\probe_template.py "<new.docx>" --audit-dir "{AUDIT_DIR}/verify_stage1"` + needle grep

---

## 적용할 항목 ({N_ITEMS}건)

> **토큰 도출 규칙 (메인스레드 write 시):** `{NEEDLE_LIST}` = 아래 `{ITEMS}` 각 항목의 **현재(verbatim) needle** 의 Python list literal, `{REPLACEMENT_NEEDLE_LIST}` = 각 항목 **replacement needle** 의 list. 둘 다 `{ITEMS}` 에서 도출하며, 비워 두면 §2 사전 확인·§5.1 사후 검증이 공허하게(vacuous) 통과한다.

{ITEMS — 본 stage 의 항목 enumerate. 각 항목 다음 형식, agent prefix-id 유지.}

### {prefix-id}. {짧은 제목}

- **위치**: `[P###]` 또는 `[Table N R# / Fig N]`
- **현재 (verbatim)**: 
  ```
  {≤15 단어}
  ```
- **권고 (replacement)**: 
  ```
  {replacement text}
  ```
- **근거**: {1-2 줄}
- **needle (patch 적용 후 검증용 고유 substring)**: `{unique substring of replacement}`

---

## 작업 순서

### 1. 사전 read

다음을 순서대로 read:

1. `{DOCX_DIR}/CLAUDE.md` ({IS_SIMJONGSEOL}=true 일 때만)
2. `{DOCX_DIR}/tracks/README.md` (`--simjongseol`)
3. `{DOCX_DIR}/scripts/snapshot.py` **존재 확인** ({IS_SIMJONGSEOL}=true 일 때만 — 부재 시 §5.2 회귀 검사 불가, 중단하고 사용자에 보고)
4. `{AUDIT_DIR}/FINAL_REPORT.md`
5. `{AUDIT_DIR}/PROFESSOR_EVAL.md`
6. `{AUDIT_DIR}/fulltext.md` — 본문 paragraph index dump
7. 해당 항목들이 가리키는 agent 보고서 (예: K 항목 → `agent1_korean_style.md`)

### 2. needle 확인

각 항목의 `현재` 텍스트가 실제로 `{DOCX_PATH}` 안에 존재하는지 확인:

```python
# 빠른 확인 스크립트
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document
with open(r"{DOCX_PATH}", 'rb') as f:
    data = f.read()
d = Document(io.BytesIO(data))
for i, p in enumerate(d.paragraphs):
    for needle in [{NEEDLE_LIST}]:
        if needle in p.text:
            print(f"FOUND P{i:03d}: needle={needle!r}")
            print(f"  text={p.text[:200]!r}")
```

needle 미발견 시 → 본 stage 항목이 stale (이미 패치됨 또는 위치 잘못) → 사용자에 보고 후 중단.

### 3. patch script 작성

**`--simjongseol` 모드** (다음 위치):
- 파일: `{DOCX_DIR}/scripts/patch_{CURRENT_VERSION}_to_{NEXT_VERSION}.py`
- 트랙: `{DOCX_DIR}/tracks/track_{NEXT_VERSION}_{slug}.json` 신규 작성. `target_version: "{NEXT_VERSION}"` **필드 필수**

**일반 docx 모드**:
- 파일: `{DOCX_DIR}/patch.py` 또는 `{DOCX_DIR}/apply_stage1.py`

스크립트 기본 골격:

```python
import sys, io, os, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document

SRC = r"{DOCX_PATH}"
DST = r"{NEW_DOCX_PATH}"

with open(SRC, 'rb') as f:
    data = f.read()
d = Document(io.BytesIO(data))

edits_applied = []

for p in d.paragraphs:
    # 항목 1
    if "{needle_1}" in p.text:
        # run-level edit (formatting 보존)
        for run in p.runs:
            if "{needle_1_substring}" in run.text:
                run.text = run.text.replace("{needle_1_substring}", "{replacement_1}")
        edits_applied.append(("{prefix-id-1}", p.text[:60]))
    
    # 항목 2 ... 

# 표 셀 edits (필요 시)
for ti, t in enumerate(d.tables):
    for ri, row in enumerate(t.rows):
        for ci, cell in enumerate(row.cells):
            # ...
            pass

d.save(DST)

print(f"=== applied edits ===")
for pid, snip in edits_applied:
    print(f"  {pid}: {snip}")
print(f"=== saved: {DST} ===")
```

⚠ **중요**:
- **in-place 수정 금지** — 항상 SRC ≠ DST
- run-level edit 권장 (formatting 보존). paragraph.text 전체 교체 시 italic·bold 손실
- 학명 이탤릭 적용은 `run.italic = True` (단, run 분할 필요)

### 4. patch script 실행

```bash
python {patch_script_path}
```

산출 docx 가 `DST` 경로에 생성됨.

### 5. 검증 (뒤 점검)

#### 5.1 needle 등장 검증

```python
# 검증 스크립트
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document

with open(r"{NEW_DOCX_PATH}", 'rb') as f:
    data = f.read()
d = Document(io.BytesIO(data))

text_all = "\n".join(p.text for p in d.paragraphs)

results = []
for needle in [{REPLACEMENT_NEEDLE_LIST}]:
    found = needle in text_all
    results.append((needle, found))

ok = all(f for _, f in results)
print(f"All needles found: {ok}")
for needle, found in results:
    print(f"  {'✓' if found else '✗'} {needle!r}")
```

모든 needle FOUND → PASS. 하나라도 미발견 → FAIL.

#### 5.2 회귀 검사

본 stage 의 회귀 검사 명령:

```bash
{VERIFY_CMD}
```

({VERIFY_CMD} 는 모드에 맞게 채워짐 — `--simjongseol` 이면 아래 ①, 일반 docx 면 ②.)

**① `--simjongseol` 모드**:

```bash
python {DOCX_DIR}/scripts/snapshot.py {NEXT_VERSION} --check
```

5개 검사 중 PASS/FAIL/SKIP 카운트 보고.

**② 일반 docx 모드**:

```bash
python {{SKILL_DIR}}\scripts\probe_template.py "{NEW_DOCX_PATH}" --audit-dir "{AUDIT_DIR}/verify_stage1"
```

`drawing_count.txt` 의 sanity check 가 PASS 인지 확인.

### 6. 결과 보고

다음을 사용자에 보고:

- 적용된 항목 수 / 시도한 항목 수
- needle 검증 결과 (PASS / FAIL list)
- 회귀 검사 결과 (snapshot.py 또는 probe_template.py 산출)
- 새 docx 경로
- `--simjongseol` 모드: 새 tracks JSON 파일 경로

---

## 롤백 조건

다음 중 하나라도 발생 시 **새 docx 폐기** + 원인 보고 + 사용자 결정 대기:

1. needle 검증 FAIL (replacement 미적용)
2. 회귀 검사 FAIL (snapshot.py FAIL 또는 drawing_count mismatch)
3. patch script 실행 중 exception
4. 사용자가 사전 read 한 CLAUDE.md 의 어떤 컨벤션을 위반

자동 수정 시도 금지. 사용자 결정에 맡김.

---

## 다음 단계

Stage 1 완료 후:
- Stage 2 prompt: `{AUDIT_DIR}/STAGE2_PROMPT.md` → 새 세션에 입력
- (3-stage 일 때) Stage 3: `{AUDIT_DIR}/STAGE3_PROMPT.md`
