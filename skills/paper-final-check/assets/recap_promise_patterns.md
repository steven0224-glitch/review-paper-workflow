# Abstract 약속 → §결론 recap 매핑 검출 규칙

agent3 (논리·문맥·전환) 가 검출해야 할 패턴. 리뷰논문에서 가장 흔한 구조적 결함.

---

## I. 약속 패턴 (Abstract / §1 / §X 도입)

### A. enumerate 약속

```
본 리뷰는 (i) X, (ii) Y, (iii) Z 의 세 축으로 분석한다.
본 리뷰는 다음 세 가지 contribution 을 제공한다: A, B, C.
```

**검사**: (i)(ii)(iii) 또는 "세 가지" 같은 명시적 enumerate 가 등장하면 — 본문 §1~§N 에서 각 항목이 **실제로 그 순서대로** 다뤄지는지, 그리고 §결론에서 동일 enumerate 가 recap 되는지.

### B. cross-reference 약속

```
§4.4 에서 ... TRL·단가·GMO 규제 세 항목을 §5 결론에서 재정리한다.
이 점은 §3.2 에서 다룬다.
```

**검사**: "§N 에서 다룬다 / 재정리한다 / 자세히 논의한다" 패턴 grep. 해당 §N 본문에서 그 항목이 **실제로** 다뤄지는지.

### C. 1:1 매핑 약속

```
[7,11,12] 세 실험을 ... 세 축으로 재해석한다.
Scally → mildness, Ji → breadth, Chen → counter-anchor 로 매핑한다.
```

**검사**: N:M 매핑이 명시되면 본문 안 매핑이 **대칭** 인지 검증. 종종 Abstract 가 1:1 약속, 본문은 N:1 또는 일부 매핑 누락 (v127 C3 사례).

---

## II. recap 누락 검출

### A. enumerate 누락

```
Abstract: "(i) X, (ii) Y, (iii) Z"
§결론:    "X 와 Y" (Z 누락)
```

→ Major. §결론에 Z 추가 또는 Abstract 에서 Z 제거.

### B. cross-reference 약속한 항목 부재

v127 C4 사례: §4.4 "TRL·단가·GMO 세 항목 §5 재정리" → §5 P086 "TRL·단가만" (GMO 누락).

**검출법**:
1. Abstract / §X 에서 "§Y 에서 / §결론에서" 약속한 항목 list 추출
2. 해당 §Y 본문 grep
3. 항목 부재 시 Major 보고

### C. 약속 vs 매핑 비대칭

v127 C3 사례: Abstract 가 [7,11,12] 세 실험 → 3축 1:1 매핑 약속, 실제로는 Scally→mildness ✓, Ji→breadth (LDPE 단일 anchor only), Chen→counter-anchor, value density anchor 는 [6] Royer.

**검출법**: Abstract 매핑 list 추출 → 본문 매핑 매트릭스 작성 → 불일치 보고.

---

## III. 장 전환 다리 (transition bridge)

### A. cross-reference 만 있는 장 끝

```
§2 끝: "... 이 점은 §3 에서 다룬다."
§3 시작: "본 장에서는 ..."
```

→ 동기 다리 부족. "*그러나 NTP/미생물 단독으로는 X 한계가 잔존하므로, 다음 장에서 다루는 Y 가 보완재로 도입된다*" 형태 1~2 문장 권장.

### B. 갑작스러운 §전환

§2 → §3 → §4 사이에 **왜 다음 장이 필요한지** 설명 없이 진행하면 Major.

### C. §결론 직전 §의 종결

§5 (결론) 직전 §에서 결과 요약 또는 §5 로의 다리 없이 종결되면 가독성 저하.

---

## IV. 출력 매트릭스

agent3 가 작성할 보고서의 핵심 산출물:

### A. 약속-매핑 매트릭스

| Abstract 약속 | 위치 | §X 매핑 | 부합 |
|--------------|------|---------|------|
| (i) 가치 밀도 축 | P006 | §4.3 | ✓ |
| (ii) 조건 온화성 축 | P006 | §3·§4.1 | ✓ |
| (iii) 환경 breadth 축 | P006 | §4.2 | ✗ (anchor 단일) |
| [7] Scally → mildness | P006 | §3.1 | ✓ |
| [11] Chen → counter | P006 | §3.3 | ✓ |
| [12] Ji → breadth | P006 | §3.4 | ⚠ LDPE only |

### B. recap 누락 list

```
§4.4 P082 약속: "TRL·단가·GMO §5 재정리"
§5 P086 실제:  "TRL·단가" (GMO 부재)
→ Major: §5 에 GMO 단락 추가 OR P082 약속 수정
```

### C. 전환 다리 표

| 위치 | 현 종결 | 권고 |
|------|--------|------|
| §2→§3 (P030) | "§3 에서 다룬다" | "그러나 NTP 단독으로는 X 한계 ... 다음 장 미생물 보완재" |

---

## V. 자주 등장 트리거 (Abstract grep)

본 문서를 read 한 agent3 가 추출할 패턴:

- "(i)", "(ii)", "(iii)", "(iv)"
- "세 가지", "네 가지", "세 축", "네 축"
- "본 리뷰는 ~ contribution"
- "§N 에서", "장 N 에서", "Section N"
- "재정리", "자세히 논의", "이후 다룬다", "다음 장"
- "1:1 매핑", "anchor 로 매핑"
- "약속", "promise" (직접 표현은 드물지만)
