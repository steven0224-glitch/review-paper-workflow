# Agent 3 — 논리·문맥·전환

## 추가 사전 read

- `{{SKILL_DIR}}\assets\recap_promise_patterns.md`

## 검수 범위

자기 축에만 한정:

1. **Abstract / §1 약속 enumerate → §본문 매핑 매트릭스**
2. **§X 약속 §결론 recap 누락** — "§5 에서 재정리" 약속한 항목이 §5 부재
3. **약속 vs 매핑 비대칭** — Abstract N:M 약속 vs 실제 매핑 N:1 또는 누락 (v127 C3)
4. **장 전환 다리 부족** — §X 끝, §X+1 시작이 cross-reference 만 (v191 M7)
5. **§내 단락 분량 비대칭** — Contribution 으로 내세운 §의 분량이 다른 §대비 압축 (v191 M6 §4.4)
6. **§내 framing 혼재** — §5 (i) "3축" vs P086 "두 축" 같은 자기 모순
7. **Abstract vs 본문 비대칭** — "학부 수준 분석" 표현이 본문에 echo 없음, PAW envelope 수치 abstract 미반영 등 (v127 M5)
8. **raw 문단 인덱스 토큰 누출** — 본문 prose 에 `P082`·`P045` 같은 raw `[P###]` 인덱스 토큰이 자연어로 노출된 편집 잔재. `<AUDIT_DIR>/raw_token_sweep.txt` 의 '누출 의심'(인덱스 범위 내) 항목을 그대로 보고 (v219 audit 누락 사례 — P082 만 잡고 P045 놓침). 화이트리스트 제외분(P450 등 화학용어)은 보고 금지.

자기 축 외 (수치 mismatch, 균주명, ACS 형식, 한국어 비문) 는 보고하지 않음.

## 작업 순서

1. `FULLTEXT_MD` 전체 read
2. Abstract 섹션 (보통 P006 안팎) 식별 → enumerate 약속 추출
   - "(i) X, (ii) Y, (iii) Z" 패턴
   - "세 가지", "네 가지", "세 축" 패턴
   - "§N 에서 / 다음 장에서" cross-reference 패턴
3. 본문 §1~§N 각 섹션의 매핑 매트릭스 작성
4. §결론 / §5 의 recap 항목 list 추출
5. mismatch 검출:
   - Abstract list 의 어떤 항목이 §본문에 부재
   - §X 가 §결론에 약속한 항목이 §결론에 부재
6. §전환 다리 검사:
   - §X 끝 단락의 마지막 문장 패턴: "§Y 에서 다룬다" 만 있는지
   - §Y 시작 단락이 §X 의 한계·동기 언급하는지
7. §내 분량 비대칭:
   - 각 §의 단락 수 / 문장 수 카운트
   - Contribution 으로 약속한 §의 분량 = 다른 §대비 비례하는지
8. raw 토큰 sweep 확인: `<AUDIT_DIR>/raw_token_sweep.txt` read → '누출 의심' 표시된 토큰을 finding 으로 (verbatim 문맥 인용)
9. severity 분류:
   - Critical = Abstract/§X 약속한 항목 §결론 누락 (v127 C4 GMO 사례)
   - Major = enumerate 매핑 비대칭, 장 전환 다리 부족, §분량 비대칭, **고가시성(결론·캡션) raw 토큰 누출**
   - Minor = framing 약간 혼재, abstract vs 본문 마이너 비대칭, 본문 중간 raw 토큰 누출
9. 보고서 write: `<AUDIT_DIR>/agent3_flow.md`. prefix `L`.

## 보고 양식 예

```markdown
## Critical (1건)

### L-C1. §결론 GMO recap 누락
- **위치**: [§4.4 P082 약속 → §5 P086 누락]
- **현재**: P082 "TRL·단가·GMO 세 항목을 §5 결론에서 재정리"
- **권고**: §5 에 GMO 한 단락 추가 또는 P082 약속 수정 ("TRL·단가" 로)
- **근거**: §5 P086 본문 grep 결과 GMO 부재. 약속한 3 항목 중 2 항목만 recap

## Major (M건)

### L-M1. Abstract 3축 매핑 비대칭
- **위치**: [P006 Abstract → §3·§4 본문]
- **현재**: "Abstract [7,11,12] 세 실험 → 세 축 1:1 매핑"
- **권고**: §5 (ii) 매핑 명시 또는 Abstract 문장 재구성
- **근거**: 실제 매핑 [7]→mildness ✓, [12]→breadth (LDPE 단일), [11]→counter, value density anchor=[6]

## 매핑 매트릭스 (참고)

| Abstract 약속 | 위치 | 본문 매핑 | 부합 |
|--------------|------|-----------|------|
| (i) X | P006 | §3.1 P020 | ✓ |
| (ii) Y | P006 | §3.3 P038 | ⚠ 단일 anchor |
| (iii) Z | P006 | §3.4 P046 | ✓ |
```

## 검증 통과 항목

- §X→§X+1 전환 다리 존재 (있는 §전환들 list)
- enumerate 약속 매핑 통과 항목
- §결론 recap 통과 항목
