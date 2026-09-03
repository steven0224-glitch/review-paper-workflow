# 반복 실수 패턴 — 재발 방지 체크리스트

심종설 리뷰논문 audit v127·v148·v191 에서 반복적으로 발견된 결함 + 내가 audit 중 저질러 사용자 정정을 받았던 메타 실수. 각 에이전트는 자기 담당 패턴을 prompt 안 trigger word 로 사용.

---

## I. docx 본문 결함 13종

| # | 패턴 | 출처 사례 | 검출 방법 | 담당 agent |
|---|------|----------|----------|-----------|
| 1 | **Fig 이미지 docx 미삽입** | v188 Fig.7 캡션은 있는데 image 미임베드 (drawing 태그 6개 vs Fig 7개) | `<w:drawing>` 태그 카운트 vs `Fig N` 캡션 enumerate 1:1 | 2 |
| 2 | **Fig 라벨 오타** | v148 image 라벨 "L-OOPA" (본문은 "L-DOPA" 정상) | image 주변 텍스트·OCR·캡션 cross-check | 2 |
| 3 | **균주명 오기** | v191/v127 P054 "P. simplicissimum" → 실제 *P. glaucoroseum* (Chen 2024 PDF) | 본문 학명 grep → ref PDF main-text 직접 verify | 4·5 |
| 4 | **캡션 종 수 mismatch** | v127 C8 Fig.2 캡션 7종 (OH·, O·, O₃, H₂O₂, NO₃⁻, UV, N₂*) vs image 6종 | 캡션 enumerate vs 실제 종/항목 카운트 | 2 |
| 5 | **Abstract 약속 vs 매핑 비대칭** | v127 C3 Abstract "[7,11,12] 세 실험 → 3축" 약속, 실제 매핑 1:N | Abstract 약속 enumerate → §X 매핑 매트릭스 작성 | 3 |
| 6 | **§X 약속 §결론 recap 누락** | v127 C4 §4.4 "TRL·단가·GMO 세 항목 §5 재정리" → §5 GMO 누락 | "§N 에서 재정리" + 실제 §N 부재 grep | 3 |
| 7 | **ref 묶음 오류** | v191 M3 "[20,21] Sm/USY 수소화분해" → [20] Sm/USY 미사용 (촉매 없는 H₂) | 묶음 인용의 각 ref 를 따로 verify | 4·5 |
| 8 | **정의 충돌** | v191 C5 P052 "호흡 보존율 = 1 − yield" vs P053/P065 "호흡 보존율 = yield" | 동일 용어 다중 정의 grep + 수학 충돌 검사 | 6·8 |
| 9 | **오타류** | v191 C3 "Cas9d", v191 C4 "생전력" (재생전력) | 알려진 약어 fuzzy match + 한국어 형태소 |  1·6 |
| 10 | **주어/서술 호응 오류** | v127·v148 "전세포 촉매는 효소 정제 공정이 불필요하다" (이중 주격) | 이중 주격 패턴 + 호응 mismatch | 1 |
| 11 | **학명 이탤릭 누락** | v191 M11 *I. sakaiensis*, *P. putida* 등 모두 정자체 | non-italic 학명 grep (대문자 1글자 + . + 소문자 단어) | 7 |
| 12 | **약어 정의 순서 역전** | v127 H1 L-DOPA P012 첫 등장 → P014 정의 / PAW P035 → P057 | 첫 등장 idx > 정의 idx 검출 | 6 |
| 13 | **mg/g vs wt% scale 오판** | v127 C5 RESOLVED — abstract "3 mg/g" vs pilot "0.2 wt%" 가 같은 scale 의 다른 expression | abstract 만으로 mismatch 판단 금지, main-text 재확인 의무 | 4·5 |

---

## II. 자기방어 패턴 (내가 audit 워크플로에서 저지른 메타 실수)

### M1. `target_version` 필드 누락한 tracks JSON

v191→v193 컨벤션 위반 history. patch script 인라인으로만 진행 → cumulative needle 책임 영원히 남음. 사용자가 retrospective 작성 효용 < 비용 판단으로 정리.

**규칙**: STAGE prompt 가 `--simjongseol` 모드에서 tracks JSON 작성 지시할 때 `target_version: "v{N+1}"` 필드를 **반드시** 포함시키도록 명시.

### M2. ref 연도 ≥ 2020 정책 자동 적용

사용자 메모리 (`feedback_no_2020_policy.md`) 명시. 자동으로 2020 이전 ref 를 reject 하지 말 것. 사용자가 명시적으로 요청할 때만 적용.

**규칙**: agent7 (인용·ACS) 가 ref 점검할 때 연도 기준 자동 필터링 금지. 단, ACS 포맷·et al·DOI 검증은 정상 수행.

### M3. PDF abstract 만으로 mismatch 판단

v127 C5 RESOLVED 사례: Tournier [3] 의 "3 mg/g" (abstract scale) vs "0.2 wt%" (pilot scale) 이 같은 수치의 다른 표현임을 처음 mismatch 로 잘못 보고. PDF main text 재확인 후 정합 확인.

**규칙**: agent4·5 가 ref PDF 정합성 검사할 때 abstract 만 보고 mismatch 판단 금지. main text + supplementary 직접 read 후 보고.

### M4. in-place docx 수정

`python-docx` 로 docx 열어 같은 경로에 save 하는 행위 금지. 항상 patch script → 새 버전 파일명.

**규칙**: STAGE prompt 에 "in-place 수정 금지" 명시. patch script 는 출력 경로를 반드시 `<basename>_v{N+1}.docx` 또는 `<basename>_patched.docx` 로.

### M5. 자동 수정 시도

snapshot.py 의 5개 검사 중 FAIL 이 나도 자동 수정 시도 금지. 사용자에 보고만. (심종설 CLAUDE.md §2.4 명시)

**규칙**: 본 스킬도 동일 정책. read-only + 보고 + STAGE prompt 산출까지만. 실제 patch 작성·실행은 별도 세션.

### M6. 보고서 출력 언어

사용자 메모리 (`feedback_korean_output.md`) — 정리·연구 출력은 한국어. 본문/라벨 한국어, 고유명사·엔진·코드는 pass-through.

**규칙**: 보고서·prompt 본문 한국어. `severity = Critical/Major/Minor` 라벨, ref 인용 (저자명·DOI), 파일명, 변수명, schema 키, git commit 은 영문.

### M7. caveman 톤 적용

사용자가 caveman 모드 활성화한 세션에서 본 스킬을 호출했을 때, 스킬이 산출하는 **보고서·STAGE prompt 본문** 은 정상 학술 톤 유지. caveman 압축은 사용자 메시지 응답에만 적용. 학술 문서는 정밀도가 우선.

**규칙**: SKILL.md §5.3 에 명시.

---

## III. 사용 방법

각 agent prompt 는 본 파일을 read 필수. 자기 담당 패턴 (위 표의 "담당 agent" 열) 에 한해 trigger word 로 활용. 다른 agent 담당 패턴은 같은 결함 발견했어도 보고 안 함 (중복 방지).

agent6 통합 모드 (`--agents 7`) 에서는 agent6 담당 패턴 (8 일부·9 일부·12) 을 agent7 prompt 에 추가 섹션으로 통합.
