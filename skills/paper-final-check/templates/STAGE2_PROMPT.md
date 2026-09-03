# STAGE 2 적용 prompt — 새 세션에 그대로 입력

본 메시지를 새 Claude Code 세션에 그대로 붙여넣어 실행합니다. self-contained.

**전제**: Stage 1 이 완료되어 `{CURRENT_VERSION}` docx (예: v194) 가 생성되어 있다고 가정. 본 stage 는 그 위에 추가 적용.

---

## 사전 컨텍스트

- **점검 대상 docx (Stage 1 산출물)**: `{CURRENT_DOCX_PATH}` (Stage 1 후의 docx, 예: v194)
- **현 버전**: `{CURRENT_VERSION}` (Stage 1 완료 후)
- **다음 버전**: `{NEXT_VERSION}` (Stage 2 산출, 예: v195)
- **이전 audit 디렉터리**: `{AUDIT_DIR}`
- **모드 (simjongseol 여부)**: `{IS_SIMJONGSEOL}` (true = `--simjongseol`, false = 일반 docx)
- **목표**: {STAGE_GOAL — "Major {N}건 모두 해결" 같은 1줄}
- **항목 수**: {N_ITEMS}건

`--simjongseol` 모드 컨벤션 / 일반 docx 모드 컨벤션은 STAGE1_PROMPT.md 와 동일. 본 prompt 도 같은 컨벤션 적용.

⚠ **Stage 1 산출 새 docx 가 존재하지 않으면 본 stage 중단**. Stage 1 완료 여부 사전 확인.

---

## 적용할 항목 ({N_ITEMS}건)

{ITEMS — 본 stage 의 항목 enumerate. 각 항목 동일 형식 — STAGE1_PROMPT.md 와 같은 형식}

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
- **needle**: `{unique substring}`

---

## 작업 순서

STAGE1_PROMPT.md §1~§6 과 동일 절차. 변경점:

1. **사전 read**:
   - Stage 1 후의 docx (`{CURRENT_DOCX_PATH}`) 가 존재하는지 먼저 확인
   - Stage 1 의 산출 tracks JSON / patch script 가 `{DOCX_DIR}/tracks/`, `{DOCX_DIR}/scripts/` 에 존재하는지 확인
   - 본 audit 디렉터리의 FINAL_REPORT.md + agent 보고서들 read

2. **patch script 명명**:
   - `--simjongseol`: `scripts/patch_{CURRENT_VERSION}_to_{NEXT_VERSION}.py`
   - 일반: `apply_stage2.py` 또는 `patch_stage2.py`

3. **새 docx 명명**:
   - `--simjongseol`: `플라즈마_미생물_플라스틱분해_리뷰_{NEXT_VERSION}.docx`
   - 일반: `{ORIG_BASENAME}_stage2.docx` 또는 `{ORIG_BASENAME}_v{N+2}.docx`

4. **needle 확인 / patch 작성 / 실행 / 검증** 은 STAGE1_PROMPT.md 와 동일

5. **검증 시 추가 항목**:
   - 회귀 검사 명령은 `{VERIFY_CMD}` (모드에 맞게 채워짐 — STAGE1_PROMPT.md §5.2 와 동일)
   - Stage 1 의 needle 들이 여전히 `{NEW_DOCX_PATH}` 안에 살아있는지 확인 (회귀 방지)
   - `--simjongseol` 모드면 snapshot.py 의 5개 검사 모두 PASS 확인

---

## Stage 1 회귀 방지 확인

본 stage 의 patch 가 Stage 1 의 needle 들을 덮어쓰지 않았는지 확인:

```python
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from docx import Document

with open(r"{NEW_DOCX_PATH}", 'rb') as f:
    data = f.read()
d = Document(io.BytesIO(data))
text_all = "\n".join(p.text for p in d.paragraphs)

# Stage 1 산출 needle 들 — 본 stage 후에도 여전히 등장해야
stage1_needles = [{STAGE1_REPLACEMENT_NEEDLES}]

results = []
for needle in stage1_needles:
    found = needle in text_all
    results.append((needle, found))

ok = all(f for _, f in results)
print(f"Stage 1 needles preserved: {ok}")
for needle, found in results:
    print(f"  {'✓' if found else '✗ REGRESSION'} {needle!r}")
```

Stage 1 needle 중 하나라도 사라졌으면 → **REGRESSION** → 새 docx 폐기 + 사용자 보고.

---

## 롤백 조건

STAGE1_PROMPT.md 와 동일 + Stage 1 needle preservation 검사 추가.

---

## 다음 단계

- 2-stage 모드: Stage 2 가 마지막. 완료 보고.
- 3-stage 모드: Stage 3 prompt `{AUDIT_DIR}/STAGE3_PROMPT.md` 새 세션에 입력
