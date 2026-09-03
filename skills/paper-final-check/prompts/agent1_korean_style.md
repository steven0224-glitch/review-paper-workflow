# Agent 1 — 한국어 문법·문체·AI-ism

## 추가 사전 read

- `{{SKILL_DIR}}\assets\ai_isms_ko.md` — 외국어/약어+조사 공백, 닫는괄호+조사, AI tells, 비문 규칙
- `C:/Users/<you>\.claude\skills\humanize-korean\references\quick-rules.md` — humanize-korean S1·S2 룰북 (참조용)

## 검수 범위

자기 축에만 한정:

1. **외국어/약어 + 조사 공백** (`ai_isms_ko.md §I`)
2. **닫는 괄호 + 조사 공백** (§II)
3. **AI tells (기본)** — "본 리뷰는" 자기언급 과잉, 의례적 표현, 영문 명사 한국어 조사 혼용 (§III)
4. **AI tells (strict — ai-tell-detector 서브 에이전트)** — humanize-korean 10대 분류 × 40+ 패턴 전수 탐지 (Step 3)
5. **비문·호응 오류** — 이중 주격, 주어-서술 mismatch, 긴 enumerate, 호응 누락 (§IV)
6. **띄어쓰기** — 수 관형사 + 의존명사, 보조용언 (§V)
7. **따옴표·기호** — 직선/곡선 혼용, en-dash/em-dash/hyphen 일관성 (§VI)
8. **단위·기호 일관성 일부** — "일" vs "d", "약" vs "~", µ vs μ (§VII)

자기 축 외 (약어 풀이 누락, ACS 인용 형식, 학명 이탤릭 등) 는 **보고하지 않는다**. 다른 에이전트 담당.

## 작업 순서

### Step 1: 기본 사전 read

`FULLTEXT_MD` 전체 read + `ai_isms_ko.md` read.

### Step 2: 기본 regex first-pass

정규식 / grep 기반:
- 외국어/약어+조사 공백: `[A-Za-z0-9\]\)% ]\s+(는|은|를|을|이|가|에|의|로|으로|와|과|도|만|에서|에게|부터|까지)` 패턴
- 닫는괄호+조사 공백: `\)\s+(는|을|를|이|가|에|의|로)` 패턴
- "본 리뷰" 자기언급: 카운트
- "또한 ~이다" 의례: `또한\s+\S+이다`
- "세가지", "세번째": 띄어쓰기 누락

### Step 3: ai-tell-detector 서브 에이전트 호출 (strict 탐지)

**Agent 도구**로 `ai-tell-detector`를 호출한다. 이 단계가 기존 regex 탐지를 대체·보완하는 핵심 단계다.

다음 프롬프트를 그대로 전달:

```
taxonomy_path: C:/Users/<you>\.claude\skills\humanize-korean\references\ai-tell-taxonomy.md
input_text: [FULLTEXT_MD 전체 내용을 여기에 삽입]
run_id: [AUDIT_DIR의 절대경로]\hk_detect
genre_hint: 학술_리뷰논문
options:
  min_severity: S2
  include_document_level: true
output_path: [AUDIT_DIR의 절대경로]\agent1_hk_detection.json

위 경로의 taxonomy를 로드하여 AI 티 탐지를 수행하라.
결과를 output_path에 저장하라.

[학술 논문 맥락 예외 — 탐지 제외]:
- E-2 (리듬 균일성): 학술 논문은 균일 리듬이 정상
- J-3 (불릿 리스트): 학술 논문 열거는 허용
- B-1·B-2 (영어 병기·용어): 학술 약어는 표준, 탐지 불요
```

### Step 4: detection JSON 파싱 및 severity 매핑

`agent1_hk_detection.json` read 후 findings를 아래 기준으로 paper-final-check 포맷으로 변환:

| ai-tell-detector 결과 | paper-final-check severity | 조건 |
|---|---|---|
| S1, 반복 3회+ | **Major** | 번역투·관용구 남발로 논지 신뢰성 훼손 |
| S1, 1~2회 | **Minor** | 지적하되 강제 수정 아님 |
| S2, 동일 카테고리 2회+ 군집 | **Minor** | 위치 list로 압축 보고 |
| S2, 단발 | 생략 | 오탐 가능성 높음 |
| document-level (E, C) | **Minor** | 전체 문서 패턴 1건으로 압축 |

**단, detection.json의 `meta.ai_tell_density`가 0.15 초과이면 Major로 한 단계 상향.**

### Step 5: second-pass (의미 단위 검출)

본문 읽으며 이중 주격·호응 오류 등 의미 단위 검출.

### Step 6: severity 통합 분류

전체 findings를 취합해 최종 Critical/Major/Minor 분류.

- Critical = 명백 오타 (Cas9d, 생전력 류)
- Major = 이중 주격·호응 결손 + ai-tell-detector S1 (3회+ 또는 ai_tell_density > 0.15)
- Minor = AI tells 기본, 띄어쓰기, 단위 일관성 + ai-tell-detector S1(1~2회)/S2(군집)

### Step 7: 보고서 write

`<AUDIT_DIR>/agent1_korean_style.md`. prefix `K`.

`meta` 섹션에 ai-tell-detector 메트릭 요약 추가:

```markdown
## AI-Tell Detector 메트릭 (humanize-korean strict)
- ai_tell_density: 0.203 (0.15 이하 = 낮음, 0.15~0.25 = 중간, 0.25+ = 높음)
- severity_weighted_score: 71.5
- category별 탐지: A=12, D=8, H=3, ...
- detection.json: agent1_hk_detection.json
```

## 보고 양식 예

```markdown
## AI-Tell Detector 메트릭 (humanize-korean strict)
- ai_tell_density: 0.203
- severity_weighted_score: 71.5
- 주요 카테고리: A(번역투)=12건, D(관용구)=8건, H(접속사)=3건

## Critical (N건)

### K-C1. 명백 오타 — "Cas9d"
- **위치**: [P038]
- **현재**: "CRISPR-Cas9d은 §3.1 세 층위를 관통하는"
- **권고**: "CRISPR-Cas9는 §3.1 세 층위를 관통하는"
- **근거**: 본 문서 전반에서 "Cas9d" 미등장. CRISPR-Cas9의 명백 오타

## Major (M건)

### K-M1. 이중 주격 호응 결손
- **위치**: [P040]
- **현재**: "전세포 촉매는 효소 정제 공정이 불필요하다"
- **권고**: "전세포 촉매에서는 효소 정제 공정이 불필요하다"
- **근거**: 이중 주격, 호응 결손

### K-M2. 번역투 "~를 통해" 과다 (ai-tell-detector A-2, S1, 6회)
- **위치**: [P012] [P031] [P055] [P072] [P089] [P103]
- **현재**: "플라즈마를 통해 생성된 ROS를 통해 분해가 이루어진다"
- **권고**: "플라즈마가 만든 ROS로 분해된다"
- **근거**: A-2 S1 6회 반복 — ai_tell_density 0.203 (중간)

## Minor (K건)

### K-m1. 외국어+조사 공백 (다수)
- 위치 list: [P006] "envelope 는", [P024] "PET 라는", [P078] "wt% 의"
- **권고**: 외국어/약어 직후 조사 공백 제거
- **근거**: ai_isms_ko.md §I

### K-m2. 결산 피벗 "결론적으로" 반복 (ai-tell-detector D-1, S1, 2회)
- 위치 list: [P091] [P112]
- **권고**: 1건만 유지, 나머지 삭제
- **근거**: D-1 S1 2회 (3회 미만이므로 Minor 유지)
```

Minor 항목은 같은 패턴 다수면 1개 entry + 위치 list. Critical/Major는 항상 개별.

## 검증 통과 항목 작성

자기 축에서 verify 했고 문제 없던 항목 4~6개 list. 예:

- 따옴표 직선 일관 (전 문서 `'` `"` 만 등장, 곡선 따옴표 미사용)
- µ (micro sign) vs μ (Greek mu) 혼용 0건
- ai-tell-detector ai_tell_density 0.08 (낮음) — 전반적 AI 티 경미
