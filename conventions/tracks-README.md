# tracks/ 패치 스펙 archive

## 1. 이 디렉터리에 있는 것

`tracks/*.json` 은 한 버전에서 다음 버전으로 넘어갈 때 본문의 어디를 어떻게 바꿨는지 적은 change-spec(패치 스펙)이다. 본문의 원본은 `archive/docx/v{N}.docx` 이며, JSON 에서 본문을 만들어 내지는 않는다.

새 버전은 다음 순서로 만든다.

```
archive/docx/v{N}.docx                      (이전 버전 본문)
+ tracks/track_*.json                       (change-spec; 신규/이번 버전 적용분)
+ scripts/patch_v{N}_to_v{N+1}.py           (해당 버전 전용 일회성 스크립트)
                ↓
플라즈마_미생물_플라스틱분해_리뷰_v{N+1}.docx   (다음 버전 본문, 루트 또는 archive/docx)
```

본문을 다시 만들려면 이전 버전 docx 에 patch script 를 실행한다.

---

## 2. v85 → v86 에 적용된 트랙 요약

세 트랙 모두 `scripts/patch_v85_to_v86.py` 가 한 번에 적용했고 v86 docx 에 반영됐다. 적용하지 않은 트랙은 없다.

| 트랙 | JSON 파일 | `purpose` 필드 발췌 | 적용 버전 | 산출 (v86 본문 변경분) |
|---|---|---|---|---|
| A | `track_A_paw.json` | "PAW reference 2편 추가 + §4.3 reword (plasma-medicine 영역 caveat 교체)" | v85 → v86 | §4.3 PAW caveat 단락을 정량 reword 로 교체 + ref `[14]` Tampieri 2023, `[15]` Montalbetti 2025 신규 |
| B | `track_B_table.json` | "Table 3 → Table 3a (projection 비교) + Table 3b (NTP+미생물 융합 실측) 분리" | v85 → v86 | 기존 Table 3 (10행×6열) 을 Table 3a (6행×6열, projection) + Table 3b (4행×4열, 실측) 로 분할. footnote †, ‡ 보존 |
| C | `track_C_lcc.json` | "LCC 후속 변이체 ref 1편 추가 + §3.1 보강" | v85 → v86 | §3.1 LCC-ICCG 단락 끝에 FAST-PETase 보강 문장 추가 + ref `[16]` Lu 2022 (Nature) 신규 |

공통 patch step: 기존 `[14]` ChemAnalyst 의 번호를 `[17]` 로 바꾸고, 본문의 "Table 3" callout 을 모두 "Table 3a, Table 3b" 로 고치고, docDefaults eastAsia 폰트를 `바탕` 에서 `KoPubWorld돋움체_Pro Medium` 으로 정정했다.

---

## 3. JSON schema (실제 필드 기준)

### 3.1 공통 메타필드

- **`track`** *(string)*: 트랙 식별자. 예: `"A"`, `"B"`, `"C"`.
- **`purpose`** *(string)*: 트랙의 1줄 의도. 영문/한글 자유 형식.
- **`refs`** *(array, optional)* / **`ref`** *(object, optional)*: 신규로 추가되는 인용문헌. 학술 ref 만 허용. `track_A` 는 2편 배열, `track_C` 는 단일 객체, `track_B` 는 신규 ref 가 없으므로 `constraints.no_new_refs: true` 로 명시.
  각 ref 객체는 다음 필드를 갖는다:
    - `number` *(int)*: 본문 인용 번호 `[N]`
    - `acs_format` *(string)*: References 섹션에 그대로 들어갈 ACS 인용 텍스트
    - `doi` / `year` / `journal` *(strings/int)*: verifiability 메타
    - `verification_note` *(string)*: DOI resolve, 발표연도 ≥ 2020, 피어리뷰 게재 여부 등 사전 검증 결과 메모
- **`paragraph_edits`** *(array)*: 본문 단락 단위 search/replace 명세. 각 항목:
    - `section` *(string, optional)*: 적용 대상 섹션 라벨 (`"§4.3"` 등)
    - `search` *(string)*: 매칭 대상 substring. `scripts/patch_v85_to_v86.py` 의 `replace_in_paragraph()` 가 paragraph 내 모든 run 의 텍스트를 concat 한 결과에서 substring 매칭한다 (정규식 아님, anchor 아님).
    - `replace` *(string)*: 교체 후 텍스트
    - `needle` *(string, optional)*: `replace` 결과의 일부 중 v85 이전 어디에도 등장하지 않는 고유 문자열. self-check 와 후속 verify 스크립트가 "patch 가 실제로 본문에 반영되었는가" 를 확인할 때 사용.
    - `mode` *(string, optional)*: `"all"` (default `"single"`); `"all"` 이면 paragraph 마다 반복 적용.
    - `exclude_contexts` *(array, optional)*: `mode="all"` 사용 시 매칭 가드. 해당 substring 을 포함하는 paragraph 는 건드리지 않음.
- **`self_check`** *(object)*: 트랙 작성 시점에 작성자가 손으로 채운 사전 검증 메모. 각 키는 자유 형식, 값은 검증 결과 문자열 또는 boolean. 사람이 읽는 메모라서 자동 검증 도구는 읽지 않는다. verify 스크립트는 `needle` 이 본문에 나오는지를 따로 확인한다.

### 3.2 트랙별 추가 필드

- **track_A**: `citation_count_update` (본문 내 "14편 인용 범위" 같은 총량 표현이 새 ref 추가로 갱신되어야 함을 명시).
- **track_B**: 본문 단락 편집과 함께 표를 둘로 나눈다. `tables[]` 배열에 두 신규 표(`3a`, `3b`)의 caption / rows / cols / header / data / footnotes / design_decisions 가 들어가고, `docx_manipulation_spec` 에 python-docx 기준 조작 절차(detach → caption 교체 → add_table → XML element move)가 적힌다. `verification_needles[]` 는 v86 본문 내 검출되어야 할 6개 고유 문자열.
- **track_C**: 단일 ref 추가이므로 `refs` 가 아닌 `ref` 단수 필드 사용.

---

## 4. 새 트랙 추가 가이드

신규 트랙은 다음 순서로 작성한다.

1. 파일명: `tracks/track_{ID}_{slug}.json` (예: `track_D_solvent.json`).
2. 위 §3.1 의 공통 메타필드를 채운다. `purpose` 는 한 줄로 쓴다.
3. `refs[]` 의 모든 신규 ref 는 다음을 먼저 검증한다.
   - DOI resolve OK
   - 발표연도 ≥ 2020
   - 피어리뷰 학술지 게재 (preprint, 웹 출처 불가)
   - 저자 4인 이하 → ACS 인용에 et al 미사용
4. `paragraph_edits[].needle` 은 v85 본문(또는 base 가 되는 가장 가까운 docx)에 존재하지 않는 고유 substring 으로 쓴다. 후속 verify 스크립트가 이 needle 의 등장 여부로 patch 적용을 검사한다.
5. JSON 파일은 그 자체로 valid 해야 한다. schema validator 가 없으므로 직접 검토한다.
6. 트랙을 적용하는 patch 는 `scripts/patch_v{N}_to_v{N+1}.py` 신규 스크립트로 작성한다. 적용한 뒤에는 `scripts/verify_v{N+1}.py` 에서 `needle` substring + `refs[].number` 의 References 섹션 등장을 확인한다.
7. 적용이 끝나도 `tracks/track_*.json` 자체는 **수정하거나 삭제하지 않는다.** 버전 사이에 무엇을 바꾸려 했는지 트랙별로 남겨 두는 기록이기 때문이다.

---

## 5. 현재 상태 (v86 기준)

- v85 → v86 에 트랙 A·B·C 를 모두 적용했다.
- 적용하지 않았거나 보류한 트랙은 없다.
- 다음 버전을 만들 때는 새 트랙(`track_D_*.json` 등)을 추가하고 `scripts/patch_v86_to_v87.py` 를 새로 작성해 적용한다. v86 docx 는 고치지 않는다.
