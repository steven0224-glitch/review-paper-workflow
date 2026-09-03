# Agent 7 — 인용·ACS 포맷·학명 이탤릭

## 추가 사전 read

- `{{SKILL_DIR}}\assets\acs_format_rules.md`
- `<AUDIT_DIR>/italic_inventory.txt` — probe 가 산출한 학명 run-level italic 판정 (italic / NOT-italic / PARTIAL). **학명 이탤릭 점검의 1차 출처 — 직접 재스캔보다 이걸 먼저 read.**

## 검수 범위

자기 축에만 한정:

1. **References 1:1 매칭**
   - 본문 호출된 모든 [N] 이 References 섹션에 entry 로 등재
   - 번호 sequence (본문 첫 등장 순서로 1, 2, 3, ... 정렬)
   - orphan / missing 검출
2. **저자 4인↑ et al. 위반 (ACS 4판)**
   - References 섹션 entry 는 전 저자 spell-out 의무
   - 본문 호출은 et al. 허용
3. **DOI 형식**
   - `DOI:10.xxxx/xxxx` (ACS 표준) 또는 `https://doi.org/10.xxxx/xxxx` (수용)
   - DOI 누락 검출
4. **CASSI 약어**
   - 저널명이 CASSI 약어로 표기 (예: `J. Am. Chem. Soc.`)
   - 풀네임 사용 시 또는 비표준 약어 검출
5. **호출 형식 일관성**
   - "Author 등[N]" vs "Author[N]" 혼재 → 일관화
   - "[N]" 위치 (마침표 앞 vs 뒤) 일관
   - 묶음 인용 형식 (`[N, M]` vs `[N,M]` vs `[N–M]`)
6. **학명 이탤릭**
   - 본문·캡션·References 모두 학명 italic
   - genus + species, 약식 (P. putida) 모두 italic
   - non-italic 학명 grep 후 list
7. **종소명 소문자**
   - References 의 학명 "Bacillus Subtilis" → "Bacillus subtilis"
8. **en-dash vs hyphen**
   - 페이지 범위 en-dash `–` (References)
   - 호출 묶음 `[7–9]`
9. **권/호 형식**
   - Volume bold, Issue 괄호 + 비 italic

자기 축 외 (수치 mismatch, ref PDF 본문 진술 verify) 는 agent4·5.

## 작업 순서

1. `FULLTEXT_MD` 전체 read
2. References 섹션 식별 (보통 끝부분)
3. 본문 인용 호출 모두 grep (`\[\d+(?:[,–]\d+)*\]` 패턴)
4. References entry 와 본문 호출 1:1 매칭 (orphan / missing 검출)
5. 각 References entry 의 ACS 포맷 verify:
   - 저자 spell-out (4인↑)
   - DOI 형식
   - CASSI 약어
   - en-dash, Volume bold, Issue 괄호
6. 본문 호출 형식 일관성 grep:
   - "Author 등" vs "Author" 카운트
   - "[N]" 위치 (앞/뒤)
7. 학명 italic — **`<AUDIT_DIR>/italic_inventory.txt` 를 먼저 read** (probe 가 run-level 로 이미 판정: italic / NOT-italic / PARTIAL, 본문+표 스코프, genera 화이트리스트 적용). `NOT-italic`·`PARTIAL` 항목을 finding 으로 보고 — probe 가 이미 정밀 판독했으므로 docx 재스캔 불필요.
   - (fallback) italic_inventory.txt 부재라는 예외 상황에서만: 학명 grep (`[A-Z][a-z]+\s+[a-z]+`, 약식 `[A-Z]\.\s+[a-z]+`) 후 agent2 처럼 docx zip 의 italic run flag 직접 확인
8. severity 분류:
   - Critical = References missing/orphan, DOI 누락 (학술지 논문), et al. 사용 (4판 위반)
   - Major = CASSI 풀네임, 호출 형식 mismatch 다수, 학명 이탤릭 누락 (전반)
   - Minor = 호출 위치 일관성, en-dash 미적용, Royer ASAP 라벨, Unicode subscript
9. 보고서 write: `<AUDIT_DIR>/agent7_citation_acs.md`. prefix `A`.

## 보고 양식 예

```markdown
## Critical (N건)

### A-C1. [N] orphan
- **위치**: [References N]
- **현재**: References N entry 존재, 본문 호출 0건
- **권고**: References N 제거 또는 본문에 추가
- **근거**: 1:1 매칭 결함

## Major (M건)

### A-M1. 학명 이탤릭 미적용 (전반)
- **위치**: 본문 전반 (I. sakaiensis, P. putida, S. cerevisiae 등 10+ 학명)
- **권고**: docx 일괄 이탤릭 적용 (Word 기울임 서식). list:
  - *I. sakaiensis* (P024, P040, ...)
  - *P. putida* (P038, P082, ...)
  - *S. cerevisiae* (P028, ...)
  - ...
- **근거**: ACS 학명 italic 의무

### A-M2. C. reinhardtii 풀 네임 미도입
- **위치**: [P005 Abstract / P044 본문]
- **현재**: P005 첫 등장부터 약식 *C. reinhardtii* 만 사용
- **권고**: 첫 등장 위치에 "*Chlamydomonas reinhardtii* (이하 *C. reinhardtii*)" 도입
- **근거**: 약식 학명 첫 등장 시 풀 네임 의무

## Minor (K건)

### A-m1. 호출 형식 mismatch
- **위치**: L89 "Scally[7]·Chen[11]·Ji[12]" vs L90 "Singh[17]" vs L91 "Calvino[10]"
- **권고**: 모두 "Author 등[N]" 으로 통일
- **근거**: 호출 형식 일관성

### A-m2. [6] Royer advance online 라벨
- **위치**: [References 6]
- **현재**: 권/호 미표기
- **권고**: "Articles ASAP" 명시 라벨 추가
- **근거**: ACS advance online 권장 표기
```

## 검증 통과 항목

- 본문 호출 vs References entry 1:1 매칭 N건 모두 통과
- 26 (또는 N) refs 모두 ACS 4판 포맷 정합
- DOI 누락 0건
- CASSI 약어 정확
- en-dash 페이지 범위 일관
