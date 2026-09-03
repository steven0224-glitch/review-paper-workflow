# tracks/ — 패치 스펙 archive

## 1. 이 디렉터리의 정체

`tracks/*.json` 은 **본문(.docx)의 source-of-truth 가 아니다.** 본 프로젝트의 working medium 은 `archive/docx/v{N}.docx` 자체이고, `tracks/` 에 들어 있는 JSON 파일들은 "특정 버전 번호 사이의 이행에서 본문에 어떤 변경을 어떻게 가했는가" 를 명세한 **change-spec / 패치 스펙** 이다.

빌드 파이프라인은 다음과 같이 흐른다:

```
archive/docx/v{N}.docx                      (이전 버전 본문)
+ tracks/track_*.json                       (change-spec; 신규/이번 버전 적용분)
+ scripts/patch_v{N}_to_v{N+1}.py           (해당 버전 전용 일회성 스크립트)
                ↓
플라즈마_미생물_플라스틱분해_리뷰_v{N+1}.docx   (다음 버전 본문, 루트 또는 archive/docx)
```

따라서 본문을 다시 빌드하려면 docx 자체를 시작점으로 삼아 patch script 를 통과시켜야 하며, JSON 파일을 어디선가 "render" 해서 docx 가 만들어지는 흐름은 존재하지 않는다.

---

## 2. v85 → v86 에 적용된 트랙 요약

세 트랙 모두 `scripts/patch_v85_to_v86.py` 가 한 차례에 통합 적용하였고, v86 docx 에 반영 완료. 미적용 트랙 없음.

| 트랙 | JSON 파일 | `purpose` 필드 발췌 | 적용 버전 | 산출 (v86 본문 변경분) |
|---|---|---|---|---|
| A | `track_A_paw.json` | "PAW reference 2편 추가 + §4.3 reword (plasma-medicine 영역 caveat 교체)" | v85 → v86 | §4.3 PAW caveat 단락을 정량 reword 로 교체 + ref `[14]` Tampieri 2023, `[15]` Montalbetti 2025 신규 |
| B | `track_B_table.json` | "Table 3 → Table 3a (projection 비교) + Table 3b (NTP+미생물 융합 실측) 분리" | v85 → v86 | 기존 Table 3 (10행×6열) 을 Table 3a (6행×6열, projection) + Table 3b (4행×4열, 실측) 로 분할. footnote †, ‡ 보존 |
| C | `track_C_lcc.json` | "LCC 후속 변이체 ref 1편 추가 + §3.1 보강" | v85 → v86 | §3.1 LCC-ICCG 단락 끝에 FAST-PETase 보강 문장 추가 + ref `[16]` Lu 2022 (Nature) 신규 |

공통 patch step: 기존 `[14]` ChemAnalyst → `[17]` 로 renumber, 본문 "Table 3" callout → "Table 3a, Table 3b" 로 일괄 갱신, docDefaults eastAsia 폰트 `바탕` → `KoPubWorld돋움체_Pro Medium` 정정.

---

## 3. JSON schema (실제 필드 기준)

### 3.1 공통 메타필드

- **`track`** *(string)* — 트랙 식별자. 예: `"A"`, `"B"`, `"C"`.
- **`purpose`** *(string)* — 트랙의 1줄 의도. 영문/한글 자유 형식.
- **`refs`** *(array, optional)* / **`ref`** *(object, optional)* — 신규로 추가되는 인용문헌. 학술 ref 만 허용. `track_A` 는 2편 배열, `track_C` 는 단일 객체, `track_B` 는 신규 ref 가 없으므로 `constraints.no_new_refs: true` 로 명시.
  각 ref 객체는 다음 필드를 갖는다:
    - `number` *(int)* — 본문 인용 번호 `[N]`
    - `acs_format` *(string)* — References 섹션에 그대로 들어갈 ACS 인용 텍스트
    - `doi` / `year` / `journal` *(strings/int)* — verifiability 메타
    - `verification_note` *(string)* — DOI resolve, 발표연도 ≥ 2020, 피어리뷰 게재 여부 등 사전 검증 결과 메모
- **`paragraph_edits`** *(array)* — 본문 단락 단위 search/replace 명세. 각 항목:
    - `section` *(string, optional)* — 적용 대상 섹션 라벨 (`"§4.3"` 등)
    - `search` *(string)* — 매칭 대상 substring. `scripts/patch_v85_to_v86.py` 의 `replace_in_paragraph()` 가 paragraph 내 모든 run 의 텍스트를 concat 한 결과에서 substring 매칭한다 (정규식 아님, anchor 아님).
    - `replace` *(string)* — 교체 후 텍스트
    - `needle` *(string, optional)* — `replace` 결과의 일부 중 v85 이전 어디에도 등장하지 않는 고유 문자열. self-check 와 후속 verify 스크립트가 "patch 가 실제로 본문에 반영되었는가" 를 확인할 때 사용.
    - `mode` *(string, optional)* — `"all"` (default `"single"`); `"all"` 이면 paragraph 마다 반복 적용.
    - `exclude_contexts` *(array, optional)* — `mode="all"` 사용 시 매칭 가드. 해당 substring 을 포함하는 paragraph 는 건드리지 않음.
- **`self_check`** *(object)* — 트랙 작성 시점에 작성자가 손으로 채운 사전 검증 메모. 각 키는 자유 형식, 값은 검증 결과 문자열 또는 boolean. 자동 검증 도구가 읽지 않는 사람용 메모이지만, 다음 verify 스크립트는 `needle` 등장 여부를 cross-check 한다.

### 3.2 트랙별 추가 필드

- **track_A**: `citation_count_update` (본문 내 "14편 인용 범위" 같은 총량 표현이 새 ref 추가로 갱신되어야 함을 명시).
- **track_B**: 본문 단락 edit 외에 표 자체를 분할 재구성 — `tables[]` 배열에 두 신규 표(`3a`, `3b`)의 caption / rows / cols / header / data / footnotes / design_decisions 가 명세되며, `docx_manipulation_spec` 에 python-docx 기준 조작 절차(detach → caption 교체 → add_table → XML element move)가 적힌다. `verification_needles[]` 는 v86 본문 내 검출되어야 할 6개 고유 문자열.
- **track_C**: 단일 ref 추가이므로 `refs` 가 아닌 `ref` 단수 필드 사용.

---

## 4. 새 트랙 추가 가이드

신규 트랙을 작성할 때는:

1. 파일명: `tracks/track_{ID}_{slug}.json` (예: `track_D_solvent.json`).
2. 위 §3.1 의 공통 메타필드를 충족할 것. `purpose` 를 한 줄로 명료하게.
3. `refs[]` 의 모든 신규 ref 는 다음을 사전 검증:
   - DOI resolve OK
   - 발표연도 ≥ 2020
   - 피어리뷰 학술지 게재 (preprint, 웹 출처 불가)
   - 저자 4인 이하 → ACS 인용에 et al 미사용
4. `paragraph_edits[].needle` 은 v85 본문(또는 base 가 되는 가장 가까운 docx)에 존재하지 않는 신규 고유 substring 으로 작성. 후속 verify 스크립트가 이 needle 의 등장 여부로 patch 적용을 검사한다.
5. JSON 파일은 자체로 valid 해야 하며, schema validator 는 별도 운영하지 않으므로 직접 검토.
6. 트랙을 적용하는 patch 는 `scripts/patch_v{N}_to_v{N+1}.py` 신규 스크립트로 작성하고, 적용 후 `scripts/verify_v{N+1}.py` 에서 `needle` substring + `refs[].number` 의 References 섹션 등장을 cross-check.
7. 적용이 끝나도 `tracks/track_*.json` 자체는 **수정·삭제하지 않는다.** 본 디렉터리는 "어느 버전 사이에 무엇을 의도했는가" 를 보존하는 archive 이므로, 트랙 단위 history 를 유지하기 위해 그대로 둔다.

---

## 5. 현재 상태 (v86 기준)

- v85 → v86 에 트랙 A·B·C 모두 적용 완료.
- 미적용 / 보류 트랙 없음.
- 다음 버전 준비 시: 새 트랙(`track_D_*.json` 등)을 추가하고 `scripts/patch_v86_to_v87.py` 를 신규 작성하여 적용. v86 docx 자체는 read-only.
