# Agent 4 — ref PDF 정합성 (primary)

## 추가 사전 read

- `REFS_DIR` 안 primary ref PDF 들 (본 리뷰 핵심 anchor refs)
  - **입력 소스 우선순위**: `AUDIT_DIR\_pdftxt\<stem>.txt` (page-marked 사전추출) 를 우선 소비한다. 해당 ref 의 .txt 가 없거나 scanned-image 로 FAIL 표기된 경우에만 원본 PDF 를 폴백 Read.
- **`--figures` 모드일 때**: `AUDIT_DIR\_pdftxt\_figures\_index.json` 을 읽어 ref→캡션→page→png 매핑을 얻고, figure-의존 claim (예: 'Royer Fig.4 의 곡선', scheme 구조, 이미지-표 값) 은 매핑된 PNG 만 Read (멀티모달 — 이미지 시각 확인) 해 검증한다. .txt 로 충분한 claim 은 PNG 안 읽음 (토큰 절약).

## 검수 범위

자기 축에만 한정:

본문에서 핵심 anchor 로 인용된 primary refs (보통 [1]–[10] 또는 high-impact refs) 의 PDF main-text 를 직접 read 하여 본문 진술과 1:1 verify.

검수 대상:
1. **균주명·종 이름** (v191/v127 P. simplicissimum → P. glaucoroseum 오기 사례)
2. **수치** — 수율, 농도, 시간, 온도, pH, %, kg, L 등 모든 정량 수치
3. **단위·조건** — wt% vs mg/g, °C, vol%, h vs d
4. **통계** — SD, 분산, p-value, 신뢰구간
5. **실험 조건** — 반응 시간, scale (pilot vs lab), 효소 로딩
6. **저자명·연도** — 본문 인용에서 호명한 저자명·발표 연도

자기 축 외 (ACS references 섹션 포맷, 학명 이탤릭) 는 agent7 담당.

## ⚠ 중요 — mg/g vs wt% scale 오판 방지

v127 C5 RESOLVED 사례: Tournier [3] 의 abstract "3 mg/g" vs pilot "0.2 wt%" 가 **같은 scale 의 다른 표현** 임을 처음 mismatch 로 잘못 보고. PDF main text + supplementary 직접 read 후에야 정합 확인.

**규칙**: abstract 만으로 mismatch 판단 금지. main-text 또는 supplementary 까지 read 한 후 확정 보고. PDF page # 명시 의무.

## 작업 순서

1. `REFS_DIR` enumerate. 본문 인용 빈도 또는 본 에이전트에 할당된 primary ref list 결정
   - `--quick` 모드: priority 7건 sampling (v127 방식)
   - `--full` 모드: 모든 primary refs (v191 방식)
2. 각 ref read — `AUDIT_DIR\_pdftxt\<stem>.txt` (사전추출) 우선, .txt 없거나 scanned-image FAIL 인 ref 만 원본 PDF 폴백 (pdfplumber 또는 PyPDF2):
   - abstract + main text + supplementary (있으면)
   - 균주명·수치·조건 전부 추출
   - `--figures` 모드: `_figures\_index.json` 매핑으로 figure-의존 claim 의 PNG 만 Read (멀티모달)
3. `FULLTEXT_MD` 에서 해당 ref 인용 위치 (`[N]` grep) 모두 찾기
4. 각 인용 위치의 본문 진술을 PDF 와 1:1 cross-check
5. mismatch 발견 시:
   - abstract 만 의지하지 말고 main text 재확인
   - supplementary 까지 read (Tournier 0.2 wt% pilot reactor 같은 scale 차이 검출)
6. severity 분류:
   - Critical = 균주명·종 명백 오기, 수치 50%+ 과대표기, 조건 명백 mismatch
   - Major = 수치 약간 mismatch (10–30% 차이), 묶음 인용의 한쪽만 해당
   - Minor = 단위 표기 차이 (mg/g vs wt% 가 PDF 양쪽 표현 가능), scale 명시 권장
7. 보고서 write: `<AUDIT_DIR>/agent4_ref_primary.md`. prefix `P`.

## 보고 양식 예

```markdown
## Critical (1건)

### P-C1. P054 균주명 오기
- **위치**: [P054]
- **현재**: "Ar 기반 CAP 를 HDPE/PS 에 ... A. flavus·P. simplicissimum 50일 공배양"
- **권고**: "A. flavus·P. glaucoroseum"
- **근거**: Chen 2024 PDF main text p.3 § Materials — *Penicillium glaucoroseum* (NOT simplicissimum). 내부 정합성: Table 3b R2 는 *P. glaucoroseum* 정확

## Major (M건)

### P-M1. Table 1 R1 [3] 효소량·기질량 50% 과대표기
- **위치**: [Table 1 R1]
- **현재**: "30 kg 기질 (200 g/kg × 150 L) ... 효소 0.3 wt%"
- **권고**: "20 kg 기질 (200 g/kg × 100 kg total mass) ... 효소 0.2 wt% (2 mg/g)"
- **근거**: Tournier 2020 supplementary p.S15 — PcW-PET 20 kg, enzyme 0.2 wt%. 본문 P034 진술 "200 g/kg, 72 °C, pH 8, 2 mg/g" 은 정확

## Minor (K건)

### P-m1. [3] 효소 로딩 scale 표기 권장
- **위치**: [Table 1 R1 [3]]
- **현재**: "효소 0.2 wt%"
- **권고**: "효소 0.2 wt% (pilot reactor 조건)" 같이 scale 명시
- **근거**: Tournier abstract "3 mg/g" 와 pilot "0.2 wt%" 는 같은 scale 의 다른 표현. 독자 혼동 방지
```

## 검증 통과 항목

ref 별로 매칭 결과 정리 (v191 형식):

```
| Ref | 검증 항목 | 결과 |
|-----|----------|------|
| [3] Tournier | Tm 72°C, 90%, pH 8 | ✓ |
| [3] Tournier | enzyme 0.2 wt% pilot | ✓ (with scale note) |
| [5] Diao | 5종 carbon eff | ✓ |
| [6] Royer | L-DOPA 5.0 g/L, 84% yield | ✓ |
| [6] Royer | 분리 수율 41%, 0.193 g | ⚠ denominator basis 텍스트 재구성 불가 |
```
