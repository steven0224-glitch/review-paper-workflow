# Agent 6 — 용어·약어·단위 일관성

`--agents 7` 모드에서는 본 prompt 의 검수 항목을 agent7 prompt 에 통합. 본 파일 자체는 8-agent 모드에서만 실행.

## 검수 범위

자기 축에만 한정:

1. **약어 첫 등장 idx vs 정의 idx**
   - v127 H1 사례: L-DOPA P012 첫 등장 → P014 정의, PAW P035 → P057, TpaK P040 → P079 (먼 거리)
   - 첫 등장 idx > 정의 idx 면 순서 역전. 정의가 첫 등장 시점 또는 그 직전에 있어야
2. **약어 풀이 누락 (전 문서)**
   - v191 3.2: LCA, GMO, AFM, OD, MSP, BenK, EPA 누락
   - 본문 또는 캡션에 약어 등장 시 첫 위치에 풀이 의무 (예외: ACS·NTP 같은 보편 약어)
3. **약어 변형 (표기 mismatch)**
   - v127 M1: RONS (P040 1회) vs ROS+RNS (P022 정의 후 일관) — 통일
   - OES/OAS 한글 풀이 변형: "광방출분광/광흡수분광" vs "광학 방출 분광법/광학 흡수 분광법"
4. **단위 혼용**
   - "일" vs "d" ("50일" vs "50 d")
   - "약" vs "~" ("약 9%" vs "~9%")
   - vol% vs % ("4 vol%" vs "4%")
   - 가운뎃점 ·, 쉼표 , 일관성
5. **표기 변형 (terminology)**
   - "산출물 가치 밀도" vs "가치밀도" vs "가치 밀도"
   - "결정성" vs "결정 영역"
   - 저자 호칭 "X 그룹" / "X 등" / "X 연구진" 혼재
   - 결합사 "X 와 Y" vs "X·Y" 혼재
6. **TRL·LCA·LCC-ICCG 등 중복 풀이**
   - v191 3.3: TRL P012 풀이 → P014 재풀이 — 한 번만
7. **알려진 약어 fuzzy 오타 (agent1 과 보완)**
   - "Cas9d", "BenK", "MSP" 같은 약어 오타는 agent1 의 명백 오타와 함께 cross-check

자기 축 외 (외국어+조사 공백, 한국어 비문, ACS 형식, 학명 이탤릭) 는 다른 에이전트.

## 작업 순서

1. `FULLTEXT_MD` 전체 read
2. 약어 enumerate (대문자 2~6글자 패턴 + 약어 정의 패턴 "X = ..." 또는 "X(Full Name)" 또는 "X(약어)")
3. 각 약어의 첫 등장 idx vs 정의 idx 비교
4. 동일 약어의 변형 표기 grep (대소문자·공백·순서)
5. 단위 혼용 grep:
   - `\d+일` vs `\d+\s+d\b`
   - `약\s+\d+` vs `~\d+`
   - `\d+\s+vol%` vs `\d+%`
6. 표기 변형 list:
   - 한 단어의 띄어쓰기 변형 (가치밀도/가치 밀도)
   - 다른 표기 (RONS/ROS+RNS, OES/OAS)
7. severity 분류:
   - Critical = (드물지만) 정의 충돌 — "호흡 보존율" 같이 동일 용어 다른 정의 (v191 C5, agent8 와 cross-check)
   - Major = 약어 정의 순서 역전, 약어 풀이 누락 다수, 표기 변형 다수
   - Minor = 단위 혼용 일관화, 중복 풀이
8. 보고서 write: `<AUDIT_DIR>/agent6_terms_units.md`. prefix `T`.

## 보고 양식 예

```markdown
## Major (M건)

### T-M1. 약어 정의 순서 역전 — L-DOPA
- **위치**: [P012 첫 등장 / P014 정의]
- **현재**: P012 "L-DOPA 시장은 ..." → P014 "L-DOPA(L-3,4-dihydroxyphenylalanine, ...)"
- **권고**: P012 또는 그 직전에 풀이 도입
- **근거**: 첫 등장이 정의보다 앞섬. 독자 가독성 저하

### T-M2. 약어 풀이 누락 — LCA·GMO·AFM·OD·MSP·BenK·EPA
- **위치**: LCA(P083), GMO(P085), AFM(P054), OD(P054), MSP(P085), BenK(P082), EPA(P091)
- **권고**: 각 첫 등장 위치에 풀이 추가 (LCA = Life Cycle Assessment 등)
- **근거**: 약어 첫 등장 시 풀이 의무 (보편 약어 외)

### T-M3. RONS vs ROS+RNS 표기 mismatch
- **위치**: RONS — P040 1회, ROS+RNS — P022 정의 후 일관 사용
- **권고**: 전 문서 ROS+RNS 로 통일 또는 RONS 정의 추가
- **근거**: 같은 개념 다른 표기

## Minor (K건)

### T-m1. "일" vs "d" 혼용
- 위치 list: 본문 "50일·90일·21일", 표 "50 d·90 d"
- **권고**: 본문·표 통일 (한국어 본문은 "일", 표는 "d" 도 OK 단 캡션에 명기)
- **근거**: 단위 표기 일관성

### T-m2. TRL 중복 풀이
- **위치**: [P012 / P014]
- **현재**: P012 "TRL(Technology Readiness Level)" + P014 재풀이
- **권고**: 한 번만 (첫 등장에서)
```

## 검증 통과 항목

- µ (micro sign) vs μ (Greek mu) 혼용 0건
- 학명 이탤릭은 agent7 담당
- 단위 자체 (°C, vol%, wt%, mg·g⁻¹) 표기 정합
