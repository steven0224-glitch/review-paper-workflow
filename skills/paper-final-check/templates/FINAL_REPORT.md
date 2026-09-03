# 최종 통합 검수 보고서 — {DOCX_BASENAME}

**검수 대상**: `{DOCX_PATH}`
**검수 일자**: {YYYY-MM-DD}
**검수 방식**: {N}개 병렬 에이전트 + 사전/사후 직접 검증
**모드**: `{MODE_FLAGS}` (예: `--agents 8 --simjongseol --full`)

**검수 영역**:
1. 한국어 비문·문체·AI-ism (Agent 1)
2. Figure/Table 무결성 (Agent 2)
3. 전체 흐름·논리·전환 (Agent 3)
4. ref PDF 정합성 — primary (Agent 4)
5. ref PDF 정합성 — secondary + 미인용 (Agent 5)
6. 용어·약어·단위 일관성 (Agent 6) {OMIT_IF_7_AGENT}
7. 인용·ACS 포맷·학명 이탤릭 (Agent 7)
8. 수학·수식·수치 정합 (Agent 8)

---

## 0. 종합 결론

{ONE_PARAGRAPH_SUMMARY — 문서의 현 완성도, 핵심 발견 1-2 줄, 가장 시급한 항목 list}

| 우선순위 | 건수 | 영역 | 신뢰도 분포 |
|---------|------|------|------------|
| Critical (출간 전 반드시 수정) | **{N_CRITICAL}** | {간략 카테고리 list} | {예: CONFIRMED(both) 3 / CONFIRMED(cross) 2 / LOWCONF 1} |
| Major (수정 권고) | **{N_MAJOR}** | {간략 카테고리 list} | {동일 형식} |
| Minor (가독성·완성도) | {N_MINOR} | {간략 카테고리 list} | {동일 형식} |
| 🆕 추가 인용 권고 | {N_NEW_REFS} | (사용자 검토 후 결정) | NOTE |

> **신뢰도 값** (dual-team 모드): `CONFIRMED(both)` (양팀 동일 위치 독립 발견) / `CONFIRMED(cross)` (교차확인·adjudicated) / `LOWCONF` / `DISPUTED` / `NOTE` (검증불가 관찰).
> **단일팀 모드**에서는 신뢰도 태깅이 없으므로 모든 신뢰도 필드/열을 `N/A(단일팀)` 로 둔다 (또는 신뢰도 분포 열 생략).

---

## 1. Critical 항목 (출간 전 반드시 수정 — {N_CRITICAL}건)

{각 항목 다음 형식. agent prefix 와 항목 번호 유지 — K-C1, F-C1, ... }

### {prefix-id}. {짧은 제목}
- **신뢰도**: `CONFIRMED(both)` / `CONFIRMED(cross)` / `LOWCONF` / `DISPUTED` / `NOTE` — 단일팀 모드는 `N/A(단일팀)`
- **검증**: {근거 1-2줄}
- **현재**: `{verbatim ≤15 단어}`
- **조치**: {구체 권고}

---

## 2. Major 항목 (수정 권고 — {N_MAJOR}건)

{Critical 과 동일 형식}

---

## 3. Minor 항목 (가독성·완성도)

### 3.1 한국어 문체 (Agent 1)
{압축 list 또는 카테고리 묶음}

### 3.2 약어 풀이 누락 (Agent 6 또는 7)
{list}

### 3.3 단위·표기 일관성 (Agent 1, 6)
{list}

### 3.4 인용 호출 형식 (Agent 7)
{list}

### 3.5 ACS Minor (Agent 7)
{list}

### 3.6 Figure/Table 가독성 (Agent 2)
{list}

### 3.7 본문 내 수치 표기 (Agent 8)
{list}

### 3.8 PDF 미확인 항목 (Agent 4·5)
{list}

---

## 4. 🆕 추가 인용 후보 (사용자 검토 후 결정)

{agent5 산출의 추가 인용 후보 list. 각 후보:}

### 추가 권고 {N}. **{저자 연도, 한 줄 설명}**
- PDF: `{REFS_DIR}/{filename}`
- 핵심 발견: {1-2 줄}
- **활용 위치**: §X + §Y
- **현재 가치**: {왜 추가하는 것이 격상인지 1줄}

---

## 5. 검증이 통과한 항목 (참고)

다음은 모든 에이전트 합의로 **정확·일관**으로 판정한 항목 (FINAL_REPORT 가 굳이 다루지 않을 부분의 confidence signal):

| 영역 | 검증 결과 |
|------|----------|
| 인용 무결성 | {N} refs 모두 본문 1회+ 호출 + references 1:1 등재. orphan 0건 |
| ACS 포맷 | {N}편 모두 정합 |
| 핵심 수치 | {핵심 수치 list — 모두 PDF 원전과 일치} |
| Sensitivity grid 산술 | {정확 / 결함 보고} |
| 단위·기호 | {일관 / 결함 보고} |

---

## 6. 8개 에이전트 개별 보고서

신뢰도 열은 dual-team 모드에서 해당 에이전트(축) 발견의 우세 신뢰도 (예: `CONFIRMED(both)` 다수). 단일팀 모드는 `N/A(단일팀)`.

| Agent | 영역 | 파일 | Critical / Major / Minor | 신뢰도 |
|-------|------|------|--------------------------|--------|
| 1 | 한국어 문법·문체 | `agent1_korean_style.md` | {n_c} / {n_m} / {n_m_minor} | {우세 신뢰도 또는 N/A(단일팀)} |
| 2 | Figure/Table | `agent2_fig_table.md` | ... | ... |
| 3 | 논리·문맥 | `agent3_flow.md` | ... | ... |
| 4 | ref PDF primary | `agent4_ref_primary.md` | ... | ... |
| 5 | ref PDF secondary | `agent5_ref_secondary.md` | ... | ... |
| 6 | 용어·약어·단위 | `agent6_terms_units.md` (또는 7에 통합) | ... | ... |
| 7 | 인용·ACS | `agent7_citation_acs.md` | ... | ... |
| 8 | 수학·수치 | `agent8_math_facts.md` | ... | ... |

각 항목의 정확한 P번호·라인·원문 인용은 개별 보고서 참조.

---

## 7. 수정 작업 추천 순서

### 1차: Critical {N}건 수정
- [ ] {각 Critical 항목 1줄 체크박스}

### 2차: Major {N}건 수정
- [ ] {각 Major 항목 1줄}

### 3차: Minor 보완 (자유 시간)
{카테고리 list}

### 선택: 추가 인용 검토
- [ ] {추가 인용 후보들 결정}

---

## 8. STAGE prompt 산출 (단계 분할)

본 보고서를 토대로 다음 STAGE prompt 가 같은 디렉터리에 생성됨:

- `STAGE1_PROMPT.md` — {요약 + 항목 수}
- `STAGE2_PROMPT.md` — {요약 + 항목 수}
- `STAGE3_PROMPT.md` — {3-stage 일 때만}

각 STAGE prompt 는 새 세션에 그대로 붙여넣어 실행 가능한 self-contained 형태.
