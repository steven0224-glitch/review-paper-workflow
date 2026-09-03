# 최종 통합 검수 보고서 — 플라즈마_미생물_플라스틱분해_리뷰_v229.docx

**검수 대상**: `C:/Users/<you>\OneDrive\문서\Claude\Projects\서강\심종설 리뷰논문 작성\플라즈마_미생물_플라스틱분해_리뷰_v229.docx`
**검수 일자**: 2026-06-11
**검수 방식**: dual-team 교차검증 (정합·수치 / 문체·논리), 8축 · 25 에이전트 · 3-lens cross-verify + 타이브레이커
**모드**: `--dual-team --simjongseol`

**검수 영역**: ①한국어 문법·문체·AI-ism ②Figure/Table 무결성 ③논리·문맥·전환 ④ref PDF primary ⑤ref PDF secondary ⑥용어·약어·단위 ⑦인용·ACS·학명 italic ⑧수학·수치

---

## 0. 종합 결론

v229 는 **Critical 0 / Major 0** 의 출간 직전 완성도. 정합·수치 팀이 제기한 Major 2건(P050 Royer L-DOPA 환산)은 1차 증거로 phantom 기각됐고, 남은 **CONFIRMED 13 Minor + 3 Info** 는 전부 cross-confirm 신뢰도. 가장 실질적인 항목은 ① Table 2 R4 L-DOPA 25.4 vs 원문 25.3 mM 수치 불일치, ② Table 4 캡션 축 번호 순서 ≠ 표 열·Fig.8 순서, ③ P112 'L-DOPA 연 수백 톤' 출처 [23] 오귀속. 나머지는 hk(AI-tell) 군집·italic 커버리지·약속 recap 비대칭 등 polish.

| 우선순위 | 건수 | 영역 | 신뢰도 분포 |
|---------|------|------|------------|
| Critical (출간 전 반드시 수정) | **0** | — | — |
| Major (수정 권고) | **0** | — | (정합팀 2건 제기 → 전부 phantom 기각) |
| Minor (가독성·완성도) | **13 (+1 부활)** | 수치·표 정합 3, 인용 2, hk 군집 4, italic/orphan/SD 3, recap 1 | CONFIRMED(cross) 12 / partial 1 / +collateral 1 |
| Info (관찰) | 3 | hk 권고형·명사화, 장전환 | CONFIRMED(cross) 3 |
| 🆕 추가 인용 권고 | 0 | — | — |

> **신뢰도** (dual-team): `CONFIRMED(both)`=양팀 독립 발견 / `CONFIRMED(cross)`=교차확인·adjudicated / `partial` / `LOWCONF` / `DISPUTED` / `NOTE`. v229 는 both=0 (입력 view 완전 분담), 전부 cross-confirm.

---

## 1. Critical 항목 (출간 전 반드시 수정 — 0건)

**없음.** v229 본문에서 출간을 막는 결함은 검출되지 않음.

---

## 2. Major 항목 (수정 권고 — 0건)

**없음.** 정합·수치 팀(adversarial)이 P050 에서 Major 2건을 제기했으나, 독립 adjudicator 가 Royer[10] 원문을 직접 재현해 **둘 다 오탐(phantom)으로 기각**:

- **(기각) P050 "동일 batch 오기재"** — Royer L819/L827/Fig4e 기준 84%(analytical)·41%(isolated)·5.0 g/L·193 mg 은 동일 scaled-up single batch 의 서로 다른 metric. 본문 '동일 batch' 진술은 **정확**.
- **(기각) P050 "83% purity 미지지 가정"** — Royer L510 "83% purity for HSF waste"가 verbatim 실재(NMR 측정 순도, L648 0.83 scaling factor 보강). 본문 환산은 **ref 측정값 적용**으로 정당.

→ 이 항목은 수정 대상 아님. 오히려 v229 본문이 원문에 충실함을 dual-team 이 입증.

---

## 3. Minor 항목 (가독성·완성도 — 13건 CONFIRMED + 1 부활)

### 3.1 수치·표 정합 (Agent 8 / 4 · 정합팀)
- **m1 [Table 2 R4]** `CONFIRMED(cross)` — L-DOPA 농도 **25.4 mM 표기, 원문 25.3 mM** (P050 의 83%/84% 와도 내부 충돌). 현재: `25.4 mM`. 조치: 표 셀을 원문 verbatim `25.3 mM` 통일(또는 산출식 25.36 반올림 각주), 83%↔84% 는 `84% conversion`(원문)으로 통일. 본문 P050 에 mM 표기 없어 표 단독 정정으로 영향 한정.
- **m6 [P062]/[Table 3b R2]** `CONFIRMED(cross)` — Chen[11] HDPE T1 중량손실 **SD ±0.64%→±0.6% 절사**(SD 전파 0.65↔0.69%p). 본문이 PDF body 표값 0.6 과 일치하므로 정정 강제 없음 — 일관화 원하면 0.64 채택 시 전파값 0.69%p 갱신 또는 1자리 반올림 정책 명시.
- **m8 [P038] Tournier[7]** `partial` — 본문 WT LCC plateau **'약 52%' vs PDF '53% conversion'** (1%p figure-read 편차). 엄밀화 원하면 '약 53%'로 정정. 영향 경미.

### 3.2 인용·귀속 (Agent 7 / 5 · 정합팀)
- **m2 [P112]** `CONFIRMED(cross)` — **'L-DOPA 연 수백 톤' 출처를 [23] 귀속**, 1차 근거는 Royer[10]. 조치: 생산량 근거를 `[10]` 귀속 또는 `[10,23]` 병기. [23] 단독 귀속 부적절.
- **m4 [Fig.5/P054] 1층 라벨** `CONFIRMED(cross)` — Fig.5 1층 **'PETase·MHETase 연속'을 [7](Tournier=LCC)에 귀속**. 조치: [3] 또는 [8] 보조 인용 추가, 또는 [7]은 'LCC-ICCG 정제 효소'로만 한정(Table 2 R1 정합).

### 3.3 Figure/Table 정합 (Agent 2 · 정합팀)
- **m3 [Table 4 캡션/P082] vs [Fig.8/P081]** `CONFIRMED(cross)` — **Table 4 캡션 rubric 축 번호 순서 ≠ 표 열·Fig.8 축 순서**. 조치: 캡션 rubric 번호를 표 열 헤더·Fig.8 축 순서(탄소전환율→기질범위→조건온화성→가치밀도→저유해성→재생전력)와 일치하도록 (2)(3)(4) 재배열.

### 3.4 본문 배치·표기 (Agent 1/2 · 정합팀)
- **m5 [P048]** `CONFIRMED(cross)` — PP 항목 뒤 **adipic acid 주석 orphan**(잘못된 폴리머에 인접). 조치: adipic acid 주석을 LDPE/HDPE carbon efficiency 정의 구절 옆으로 이동, 또는 PP 항목과 인접 끊어 별도 문장/괄호 분리.
- **m7 [P049]/[P060]/[P136]** `CONFIRMED(cross)` — **italic 인벤토리 학명 커버리지 누락**(4 binomial 미검증: Acinetobacter baylyi full, Chlorella spp., C. pyrenoidosa, C. sorokiniana). 조치: italic 스캐너 정규식을 해당 속·'spp.'까지 확장 후 재스캔하여 run.italic 직접 확인.
- **m14 [P050] (부활)** ⚠ `collateral-drop` — 단위+조사 spacing **`0.9 g/L 를`**(공백 → `0.9 g/L를`). 엔진이 P050 locKey 충돌로 false-drop 했으나 실재 spacing 결함. 사용자 직접 확인 권고.

### 3.5 논리·약속 recap (Agent 3 · 문체팀)
- **m9 [P108]/[P112] vs [P005]/[P098]** `CONFIRMED(cross)` — **기여(iii) 단가 '자릿수 추정($3–4/kg)' 약속이 §5 recap 에서 비대칭 누락**. 조치: P108 또는 P112 에 '$3–4/kg(광역 $2.5–5/kg) 자릿수 추정' 한 구절 추가하여 abstract 가 기여로 명명한 부분을 결론에서 동등 recap.

### 3.6 한국어 문체·AI-tell (Agent 1 / hk · 문체팀)
- **m10 [P090][P092][P096][P110]** `CONFIRMED(cross)` — hk **C-1/C-6/C-7 '세 갈래+첫째/둘째/셋째' 열거·헤딩요약 박스 공식 반복**. 조치: 각 군집 1~2 항목 산문화 또는 'X·Y·Z 세 측면' 압축 후 비대칭 전개.
- **m11 [P031][P060]** `CONFIRMED(cross)` — hk **A-15/H-3 추상주어 '본 종설은~제시한다' + 지시어 '이는/이를' 과의존**. 조치: 일부 직접 단언 환원, 주어 생략·행위 직서술, 지시어 구체 명사 치환.
- **m12 [P114]** `CONFIRMED(cross)` — hk **D-7 결론 결말 'X에서 Y로 재정의된다' 변환 슬로건**. 조치: 직접 단언('플라스틱은 폐기물이 아니라 탄소 공급원이 된다')으로 환원.
- **m13 [P021][P036][P050][P103][P111]** `CONFIRMED(cross)` — hk **A-2 '통해/통한' 수단·경로 처리 5회 반복**. 조치: '이로써/~하여/~함으로써' 분산 교체.

### 3.7 Info (관찰 — STAGE 제외)
- **i1 [P092][P094][P102][P110]** — hk I-4/A-6 권고형 결말 '과제로 남긴다' + '이를 바탕으로' 반복.
- **i2 [P020]** — hk F-4 '-성/-적/-화' 명사화 누적(45+회, 대부분 표준 학술어 → 유지 가능).
- **i3 [P033]–[P035]** — §3 도입 backward bridge 부재(단 P031 forward pointer 가 이미 연결 형성 → Info급).

---

## 4. 🆕 추가 인용 후보

**없음.** secondary ref 점검(Agent 5)에서 신규 인용 후보 미식별. 현 25건이 주장을 충분히 뒷받침.

---

## 5. 검증이 통과한 항목 (confidence signal)

| 영역 | 검증 결과 |
|------|----------|
| Figure/Table baseline | `<w:drawing>` 9 = Fig 캡션 9 = Fig enumerate 1–9 **1:1 일치** ✓ |
| permanent callout | Table 3a·3b 본문 호출 PASS ✓ |
| Royer[10] L-DOPA 환산 | P050 '동일 batch'·'83% purity'·1.30 mmol 환산 모두 **원문 정합** (adjudicator 재현 확인) ✓ |
| anchor 4건 정의↔사용 | Scally[5]/Ji[12] WCA 106.3°→31.7°/Chen[11]/Royer[10] §4.1 일관 ✓ |
| 인용 무결성 | references 25건 본문 호출 1:1, orphan 미검출 ✓ |
| 약속-recap | 기여 4건 중 (i)(ii)(iv) §5 recap 정상, (iii)만 비대칭(m9) |

---

## 6. 축별 발견 분포 (dual-team rebucket)

| 축 | 영역 | Crit/Major/Minor | 우세 신뢰도 |
|----|------|------------------|------------|
| ② Fig/Table | figtable-integrity, 캡션↔본문 | 0/0/2 (m3·m5) | CONFIRMED(cross) |
| ③ 논리·전환 | 약속매핑 | 0/0/1 (m9) + Info i3 | CONFIRMED(cross) |
| ④/⑤ ref PDF | anchor·표 출처·secondary | 0/(2 phantom)/3 (m1·m6·m8) | cross-confirm; Major 기각 |
| ⑦ 인용·ACS·italic | citation, italic | 0/0/3 (m2·m4·m7) | CONFIRMED(cross) |
| ⑧ 수학·수치 | num-arith | 0/0/1 (m1 공유) | CONFIRMED(cross) |
| ①/hk 문체·AI-tell | 문법·hk 환산 | 0/0/4 (m10–m13) + Info i1·i2 | CONFIRMED(cross) |
| ⑥ 용어·단위 | term-unit | 0/0/1 (m14 부활) + 0 | collateral |

각 항목 정확한 P번호·원문 인용은 본 보고서 §3 및 `_parsed_result.json` 참조.

---

## 7. 수정 작업 추천 순서

Critical·Major 0건이므로 **필수 수정 없음**. 선택적 polish 순서:

### 선택 1차 — 수치·정합 (출판 품질 직결, 4건)
- [ ] m1 Table 2 R4: 25.4 → 25.3 mM, 83%→84% conversion 통일
- [ ] m3 Table 4 캡션 축 번호 재배열
- [ ] m2 P112 'L-DOPA 연 수백 톤' 출처 [10] 귀속
- [ ] m4 Fig.5 1층 라벨 인용 정정

### 선택 2차 — 표기·정합 (5건)
- [ ] m5 P048 adipic acid orphan 재배치 · m7 italic 4 binomial · m14 '0.9 g/L를' spacing · m6 Chen SD · m8 Tournier 52→53%

### 선택 3차 — hk(AI-tell) 문체 (4건 + Info)
- [ ] m9 §5 단가 recap 추가 · m10 열거 박스 산문화 · m11 추상주어·지시어 · m12 결말 슬로건 · m13 '통해' 분산

---

## 8. STAGE prompt 산출

**Critical 0 + Major 0 → 0-stage** (`stage_split_logic.md` §1 rule 1). 규정상 STAGE prompt 미생성, PROFESSOR_EVAL.md 만. 단 13 Minor 가 실재 결함이므로, 사용자 선택 시 선택적 Minor-cleanup Stage1 생성 가능(§3.1 AskUserQuestion).
