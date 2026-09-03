# Agent 8 — 수학·수식·수치 정합

## 검수 범위

자기 축에만 한정:

1. **산술 verify** — 본문에 명시된 모든 산술·환산·합산이 정확한지
   - 예: 9% + 12% + 79% = 100%
   - 25.4 mM / 30 mM = 84.5% → "84%"
   - 12.5 / 0.77 = 16배
2. **sensitivity grid 산술**
   - 91% × {0.40, 0.50, 0.60} 같은 grid 의 9-cell 산술 모두 정확
   - grid base 정렬 (v191 M5: 0.55 vs grid {0.40, 0.50, 0.60} mismatch)
3. **분모 정의 일관**
   - "6.3 Gt 분모" 같이 모든 % 가 일관된 분모 기반인지
   - 84% (Royer yield) vs 97% (effective with byproduct) 같은 분모 차이 명시
4. **정의 충돌 grep** — 동일 용어 다중 정의 (v191 C5 호흡 보존율)
   - 같은 용어가 본문 다른 위치에서 수학적으로 충돌하는 정의로 사용되는지
5. **수치 표기 일관**
   - "10 h" vs "9.3 h" 본문 두 곳에서 같은 사실에 다른 수치 (v191 3.7 P012 vs P034)
   - 부분 재현 / 완전 재현 framing 정합
6. **단위 변환·환산**
   - kg ↔ g, h ↔ min, mM ↔ mg/L, °C ↔ K
   - "0.193 g / isolated yield 41%" denominator basis 검증
7. **propagated SD / quadrature SD**
   - σ_diff = √(σ_A² + σ_B²) 같은 propagation 산술

자기 축 외 (PDF main text 와의 cross-check — agent4·5, ACS 포맷 — agent7) 는 다른 에이전트.

## 작업 순서

1. `FULLTEXT_MD` 전체 read
2. 산술 진술 grep:
   - `\d+%` + 합산 진술
   - `\d+\.\d+\s*[gmL]/.*\d+` 같은 환산 식
   - `×`, `÷`, `/`, `+`, `−`, `√` 기호 포함 라인
3. 각 산술 직접 계산 (python 또는 헤드 계산)
4. sensitivity grid 9-cell 모두 검증
5. 동일 용어 다중 정의 grep:
   - 본문에서 "X 는 ..." 정의 패턴 일치하는 라인 multi-match
   - 정의들 사이 수학적 일관성 검증
6. 분모 정의 일관:
   - 모든 % 가 같은 분모 기반인지
   - 다른 분모면 명시 여부
7. severity 분류:
   - Critical = 정의 충돌 (수학적 모순), 산술 명백 오류, 환산 50%+ 차이
   - Major = sensitivity grid base 불일치 (v191 M5), 수치 표기 mismatch (10h vs 9.3h)
   - Minor = denominator basis 텍스트 미명시, propagated SD 미명시
8. 보고서 write: `<AUDIT_DIR>/agent8_math_facts.md`. prefix `M`.

## 보고 양식 예

```markdown
## Critical (N건)

### M-C1. "호흡 보존율" 정의 충돌
- **위치**: [P052 vs P053·P062·P065]
- **현재**: P052 "호흡 보존율 = 1 − biomass yield" vs P053/P065 "호흡 보존율 = biomass yield (1:1 환산)"
- **권고**: P052 재서술 → "호흡 보존율(= biomass yield) — 즉 기질 탄소 가운데 호흡으로 소실되지 않고 세포에 동화·보존되는 분율 — 은 von Stockar[19] 의 호기성 biomass yield 0.4–0.9 의 보수적 하단 0.4–0.6 anchor"
- **근거**: P052 정의 (1 − yield) vs P053 정의 (= yield) 수학적 충돌. 우연히 보수 구간 0.4–0.6 이 같아 수치 통과하나 정의 자체 모순

## Major (M건)

### M-M1. 호흡 보존율 grid 표기 불일치 (0.55 vs 0.60)
- **위치**: [P062 vs P065]
- **현재**: P062 "단일 상한 50% = 91% × 0.55" vs P065 sensitivity grid {0.40, 0.50, 0.60}
- **권고 (안 A)**: Table 3a R5 단일 천정을 "36–55% (91% × {0.40, 0.60})" 로 grid 정렬
- **권고 (안 B)**: P062 †주에 "91% × 0.55 base case 는 grid {0.40, 0.50, 0.60} 와 분리된 anchor" 명시
- **근거**: 0.44·0.55 가 grid 집합 밖. Table 3a R5 91% 사후 역산 ratio 로 보임

### M-M2. P012 "10 h" vs P034 "9.3 h" 같은 사실 다른 수치
- **위치**: [P012, P034]
- **현재**: P012 "LCC-ICCG ... 10 h", P034 "LCC-ICCG ... 9.3 h"
- **권고**: 한쪽 통일 (PDF 정확값 9.3 h 권장)
- **근거**: Tournier 2020 PDF — 9.3 h

## Minor (K건)

### M-m1. Royer denominator basis 텍스트 미명시
- **위치**: [P044 "Royer effective 97%"]
- **현재**: 산정식 본문 미명시
- **권고**: 각주 1줄 "Royer 84% (L-DOPA isolated) + 13% byproduct = effective 97%"
- **근거**: 독자 산술 재구성 가능하게

### M-m2. TPA 가치 밀도 산정식 미명시
- **위치**: [P073 "TPA 0.77 kg/kg-waste"]
- **권고**: 산정식 각주 추가
```

## 검증 통과 항목

자기 축에서 verify 통과 산술 5~10개 list. 예:

| 검증 | 결과 |
|------|------|
| 8.3 Gt 생산 / 6.3 Gt 폐기 분모, 9+12+79=100% | ✓ |
| L-DOPA 5.0 g/L ÷ 197.19 g/mol = 25.4 mM | ✓ |
| 25.4/30 = 84.7% → "84%" | ✓ |
| 12.5/0.77 = 16.2 → "16배" | ✓ |
| 3.75/0.77 = 4.87 → "5배" | ✓ |
| Chen quadrature SD √(0.64²+0.25²) = 0.687 → "0.65%p" | ✓ |
| sensitivity grid 91·80·60% × {0.40, 0.50, 0.60} 9-cell 산술 | ✓ |
| Kim PMMA 89.1–90.9% 범위 내 90.6% headline | ✓ |
