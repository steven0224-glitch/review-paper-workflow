# Severity 분류 기준

모든 에이전트가 자기 보고서 항목을 Critical / Major / Minor 로 분류할 때 사용. 일관된 분류가 단계 분할 로직 (`scripts/stage_split_logic.md`) 의 입력.

---

## Critical (출간 전 반드시 수정)

다음 중 **하나라도** 해당하면 Critical:

### A. 사실 오류

- 본문의 수치·이름·조건이 ref PDF 와 명백히 불일치 (v191 C2 균주명, v127 C5 RESOLVED 와 같이 main-text 재확인 후에도 mismatch)
- 자기 모순: 본문 P052 vs P053 가 동일 용어 다른 정의 (v191 C5 호흡 보존율)
- 캡션 vs Figure vs Table 데이터 모순 (v191 C6 Fig.6 vs Table 4 R5)

### B. 출간 차단 결함

- Figure 이미지가 docx 에 미삽입 (캡션만 있음) — v188 Fig.7
- 본문 Figure 라벨 오타 — v148 "L-OOPA" → "L-DOPA"
- 학명 오기 — v191 P. simplicissimum → *P. glaucoroseum*

### C. 약속-recap 결정적 누락

- Abstract / §X 에서 명시 약속한 항목이 §결론 또는 해당 §에서 누락
- "§N 에서 자세히 논의" 약속한 항목이 §N 에 없음
- enumerate 약속 (예: "세 가지 contribution") 이 본문에 1~2 개로 축소

### D. ACS critical 위반

- DOI 누락 (학술지 논문 ref)
- 저자 spell-out 없는 et al. 사용 (4판 위반)
- References 1:1 매칭 결함 (orphan / missing)

### E. 한국어 비문 (high)

- 이중 주격 / 주어-서술 호응 결손 (의미 파괴)
- "Cas9d" / "생전력" 같은 명백 오타

---

## Major (수정 권고)

출간 가능하지만 수정 권고:

### A. 수치 mismatch (해석 가능)

- Table 1 R1 [3] 의 "30 kg" vs PDF "20 kg" 50% 과대표기 (v191 M1)
- sensitivity grid base 와 본문 anchor 의 불일치 (v191 M5 0.55 vs 0.60)

### B. ref 묶음 오류

- [20, 21] 묶음 중 하나만 해당 (v191 M3)
- "[7–9, 21, 22]" 중 [22] 부적합 (v191 M4)

### C. 약어·용어 일관성 결함

- 약어 첫 등장 vs 정의 idx 역전 (v127 H1 L-DOPA P012→P014, PAW P035→P057)
- 약어 풀이 누락 (v191 3.2 LCA·GMO·AFM·OD·MSP·BenK·EPA)
- 같은 개념 다른 표기 (RONS vs ROS+RNS, OES/OAS 한글 풀이 변형)

### D. 구조 결함

- 장 전환 다리 부족 (v191 M7 P030·P044 cross-ref 만)
- §내 단락 분량 비대칭 (v191 M6 §4.4 TRL+단가+GMO 1단락 압축)

### E. 학명 이탤릭 누락 (전반)

전 문서 학명 정자체 → 일괄 이탤릭 필요

### F. Figure 캡션 vs 표 부분 모순

- 캡션 "우위 axis" 표현이 표 데이터와 약간 어긋남 (v191 C6 와 달리 결정적이지 않은 경우)

### G. 한국어 표현 격식

- "논의해보아야한다" 구어체
- "세가지" 띄어쓰기 오류

---

## Minor (가독성·완성도)

출간에 무영향이나 polish:

### A. AI tells

- "본 리뷰는 ~" 자기언급 과잉 (10회+)
- "~ 또한 ~이다" 의례적 표현 반복
- 영문 명사 한국어 조사 혼용 (anchor vs 기준점)

### B. 단위·표기 일관성

- "일" vs "d" 혼용 (50일 vs 50 d)
- "약" vs "~" 혼용
- "wt%" vs "wt %" 공백 혼용
- µ (micro sign) vs μ (Greek mu)

### C. 인용 호출 형식

- "Author 등[n]" vs "Author[n]" 혼용
- 마침표 위치 (.[n] vs [n].)

### D. ACS minor deviation

- Royer advance online 라벨 "Articles ASAP" 권장
- 가격 DB 인용에 Publisher/Location 행 추가
- Unicode subscript vs 일반 텍스트

### E. Figure/Table 가독성

- 캡션에 패널 구조 명시 (좌/우 패널)
- 축 라벨 캡션 추가
- 표 footnote 마커 정합

### F. 추가 인용 후보

- 미인용 PDF 중 본문 가치 있는 ref → 추가 권고 (사용자 결정 필요)

---

## Info (결함 아님 — 관찰·제안·맥락)

결함이 아닌 관찰·제안·맥락 메모. **STAGE 적용 대상 아니며 보고서 참고용**:

- 본문 수정 없이 기록만 하는 관찰 (예: "§3.2 구조가 §2.1 과 대칭적임 — 의도된 듯")
- 사용자 판단에 맡기는 열린 제안 (강제력 없음)
- 후속 버전에서 고려할 맥락 메모

dual-team 엔진의 **NOTE 버킷과 대응** — Info 등급 + verdict 없음 → NOTE. 단계 분할 로직에서 `N_info` 는 산입하지 않는다 (`scripts/stage_split_logic.md` §1).

---

## 분류 시 의문 케이스 — 더 무거운 쪽

Critical/Major 경계가 모호하면 **Critical 로**. Major/Minor 경계가 모호하면 **Major 로**. 보수적으로 분류 — 단계 분할 로직이 Critical 7건 초과 시 강제 3-stage 로 가도록 설계됨.

---

## 출력 형식

각 에이전트 보고서의 항목 형식:

```markdown
## Critical
### C{N}. {짧은 제목}
- **위치**: [P###] 또는 [Table N R# / Fig N]
- **현재**: "<verbatim text ≤15 단어>"
- **권고**: "<replacement text 또는 조치>"
- **근거**: <어느 PDF/문서/룰 기반인지 1줄>
```

번호 prefix: agent1 = K (Korean), agent2 = F (Fig/Table), agent3 = L (Logic), agent4 = P (PDF primary), agent5 = S (PDF secondary), agent6 = T (Terms), agent7 = A (ACS/citation), agent8 = M (Math).

예: agent1 의 Critical 1번 → `K-C1`, Major 3번 → `K-M3`.

FINAL_REPORT.md 통합 시 prefix 그대로 유지.
