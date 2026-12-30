# paper-final-check

학술 docx 리뷰논문을 최종 점검하는 스킬이다. 8축으로 병렬 audit을 돌리고, 교수 입장 평가와 단계별 적용 prompt를 자동으로 만든다.

## 빠른 사용법

```
/paper-final-check                               # cwd 최신 docx, 8 agents, full mode
/paper-final-check 논문.docx                      # 명시
/paper-final-check 논문.docx --quick             # priority ref 7건 sampling
/paper-final-check 논문.docx --agents 7          # v127 7-agent 모드
/paper-final-check --simjongseol                 # 심종설 tracks/snapshot/patch_vN 컨벤션
/paper-final-check 논문.docx --figures           # ref PDF figure-page 도 PNG 렌더 (그림 데이터 검증)
/paper-final-check --refs "C:\path" --lang en
```

## 산출물

`<docx_dir>\archive\reviews\<YYYYMMDD_HHMM>_audit\` 디렉터리 안에 다음 파일이 생긴다.

| 파일 | 내용 |
|------|------|
| `fulltext.md` | docx paragraph index dump |
| `drawing_count.txt` | `<w:drawing>` 태그 + Fig 캡션 sanity check |
| `media_inventory.txt` | word/media/* enumerate |
| `italic_inventory.txt` | 학명 run-level italic 판정 (agent7 소비) |
| `raw_token_sweep.txt` | 누출된 [P###] 문단 인덱스 토큰 (agent3 소비) |
| `_pdftxt/` | ref PDF → page-marked .txt 사전추출 + `_manifest.json` (ref→txt 매핑), `--figures` 시 `_figures/` PNG·`_index.json` |
| `snapshot_check.txt` | (--simjongseol) snapshot.py --check 결과 |
| `agent1_hk_detection.json` | (--dual-team 선행 / 단일팀은 agent1 Step3 자체 산출) ai-tell-detector 실행 결과 (humanize/AI-tell 탐지, humanize 우회 방지 게이트) |
| `agent1_korean_style.md` | 한국어 문법·문체 보고서 |
| `agent2_fig_table.md` | Figure/Table 무결성 |
| `agent3_flow.md` | 논리·전환·약속-recap |
| `agent4_ref_primary.md` | primary ref PDF 정합 |
| `agent5_ref_secondary.md` | secondary + 미인용 PDF |
| `agent6_terms_units.md` | 약어·단위·표기 (7-agent 모드 시 미생성) |
| `agent7_citation_acs.md` | 인용·ACS·학명 이탤릭 |
| `agent8_math_facts.md` | 산술·수식·수치 |
| `FINAL_REPORT.md` | 통합 보고서 (Critical/Major/Minor 분류) |
| `PROFESSOR_EVAL.md` | 교수 입장 평가 (출판 가능성, 약점 3) |
| `STAGE1_PROMPT.md` | Stage 1 적용 prompt (새 세션에 그대로 입력) |
| `STAGE2_PROMPT.md` | Stage 2 prompt |
| `STAGE3_PROMPT.md` | (3-stage 일 때만) |

## 작동 원리

1. 앞 점검: docx zip 무결성, 버전 충돌, PDF refs 디렉터리, snapshot.py 존재 등을 먼저 확인한다.
2. 사전 산출물: `probe_template.py`로 paragraph dump와 drawing 카운트를 만든다. `extract_ref_pdftxt.py`로 ref PDF에서 page-marked .txt를 미리 추출한다 (fitz→pdfplumber→pypdf 폴백, 한글 경로 BytesIO 우회). `--figures`를 주면 figure-page PNG와 `_index.json`도 만든다.
3. 8 에이전트 병렬 dispatch: 각 에이전트는 자기 축만 검수하고 다른 축의 결함은 무시한다 (중복 방지).
4. 통합 보고서: 8개 보고서를 모아 Critical/Major/Minor를 합산하고 교수 입장 평가를 추가한다.
5. 단계 분할: Critical+Major 건수에 따라 0/1/2/3-stage를 자동으로 정한다 (전체 분기는 `scripts/stage_split_logic.md` §1만 따른다). 사용자가 승인하면 STAGE prompt를 만든다.
6. 뒤 점검: 각 STAGE prompt를 새 세션에서 실행할 때 needle 검증과 회귀 검사가 자동으로 포함된다.

## 디렉터리 구조

```
paper-final-check/
├── SKILL.md                          # 스킬 진입점
├── README.md                         # 본 파일
├── assets/                           # 검수 규칙·체크리스트
├── prompts/                          # 8 에이전트 prompt 템플릿
├── scripts/                          # probe_template.py, snapshot_probe.py, extract_ref_pdftxt.py, stage_split_logic.md
└── templates/                        # FINAL_REPORT, PROFESSOR_EVAL, STAGE prompt 템플릿
```

자세한 명세는 [SKILL.md](SKILL.md)에 있다.

## 과거 audit 호환

- `--agents 7 --simjongseol --quick` = v127 audit 재현
- `--agents 8 --simjongseol --full` = v148, v191 audit 재현
- (flag 없음) = 일반 한국어 학술 docx 점검

## 정책·금지 사항

이 스킬은 다음 사용자 정책을 자동으로 지킨다.
- in-place docx 수정 금지 (patch script 경유 의무)
- tracks JSON `target_version` 필드 누락 금지 (--simjongseol)
- ref 연도 ≥ 2020 자동 적용 금지
- ref PDF abstract 만으로 mismatch 판단 금지 (main-text 재확인 의무)
- 출력 한국어 (`--lang en` 명시 시 영어)
- 스킬은 read-only이고, patch는 STAGE prompt를 받은 새 세션에서 적용

자세한 패턴은 `assets/recurring_mistakes.md`에 있다.
