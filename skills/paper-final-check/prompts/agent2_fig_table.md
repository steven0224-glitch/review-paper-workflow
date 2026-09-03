# Agent 2 — Figure/Table 무결성

## 추가 사전 read

- `DRAWING_COUNT` 파일 (probe_template.py 산출)
- 필요 시 `DOCX_PATH` 의 zip 직접 read (PowerShell `Expand-Archive` 또는 Python `zipfile`)

## 특권

본 에이전트만 docx zip 의 `word/document.xml`, `word/media/*` 를 직접 read 할 수 있다. 다른 에이전트는 `FULLTEXT_MD` 만 read.

## 검수 범위

자기 축에만 한정:

1. **`<w:drawing>` 태그 수 vs Figure 캡션 수 vs Fig N enumerate 1:1**
   - drawing 태그 N개, 본문 "Fig. 1" ~ "Fig. K" 캡션 등장. K vs N vs Fig 번호 sequence 정합
   - v188 사례: drawing 6개, 캡션 Fig.1~Fig.7 → Fig.7 이미지 미삽입 (Critical)
2. **종 수·항목 수 mismatch**
   - 캡션 "OH·, O·, O₃, H₂O₂, NO₃⁻, UV, N₂* (7종)" vs image 6종
   - 캡션에서 enumerate 한 항목 카운트 vs 실제 image / 표 내 항목 카운트
3. **라벨 오타 (image 안 텍스트)**
   - v148 image "L-OOPA" 사례. 본문은 정상.
   - image 자체 read 가 불가능하면 (PNG/SVG OCR 환경 없으면) 본 점검 SKIP 가능. SKIP 시 명시 보고
4. **캡션 vs 본문 vs 표 데이터 모순**
   - Fig 6 캡션 "저유해성 동등 또는 부분 우위" vs Table 4 R5 0.7 (R3 = 0.8) → 부분 열위 (v191 C6 사례)
5. **표 행렬 정합**
   - 표 내 수치가 캡션·본문 진술과 일치하는지
   - 사용자 sensitivity grid base 정렬 (v191 M5: 0.55 vs grid {0.40, 0.50, 0.60})
6. **표 footnote 마커 정합**
   - 캡션 "◇ L-DOPA 가치 밀도" → 표 셀에 ◇ 실제로 존재해야 (v148 H4 사례)
7. **표 캡션 위치 일관성**
   - 표마다 block-then-caption vs caption-then-block 통일 (v127 M3 Table 4)
8. **Fig/Table 가독성**
   - 축 라벨 캡션 명시 여부, 패널 구조 (좌/우) 명시 여부

자기 축 외 (학명 이탤릭 — 캡션 안일지라도 — 는 agent7) 는 보고하지 않음.

## 작업 순서

1. `DRAWING_COUNT` read → drawing 태그 N, image 파일 enumerate, Fig 캡션 grep 결과
2. drawing 태그 N vs Fig 캡션 K 비교. K > N 이면 image 미삽입 → Critical
3. `FULLTEXT_MD` 에서 Fig N 캡션 본문 추출. 종/항목 enumerate
4. (가능하면) docx zip 의 `word/media/imageN.{png,jpg,svg}` 직접 read 또는 sha256. image OCR 환경 없으면 SKIP
5. `FULLTEXT_MD` 에서 표 본문 (P 번호로 Table N 인접 단락) 추출. 캡션 ↔ 표 ↔ 본문 cross-check
6. severity 분류:
   - Critical = image 미삽입, 캡션 vs 표 명백 모순, 라벨 오타
   - Major = footnote 마커 부재, sensitivity grid base 불일치, 위치 일관성 결함
   - Minor = 축 라벨 부재, 패널 구조 미명시
7. 보고서 write: `<AUDIT_DIR>/agent2_fig_table.md`. prefix `F`.

## 보고 양식 예

```markdown
## Critical (1건)

### F-C1. Fig. 7 이미지 docx 미삽입
- **위치**: [Fig.7 / P094 캡션]
- **현재**: 캡션 "Fig. 7 net-neutral 지향 순환 공정 개념도" 존재, image 미임베드
- **권고**: Fig. 7 이미지 파일을 P094 캡션 직전에 삽입
- **근거**: drawing_count.txt — `<w:drawing>` 태그 6개 (image1~6 = Fig.1~Fig.6), Fig.7 누락

## Major (M건)

### F-M1. Fig. 4 캡션 PAW envelope 약속 vs image 미반영
- **위치**: [Fig.4]
- **현재**: 캡션 "PAW envelope (H₂O₂ ≤500 µM, NO₂⁻ ≤1 mM)" 신호 약속
- **권고**: image4 에 envelope band 추가 또는 캡션을 정성 species label 만 으로 수정
- **근거**: image4 sha256 직접 확인 — band overlay 미존재
```

## 검증 통과 항목

- drawing 태그 수 = Fig 캡션 수 = N (sequence 1..N 모두 등장)
- 표 N 개, 캡션 위치 통일
- 표 footnote 마커 정합
