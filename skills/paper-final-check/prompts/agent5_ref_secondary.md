# Agent 5 — ref PDF 정합성 (secondary + 미인용 PDF)

## 추가 사전 read

- `REFS_DIR` 안 secondary ref PDF 들 + 본문 미인용 PDF 들
  - **입력 소스 우선순위**: `AUDIT_DIR\_pdftxt\<stem>.txt` (page-marked 사전추출) 를 우선 소비한다. 해당 ref 의 .txt 가 없거나 scanned-image 로 FAIL 표기된 경우에만 원본 PDF 를 폴백 Read.
- **`--figures` 모드일 때**: `AUDIT_DIR\_pdftxt\_figures\_index.json` 을 읽어 ref→캡션→page→png 매핑을 얻고, figure-의존 claim (예: 'Royer Fig.4 의 곡선', scheme 구조, 이미지-표 값) 은 매핑된 PNG 만 Read (멀티모달 — 이미지 시각 확인) 해 검증한다. .txt 로 충분한 claim 은 PNG 안 읽음 (토큰 절약).

## 검수 범위

자기 축에만 한정:

1. **secondary refs** — primary 가 아닌 ref (보통 종설·TEA·DB 인용·보조 anchor) 의 PDF main-text 1:1 verify
2. **묶음 인용의 각 ref 따로** — v191 M3 사례: [20, 21] 중 [20] Sm/USY 미사용. 묶음 안 각 ref 가 독립적으로 본문 진술에 부합해야 함
3. **미인용 PDF 평가** — `REFS_DIR` 에 있지만 본문 인용 안 된 PDF list 작성. 본 리뷰 가치에 따라 추가 인용 후보 식별 (v191 §4 추가 권고)

agent4 와의 분리 기준: agent4 = primary anchor refs (인용 빈도 높고 본 리뷰의 핵심 주장 anchor), agent5 = secondary + 묶음 + 미인용. 메인 스킬이 ref enumerate 시 분리 기준 적용 후 각 agent 에 할당.

## ⚠ 중요 (agent4 와 동일)

- abstract 만으로 mismatch 판단 금지
- main-text + supplementary 까지 read
- 묶음 인용은 각 ref 따로 verify

## 작업 순서

1. `REFS_DIR` enumerate. 본 에이전트에 할당된 secondary refs + 미인용 PDF list 결정
2. secondary refs 각각 read (`AUDIT_DIR\_pdftxt\<stem>.txt` 우선, .txt 없거나 scanned-image FAIL 인 ref 만 원본 PDF 폴백; `--figures` 모드는 `_figures\_index.json` 매핑으로 figure-의존 claim 의 PNG 만 멀티모달 Read) → 본문 인용 위치 (`[N]` grep) cross-check
3. 묶음 인용 (`[N–M]`, `[N, M, K]`) 각 ref 따로 verify
4. 미인용 PDF 평가:
   - PDF abstract + intro read
   - 본 리뷰의 contribution 축 (mildness, breadth, value density, integration 등) 에 부합하는지
   - 본 리뷰가 현재 anchor 약한 부분에 추가 가능한지
5. severity 분류:
   - Critical = 묶음 인용 한쪽이 명백 부적합 (DB 인용을 NTP 실험 근거로 사용 등 — v191 M4)
   - Major = 묶음 인용의 한쪽이 부분 부적합
   - Minor = 추가 인용 후보 (사용자 결정 영역)
6. 보고서 write: `<AUDIT_DIR>/agent5_ref_secondary.md`. prefix `S`.

## 보고 양식 예

```markdown
## Major (M건)

### S-M1. Fig.4 캡션 [20,21] 묶음에서 [20] Sm/USY 표기 오류
- **위치**: [Fig.4 캡션]
- **현재**: "(ii) 폴리올레핀: NTP+Sm/USY 수소화분해[20,21]"
- **권고**: "(ii) 폴리스티렌·폴리올레핀 NTP 수소화분해[20,21]" 또는 "[21]" 단독 + [20] 별도
- **근거**: [20] Yao 2023 PDF main text — Sm/USY 미사용 (촉매 없는 H₂ 플라즈마). Sm/USY 는 [21] Hou 만. [20] Yao 기질은 PS (폴리올레핀 아님)

### S-M2. P089 [7–9,21,22] 묶음의 [22] 부적합
- **위치**: [P089]
- **현재**: "전단 재생전력 구동 NTP 표면 활성화[7–9,21,22]"
- **권고**: "[7–9,20,21]"
- **근거**: [22] ChemAnalyst 는 가격 DB. NTP 표면 활성화 근거 아님. [20] Yao 누락

## Minor (K건)

### S-m1. 추가 인용 후보 — Rathore & Nema 2023 (PAW-Chlorella)
- **위치**: 신규 ref
- **현재**: 본문 미인용
- **권고**: §4.1 *C. reinhardtii* CO₂ 재포집 가설 + §4.3 PAW envelope anchor 로 추가
- **근거**: Rathore 2023 PDF — PAW 가 reactivity 수준에 따라 *Chlorella* 성장에 algicide(고반응성) vs N-source(저반응성) 이중 역할. 본 리뷰의 net-neutral 시나리오가 Royer[6] proof-of-concept 만 의존 → Rathore anchor 추가 시 격상
```

## 검증 통과 항목

| Ref | 검증 항목 | 결과 |
|-----|----------|------|
| [10] Calvino | 종설·표준화 인용 | ✓ |
| [13] Geyer | 6.3 Gt 분모 | ✓ |
| [17] Singh | $1.93/kg-TPA | ✓ |
| [20] Yao | 묶음 [20,21] | ⚠ (단독 verify 필요) |

## 추가 인용 후보 list (사용자 결정 영역)

| ref | PDF | 핵심 발견 | 활용 위치 | 판단 |
|-----|-----|---------|---------|------|
| 신규 1 | Rathore 2023 | PAW-Chlorella 이중 역할 | §4.1+§4.3 | 권고 |
| 신규 2 | Kang 2021 | CO₂ plasma+LDPE 32% | §4.1+§5 | 권고 |
| 신규 3 | Qin 2026 | TEA 보조 | §4.4 | 선택 |
| 신규 4 | Dewi 2025 | LCC-ICCG NTP 호환 | §3.1 | 선택 (가치 ↑) |
```
