# ACS 인용 포맷 규칙

agent7 (인용·ACS) 가 검증해야 할 규칙. ACS Style Guide 4th ed. 기반.

---

## I. References 섹션 entry 포맷

### A. 학술지 논문

```
[N] Author1, A. A.; Author2, B. B.; Author3, C. C. Article Title.
    Journal Abbrev. Year, Volume (Issue), Pages. DOI:10.xxxx/xxxx.
```

- **저자**: 성 + 이름 이니셜. 4인 이상이어도 **전 저자 spell-out** (et al. 사용 금지) — ACS 4판 규칙
- **저자 구분자**: 세미콜론 `;`
- **마지막 저자 앞**: 쉼표 + 공백 없음 (영어식 Oxford comma X)
- **저널명**: CASSI 약어 (Chemical Abstracts Service Source Index). italic
- **권 (Volume)**: bold
- **호 (Issue)**: 괄호, italic 아님
- **DOI**: `DOI:` prefix + 10. 으로 시작
- **끝마침표**: entry 끝 `.`

### B. 책

```
[N] Author, A. A. Book Title; Publisher: City, Year; pp Pages.
```

### C. Advance Online (Articles ASAP)

```
[N] Author, A. A.; Author, B. B. Article Title. Journal Abbrev. Articles ASAP.
    DOI:10.xxxx/xxxx (accessed YYYY-MM-DD).
```

### D. 웹·DB

```
[N] Site Name. URL (accessed YYYY-MM-DD).
```

가격 DB 같은 비제도권 인용은 Publisher/Location 행 추가 권장 (선택).

---

## II. 자주 발견되는 위반

### V1. et al. 사용 (ACS 위반)

```
WRONG: Smith, J. et al. Title. ...
RIGHT: Smith, J.; Doe, A.; Brown, C.; ... ; LastAuthor, Z. Title. ...
```

### V2. 저자 4인 이상 et al 약식

특히 본문 호출에서 `Smith et al.[N]` 은 OK (본문은 et al 허용), references 섹션은 전 저자 spell-out.

### V3. DOI 누락 또는 형식 오류

```
WRONG: doi: 10.xxxx
WRONG: https://doi.org/10.xxxx
RIGHT: DOI:10.xxxx/xxxx
```

(ACS 는 prefix `DOI:` + 코드. `https://doi.org/` 형식도 수용되나 일관성 유지)

### V4. 저널명 풀이 (CASSI 미적용)

```
WRONG: Journal of the American Chemical Society
RIGHT: J. Am. Chem. Soc.

WRONG: Applied Catalysis B Environmental
RIGHT: Appl. Catal., B
```

### V5. 종소명 대문자

```
WRONG: Bacillus Subtilis
RIGHT: Bacillus subtilis (italic, 종소명 소문자)
```

### V6. Unicode subscript

```
WRONG: J. CO₂ Util. (Unicode subscript)
RIGHT: J. CO2 Util. (일반 텍스트)
또는 LaTeX/Word formatting 으로 subscript 적용
```

### V7. en-dash vs hyphen

페이지 범위는 en-dash (`–` U+2013). hyphen `-` 아님.

```
WRONG: Pages 100-105.
RIGHT: Pages 100–105.
```

---

## III. 본문 인용 호출 형식

### A. 번호 호출

```
... 보고되었다[7].          # ACS 기본
... 보고되었다 [7].         # 공백 허용
... 보고되었다.[7]          # 마침표 다음 (American)
```

전 문서 일관성 유지.

### B. 저자 + 번호

```
Tournier 등[3] 은 ...
Smith and Doe[5] 는 ...
Tournier et al.[3] 는 ...    # 영어 본문
```

- 저자 2인: "X and Y" (영문) / "X·Y" 또는 "X와 Y" (한국어)
- 저자 3인 이상: "X 등" / "X et al."
- 본문 호출은 et al. 허용

### C. 묶음 인용

```
[7, 11, 12]      # 콤마 + 공백
[7–9]            # en-dash
[7–9, 21]        # 혼합
```

묶음 안 각 ref 가 **모두** 해당 진술에 부합해야 함. 일부만 해당하면 묶음 오류 (v191 M3 사례).

---

## IV. 학명 이탤릭

본문·캡션·References 모두 학명은 italic:

```
WRONG: P. putida
RIGHT: *P. putida* (italic)
```

genus + species 형식. 약식 (P. putida) 도 italic. 약어가 단독 (PETase) 일 때는 italic 아님.

---

## V. 본 리뷰 자주 등장 학명 (이탤릭 일괄 적용)

- *Ideonella sakaiensis* / *I. sakaiensis*
- *Pseudomonas aeruginosa* / *P. aeruginosa*
- *Pseudomonas putida* / *P. putida*
- *Saccharomyces cerevisiae* / *S. cerevisiae*
- *Rhodococcus jostii* / *R. jostii*
- *Acinetobacter baylyi* / *A. baylyi*
- *Escherichia coli* / *E. coli*
- *Chlamydomonas reinhardtii* / *C. reinhardtii*
- *Aspergillus flavus* / *A. flavus*
- *Penicillium glaucoroseum* / *P. glaucoroseum*
- *Chlorella* spp.

---

## VI. References 1:1 매칭

본문에 호출된 모든 [N] 이 References 섹션에 정확히 한 entry 로 등재되어야 함:

- orphan: References 에는 있는데 본문 호출 없음 → 제거
- missing: 본문 호출 있는데 References 에 없음 → 추가
- 번호 sequence: 본문 첫 등장 순서로 1, 2, 3, ... 정렬

---

## VII. 출력 형식

agent7 보고서 항목:

```markdown
### [ref N] CASSI 약어 불일치 — "Journal of the American Chemical Society"
- **현재**: `J. Am. Chem. Soc.` 또는 풀네임
- **권고**: CASSI 정자 `J. Am. Chem. Soc.` 통일
- **근거**: ACS 4판 references CASSI 약어 사용
```
