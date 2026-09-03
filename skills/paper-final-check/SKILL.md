---
name: paper-final-check
description: 한국어/영어 학술 docx 리뷰논문 최종 점검. 8축(문법·Fig/Table·논리·ref PDF×2·용어·인용·수치) 병렬 audit, Critical/Major/Minor 분류, 교수 입장 평가, 단계별 적용 prompt 자동 생성. 트리거 "논문 점검" "최종 점검" "리뷰 점검" "audit" "/paper-final-check". 심종설 tracks/snapshot 컨벤션은 --simjongseol flag.
allowed-tools: Read, Glob, Grep, Bash, PowerShell, Write, Edit, Agent, AskUserQuestion, TaskCreate, TaskUpdate, Workflow
---

# paper-final-check

학술 docx 리뷰논문의 최종 점검 워크플로. 8개 병렬 에이전트가 동일 docx 를 서로 다른 축에서 검수 → 통합 보고서 + 교수 입장 평가 + 단계별 수정 prompt 까지 자동 산출한다.

이 스킬은 심종설 리뷰논문 v127·v148·v191 audit 워크플로를 일반화한 결과물이다. 동일 결함(Fig 이미지 미삽입, 균주명 오기, 약속-recap 누락, 외국어+조사 공백 등)이 매 버전 다시 발견된 경험을 체크리스트(`assets/recurring_mistakes.md`)로 굳혀 재발을 막는다.

---

## §0 사용 예시

```
/paper-final-check                              # cwd 최신 docx, 8 agents, full mode
/paper-final-check 논문.docx                     # 명시 경로
/paper-final-check 논문.docx --quick            # priority ref 7건 sampling
/paper-final-check 논문.docx --agents 7         # v127 7-agent 모드
/paper-final-check --simjongseol                # 심종설 tracks/snapshot/patch_vN 출력
/paper-final-check --refs "C:\path\to\refs" --lang en
/paper-final-check --dual-team                  # 2-팀 교차검증(고신뢰·비용 2배) — dual-team-review 엔진 경유
```

---

## §1 트리거 시 첫 액션 (앞 점검)

**반드시 이 순서대로 실행하고, 가드 단계에서 실패하면 즉시 abort 후 보고.**

### 1.1 args 파싱

| flag | 기본값 | 의미 |
|------|--------|------|
| `<positional .docx path>` | cwd 최신 mtime `*.docx` | 점검 대상 |
| `--full` / `--quick` | `--full` | full=ref PDF 1:1 main-text verify (v191), quick=priority 7건 sampling (v127) |
| `--agents 7` / `--agents 8` | `8` | 7=agent6 통합 (v127 모드), 8=v148/v191 모드 |
| `--simjongseol` | off | tracks·patch_vN_to_vN+1.py·snapshot.py 컨벤션 출력 |
| `--refs <dir>` | auto | ref PDF 디렉터리 명시 |
| `--lang ko/en` | `ko` | 보고서 출력 언어 |
| `--dual-team` | **off** | 8축을 2-팀(정합·수치 / 문체·논리)으로 교차검증. `dual-team-review` 엔진 경유. 평소 off(단일팀 §1.4), 최종·제출·고신뢰 점검에서만 on (§1.4-DT) |
| `--figures` | **off** | ref PDF figure-page 를 PNG 렌더(`_pdftxt\_figures\`)해 멀티모달 figure 검증(plot 곡선·scheme·이미지-표). `extract_ref_pdftxt.py --figures` 경유. `.txt` 로 부족한 그림 의존 점검에만 on |

### 1.2 앞 점검 가드 — 실패 시 즉시 abort

1. **docx 존재·zip 무결성**: `python -c "import zipfile; zipfile.ZipFile(path).testzip()"` 으로 검증. 실패 → abort.
2. **버전 충돌 검출**: 파일명에서 `vN` 추출 (regex `v(\d+)\.docx$`). 동일 N의 `archive/reviews/*_audit/` 존재 시 사용자에 확인. (기존 audit 덮어쓰기 방지)
3. **`--simjongseol` 가드**: `CLAUDE.md`, `tracks/README.md`, `scripts/snapshot.py` 셋 중 하나라도 부재면 flag 자동 해제 + 사용자에 통지. 셋 다 있어도 **존재만으로 자동 on 금지** — `CLAUDE.md`/`tracks/README.md` 가 심종설 컨벤션(`patch_v{N}_to_v{N+1}`·`target_version`·snapshot.py `--check`)을 실제 언급하는지 grep 으로 의미 확인 후 on (이름만 같은 비-심종설 프로젝트 오탐 누출 방지).
4. **ref PDF 디렉터리 탐지**: `--refs` 명시 없으면 docx_dir 하위에서 `참고문헌`, `refs`, `pdf`, `리뷰논문 참고문헌` 후보 순서대로 글롭. 없으면 사용자에 `AskUserQuestion`.
5. **PDF 인코딩 가드**: 디렉터리 안 `.pdf` 파일을 1개 열어 `PyPDF2.PdfReader` 또는 `pdfplumber` 로 페이지 1 read 시도. 실패 → 사용자에 통지 후 진행 여부 확인.
6. **`--figures` 가드**: `--figures` 지정 시 `fitz`(PyMuPDF) import 가능 여부 점검. 불가하면 flag 자동 해제 + 사용자 통지 (figure-page PNG 렌더는 fitz 자체 rasterizer 필요 — poppler 와 무관하나 fitz 는 필수). `.txt` 추출 경로는 fitz 없이도 동작하므로 영향 없음.
7. **프로젝트 playbook 탐지 — 있으면 필수 적용**: `<docx_dir>\playbooks\` 존재 시
   (abort 사유는 아님 — 없으면 조용히 건너뛴다):
   - **(a) `OPEN_ITEMS.md` 를 먼저 읽는다.** 여기에 **이미 아는 지적**과 **의도적 보류 항목**이 있다.
     보류 항목(예: 대상 저널 미확정 상태의 ACS cite-order)은 감사에서 발견되어도
     **Critical 로 격상하지 않고 "보류" 로 표기**한다. 이 파일에 기록된 과거 감사 오판
     (phantom Critical, 구버전 기준 지적)도 함께 읽어 같은 오판을 반복하지 않는다.
   - **(b) 결정론적 스캐너를 §1.3 산출물 직후 1회 실행**한다:
     `python <docx_dir>\playbooks\check.py <AUDIT_DIR>\fulltext.md --json`
     결과를 8축 에이전트 dispatch 의 `inputs` 에 포함한다. 정규식으로 이미 판정된 항목을
     에이전트가 다시 찾느라 토큰을 쓰지 않게 하고, 반대로 **에이전트가 놓쳐도 스캐너가 잡도록** 이중화한다.
   - **(c) `RULES.md` 의 해당 축 절**을 각 에이전트 prompt 에 함께 전달한다
     (축 코드 K/F/L/P/S/T/A/M 가 §2 8축과 1:1 일치).
   - **(d) 감사 종료 후**, 같은 유형이 **2회째** 지적된 항목은 `RULES.md` 에 추가할 것을
     보고서에 권고한다. 1회는 사고, 2회는 패턴이다.

   근거: 규칙이 문서에만 있고 검사가 없으면 재발한다. 심종설 프로젝트에서 조사 띄어쓰기 규칙은
   `assets/ai_isms_ko.md` §I 에 표까지 갖춰 있었음에도 **9회 재발**했고, 한 정량값은 34버전을
   생존했다. 이 단계는 그 재발을 끊기 위한 것이다.

### 1.3 출력 디렉터리 + 사전 산출물

```
<docx_dir>\archive\reviews\<YYYYMMDD_HHMM>_audit\
├── _meta.json               # docx path, args, timestamps
├── fulltext.md              # paragraph index dump (probe_template.py 산출)
├── drawing_count.txt        # <w:drawing> 카운트 + Figure 캡션 grep 비교
├── media_inventory.txt      # word/media/* 이미지 enumerate
├── italic_inventory.txt     # 학명 run-level italic 판정 (agent7 소비)
├── raw_token_sweep.txt      # 누출된 [P###] 문단 인덱스 토큰 (agent3 소비)
├── snapshot_check.txt       # --simjongseol 시 snapshot.py vN --check 결과 (snapshot_probe.py 산출)
├── agent1_hk_detection.json # (--dual-team 시) ai-tell-detector 선행 실행 결과 — 단일팀은 agent1 Step3 가 자체 산출
├── _pdftxt/<stem>.txt       # ref PDF 사전추출 텍스트 (poppler 부재·raw PDF read 폭주 회피)
├── _pdftxt/_manifest.json   # extract_ref_pdftxt.py 산출 ref→txt 매핑 (항상 생성)
├── _pdftxt/_figures/        # --figures 시: figure-page PNG + _index.json (멀티모달 검증)
└── (이후 agent 보고서들)
```

`scripts/probe_template.py` 를 `python probe_template.py <docx_절대경로> --audit-dir <audit_dir>` 로 실행 (argparse — 변수 치환·복사 불필요). 산출: `fulltext.md`·`drawing_count.txt`·`media_inventory.txt`·`italic_inventory.txt`·`raw_token_sweep.txt` 5종. Windows OneDrive 한글 경로 우회는 스크립트가 `open(...,'rb').read() → BytesIO` 로 처리.

**ref PDF 사전추출 (ref 정합 축·`--dual-team` 에 필수)**: `python {{SKILL_DIR}}\scripts\extract_ref_pdftxt.py "<ref_pdf_dir>" --out "<audit_dir>\_pdftxt"` 로 ref PDF 를 page-marked `.txt` 로 1회 추출(fitz→pdfplumber→pypdf 폴백, 한글경로 BytesIO 우회). **이유**: workflow/에이전트 샌드박스에 poppler(pdftoppm/pdfinfo) 미설치 → 에이전트가 PDF 원본 Read 시 rasterize 실패 + 단일 결과 7.5MB·트랜스크립트 27MB 폭주가 v225 dual-team audit 에서 관측됨(9× pdftoppm fail). 사전추출 `.txt` 를 inputs 로 주면 에이전트는 clean text 를 grep — pdftoppm 0, 비용·지연 급감. agent4·5(단일팀 모드)도 `.txt` 우선 소비. scanned-image PDF 만 FAIL 처리되어 그 항목만 원본 Read 폴백.

**figure 데이터 검증 필요 시 `--figures` 추가**: `.txt` 는 본문·캡션·표값(text)만 잡고 **그림 픽셀(plot 곡선·scheme·이미지-표)은 못 잡는다**. `--figures` 면 `_pdftxt\_figures\<ref>__p<N>.png`(figure-page 만 타겟 렌더 — MuPDF 자체 rasterizer, **poppler 불요**) + `_figures\_index.json`(ref→캡션→page→png 매핑) 산출. 에이전트는 'Royer Fig.4' 같은 figure-의존 claim 을 index 로 해당 PNG 만 Read(멀티모달 — 이미지 시각 확인)해 검증 — 27MB raw-PDF-삼키기와 반대로 필요한 PNG 만 타겟. 비용: 25 PDF ≈ 25초·~67MB(1회, 페이지당 0.11초). 대부분 claim 은 `.txt` 로 충분하니 figure 층은 그림 의존 점검에만 켠다.

**snapshot_check.txt 산출 (`--simjongseol` 일 때만)**: `python {{SKILL_DIR}}\scripts\snapshot_probe.py "<docx_dir>" v{N} "<audit_dir>"` 로 `snapshot.py v{N} --check` 를 실행해 `snapshot_check.txt` 를 audit 디렉터리에 만든다. §1.2 가드 3 은 snapshot.py *존재*만 확인하므로, 실제 pre-artifact 생성은 이 단계가 담당한다. (비-심종설이면 생략 — 산출물·inputs 참조에서 함께 제외.)

**agent1_hk_detection.json 산출 (`--dual-team` 일 때만 필수 — 단일팀은 §1.4 의 agent1 이 Step 3 에서 자체 산출하므로 선행 불요)**: `ai-tell-detector` 에이전트를 `fulltext.md` 에 1회 선행 실행해 `agent1_hk_detection.json`(genre=학술_리뷰논문, min_severity S2, include_document_level, 예외 E-2·J-3·B-1·B-2)을 audit 디렉터리에 산출한다. **결정론 게이트**: dual-team 라우팅(§1.4-DT) 진입 전 이 파일의 존재를 확인하고, 없으면 abort 후 재생성 — prose "필수" 만으로는 v225 우회 재발(humanize strict 통째 누락)이 가능하므로 파일 존재를 하드 전제로 둔다. 단일팀(§1.4)에서는 agent1 이 Step 3 에서 자체 호출하므로 별도 선행 불요.

### 1.4 에이전트 dispatch — 동시 launch

8개 에이전트를 **단일 메시지 안의 여러 Agent tool call** 로 동시 launch. agent4·5 는 ref PDF enumerate 후 dispatch 하므로 4·5 만 5초 정도 지연. 충돌 방지: 각 에이전트는 자기 고정 파일명(`agentN_*.md`) 으로만 write.

`--agents 7` 모드에서는 agent6 을 agent7 prompt 의 추가 섹션으로 통합하고 `agent6_*.md` 미생성.

각 에이전트 dispatch prompt 는 `prompts/agentN_*.md` 의 전체 내용을 `_shared_header.md` prefix 와 함께 전달. **전달 직전 prompt 내 `{{SKILL_DIR}}` 토큰을 이 스킬의 절대 디렉터리로 치환**한다 (유저·머신 무관 — 어느 계정/PC 에서 실행하든 동일 동작). 입력은 docx 절대경로, AUDIT_DIR 산출물 경로(`fulltext.md`·`drawing_count.txt`, agent7→`italic_inventory.txt`, agent3→`raw_token_sweep.txt`), ref PDF 디렉터리를 prompt 끝에 명시 주입. **`--figures` 시 `_pdftxt\_figures\_index.json` 경로도 agent4·5 prompt 끝에 주입** — agent4·5 가 figure-의존 claim 을 매핑된 PNG 로 멀티모달 검증.

### 1.4-DT `--dual-team` — 2-팀 교차검증 escalation (평소 off)

`--dual-team` 지정 시 §1.4 단일팀 8-에이전트 대신 **`dual-team-review` 스킬 엔진**으로 라우팅한다. 평소엔 off(단일팀이 기본·저비용); **최종·제출·지도교수·고신뢰** 점검에서만 on (토큰·시간 2배).

- **ai-tell-detector 선행 (필수 — dual-team 우회 버그 방지)**: dual-team 은 single-team 의 `agent1_korean_style.md`(Step 3 에서 `ai-tell-detector` 호출 → `agent1_hk_detection.json`)를 **쓰지 않는다**(generic worker 라우팅). 따라서 dual-team 모드에서도 §1.3 pre-artifact 단계에서 `ai-tell-detector` 에이전트를 `fulltext.md` 에 1회 선행 실행해 `agent1_hk_detection.json`(genre=학술_리뷰논문, min_severity S2, include_document_level, 예외 E-2·J-3·B-1·B-2)을 산출하고, 이 JSON 경로를 dual-team `inputs`(문체·논리 팀 B view + 공유 inputs)에 주입한다. 매핑(단일 권위: `agent1_korean_style.md` Step 4 — 임계값 0.15 등 변경은 거기서, line 99 task 임베드·아래 teamB inputs 주입은 그 직렬화 사본): S1 3회+→Major / S1 1~2회→Minor / S2 군집→Minor / `ai_tell_density`>0.15 면 한 단계 상향. ⚠ 탐지기가 fulltext 의 표-덤프 행(P>본문최대문단)을 prose 로 오인할 수 있으니 **유효 본문 [P###] cite 만 채택**. **누락 시 humanize-korean strict 탐지가 dual-team 에서 통째로 빠진다** (실증: v225 1차 재검에서 이 우회로 누락 → 사후 보강).
- **엔진**: `~/.claude/skills/dual-team-review/scripts/two_team_workflow.template.js` 를 `Workflow` 툴로 백그라운드 실행. §1.3 산출물(probe/snapshot)은 그대로 먼저 만든 뒤 args 로 전달.
- **args 매핑**:
  - `identity` = 대상 docx 단일 정체성 문자열 (예: `"<파일명> v{N}, <주제> 종설, 단일 docx"`) — 정체성 환각 방지.
  - **`task`** = 8축 점검 작업 설명. 엔진 arg-guard 가 `identity·task·inputs` 를 **필수**로 요구하고 누락 시 즉시 abort(`[dual-team] 필수 args 누락: task`) — leadPlanPrompt·workerPrompt·lensVerifyPrompt·adjudicatePrompt 의 작업 본문이라 빈 값도 불가. **반드시 전달 (이 키 누락이 --dual-team 첫 진입 실패의 원인).** 조립: **Workflow 호출 직전 메인스레드가 §2 8축 표 + docx 구조·약속 요약(probe `fulltext.md` 헤딩 인덱스)을 task 문자열로 직렬화** — placeholder 한 줄은 guard 만 통과시키고 로스터·점검을 환각시키므로 금지. **hk 매핑 임베드(필수)**: 엔진 generic workerPrompt 는 task+instruction+inputs 만 전달하므로 `agent1_hk_detection.json` severity 환산표(S1 3회+→Major / S1 1~2회→Minor / S2 군집→Minor / `ai_tell_density`>0.15 한 단계 상향 · 유효 본문 `[P###]` cite 만 채택)를 **task 본문에 임베드**해야 문체·논리 팀 worker 가 적용한다(§1.4-DT prose 에만 두면 worker 에 안 닿음). 이 임베드는 line 95 매핑(단일 권위 `agent1_korean_style.md` Step 4)의 직렬화 사본 — 사본이 아니라 그 표를 그대로 직렬화할 것.
  - `inputs` = §1.3 산출물 경로(`fulltext.md`·`drawing_count.txt`·`snapshot_check.txt`·**`agent1_hk_detection.json`**) + **`_pdftxt\*.txt` 사전추출 텍스트(권위 — raw PDF dir 아님)**. raw PDF dir 은 사전추출 FAIL(scanned) 항목 폴백으로만 명시. **figure-의존 점검(plot 값·scheme·이미지-표)이면 `--figures` 산출 `_pdftxt\_figures\_index.json` + PNG 경로도 inputs 에** — ref worker 가 'Royer Fig.4'→index→해당 PNG Read(멀티모달). figure 안 보는 축은 `.txt` 만(토큰 절약).
  - `teamA` = `{label:"정합·수치", focus:"축 2 Fig/Table·4·5 ref-PDF·7 ACS·8 수치 심층, 1·3·6 표준", persona:"adversarial"}` (高recall — 적극 결함 사냥).
  - `teamB` = `{label:"문체·논리", focus:"축 1 문법·3 논리·6 용어 심층 + 2 캡션↔본문, 4·5·7·8 표준", persona:"charitable"}` (高precision — 입력에서 증명 가능한 것만).
  - `outDir` = audit 디렉터리 절대경로(`<docx_dir>\archive\reviews\<ts>_audit`) — 메인스레드가 FINAL_SYNTHESIS·FINAL_REPORT 를 여기 기록. `maxWorkers` = 팀당 worker 상한(기본 8; 미지정 시 엔진 기본 8 폴백, docx 규모에 따라 6~8 권장).
  - prior 는 finder(발견)에만 — cross-verify·adjudicator 는 중립. A 의 과다flag 는 D.5 타이브레이커 + 호의적 B 가 거른다.
  - (a) 입력 view 분리(선택): `teamA.inputs` = 공유 산출물 + **`_pdftxt\*.txt`(ref 권위) + `--figures` 시 `_pdftxt\_figures\_index.json` + fulltext.md 우선**(ref·prose 층위), `teamB.inputs` = 공유 산출물 + **`_pdftxt\*.txt`(ref 권위 — line 107 따라 양 팀 공통) + docx zip/XML·media_inventory + `agent1_hk_detection.json` 우선**(구조·문체 층위). 1차 view 가 달라 input-맹점(italic·병합셀·drawing) decorrelation. 미지정 시 공유 inputs. ⚠ 엔진 `inputsFor(team)` 는 `team.inputs` 지정 시 공유 `args.inputs` 를 **무시**한다 — 권위 입력을 각 `team.inputs` *자체*에 넣어야 worker 에 도달. **ref 권위 `_pdftxt\*.txt` 는 ref 수치 축이 line 107 핵심 공통-view 대상이므로 teamA·teamB 양쪽 모두 포함**(teamA 단독이면 teamB ref worker 가 raw PDF 폴백→poppler 부재 폭주(v225) + ref 축 co-discovery 소실). `agent1_hk_detection.json` 같은 보조축 전용 입력만 비대칭(teamB) 분할.
  - (b) Phase D 가 재현/반증/대안 3-lens 다수결(검증 비용 cross-verify 3× — only-set 만이라 절대량 작음). 검증·타이브레이커는 union 입력이라 한쪽 view 만 본 발견도 공정 판정. union 에도 raw PDF 대신 `_pdftxt` 가 들어가 judge 재read 시 pdftoppm 실패·지연 없음(v225 에선 Phase D 교차검증이 PDF 재read 로 wall-clock tail 이었음 — 사전추출이 이를 제거).
  - **(과탈상관 주의)**: persona(c)+입력 view(a)+focus 를 셋 다 가르면 두 팀 발견 위치가 0 으로 겹쳐(`both=0`) "양팀 독립 co-discovery→최고신뢰" 티어가 안 켜진다(v225 관측). 핵심 축(예 Critical 가능성 높은 ref 수치)은 **두 팀 공통 view·중복 점검**을 의도하고, 분담은 보조 축에만 적용 권장.
  - 두 팀 모두 **8축 전체 점검(순수 중복)** + 강조 분담. 팀장 동적 로스터가 8축 메뉴에서 worker 구성.
- **산출 매핑**: 엔진 interleave 반환은 `{mode, rosters, teamA_lead, teamB_lead, both, aOnlyV, bOnlyV, adjudications, verdicts, final}`. 메인스레드가 **먼저 `dual-team-review/templates/FINAL_SYNTHESIS.md` 를 이 반환으로 채워** outDir 에 기록(엔진 에이전트는 schema-only·파일쓰기 금지). 이어 `final` 분류(`both`/cross-confirm/adjudicated/rescoped/partial→CONFIRMED(엔진 dispositionOf 5종 sub-confidence 전부 `final.topItems` 합류), `LOWCONF`, `DISPUTED`, 기각(phantom), `NOTE`(검증불가 관찰 — Info+무verdict), `_invariantWarnings`)를 `FINAL_REPORT.md`(신뢰도 열 — §1.4-DT 전용)·`PROFESSOR_EVAL.md`·STAGE prompt 로 승격 — 필드 매핑: `final.topItems`→FINAL_REPORT Critical/Major entry + 신뢰도열, `final.disputedItems`/`lowconfItems`/`noteItems`→해당 섹션, `teamA_lead.counts`/`teamB_lead.counts`→`FINAL_SYNTHESIS.md` §4 팀별 결과 (FINAL_REPORT.md §6 는 8축 agent 별 표이므로 팀 카운트로 못 채움 — findings 를 축 prefix K/F/L/P/S/T/A/M 로 재버킷해 행별 산출). CONFIRMED→STAGE 대상, DISPUTED·LOWCONF→STAGE 제외(사용자 판단/참고), 기각·NOTE→제외(NOTE 는 비결함 관찰이라 DISPUTED 와 구분 표기). `_invariantWarnings` 비어있지 않으면 원자료 확인.
- **신뢰도 정책 동일**: 엔진 에이전트는 schema-only, 파일 기록은 메인스레드(§5.1 in-place 금지와 정합). identity 가드레일 필수.

근거: v211 audit 에서 단일팀 reconcile 이 낸 거짓 Critical 5건을 2-팀 교차검증이 전부 잡아냄(실증). 평상시 단일팀으로 충분, 고신뢰가 필요할 때만 escalation.

---

## §2 8 에이전트 검수 축

| # | 축 | 주요 검사 |
|---|------|----------|
| 1 | 한국어 문법·문체·AI-ism | 외국어/약어+조사 공백, 닫는괄호+조사, AI tells (humanize-korean S1·S2 40+ 패턴 포함), 비문, 이중 주어, 번역투·접속사 남발·관용구 (A-1~A-19, D-1~D-7, H-1·H-3, I-1·I-4 등) |
| 2 | Figure/Table 무결성 | `<w:drawing>` 태그 수 vs 캡션 수 vs Fig N enumerate 1:1, 종 수 mismatch, 라벨 오타, 캡션 vs 본문 vs 표 모순 |
| 3 | 논리·문맥·전환 | Abstract 약속 enumerate → §1~§N 매핑 매트릭스, §X 약속 §결론 recap 누락, 장 전환 다리 |
| 4 | ref PDF 정합성 (primary) | 핵심 ref PDF main-text 직접 read → 본문 진술과 1:1 verify (균주명·수치·단위·통계·조건). **mg/g vs wt% scale 차이는 abstract 만으로 mismatch 판단 금지** |
| 5 | ref PDF 정합성 (secondary) | 보조 ref + 미인용 PDF 평가 → 추가 인용 후보 식별 |
| 6 | 용어·약어·단위 일관성 | 약어 첫 등장 idx vs 정의 idx, 단위 혼용 (°C/d/wt%/vol%/mg·g⁻¹), 표기 변형 (RONS vs ROS+RNS, OES/OAS) |
| 7 | 인용·ACS 포맷 | 저자 4인↑ et al, DOI resolve, 호출 형식 일관, references 1:1, 학명 이탤릭 |
| 8 | 수학·수식·수치 | 산술 verify, sensitivity grid 정렬, 분모 정의, 동일 용어 다중 정의 충돌 grep |

자세한 검사 로직은 `prompts/agentN_*.md` 참조. 반복 실수 패턴은 `assets/recurring_mistakes.md` 가 권위 있는 출처.

---

## §3 보고서 통합 (8개 에이전트 완료 후)

1. **8 보고서 read** → 각 보고서의 `## Critical / ## Major / ## Minor` 섹션 파싱
2. **`FINAL_REPORT.md` write** — `templates/FINAL_REPORT.md` 구조 따름. Critical 항목 본문 인용은 verbatim (≤15 단어) + 권고 + 근거 에이전트
3. **`PROFESSOR_EVAL.md` write** — `templates/PROFESSOR_EVAL.md` 구조. 출판 가능성·기여·약점 3·도달 수준 평가. Critical 항목 중 가장 무거운 3개를 약점으로 압축
4. **단계 분할 결정** — **`scripts/stage_split_logic.md` §1 이 단일 권위**(아래는 **비권위 대표 요약** — 충돌 시 §1 우선; 전체 분기·평가순서는 그 파일):
   - `Critical = 0 & Major = 0` → **0-stage**: STAGE prompt 미생성, `PROFESSOR_EVAL.md` 만
   - `Critical = 0 & Major ≤ 3` → **1-stage**: Stage1 단독(경량)
   - `Critical + Major ≤ 8` → **2-stage**: Stage1=Critical+Major, Stage2=Minor
   - `Critical + Major ≥ 9` → **3-stage**: Stage1=Critical, Stage2=Major, Stage3=Minor
   - Critical 단독 ≥ 7 → 무조건 3-stage 강제 (Critical 한 stage 에 몰아넣기엔 부담)
   - 조건이 겹치는 입력은 `stage_split_logic.md` §1 평가순서(특수케이스 0/1-stage 우선 → Critical≥7 → 2-stage → 3-stage)로 결정 — 본문 요약만 보고 0/1-stage 를 빠뜨리지 말 것

### 3.1 사용자 승인 (AskUserQuestion)

분할 결과 + 권고 등급을 사용자에 제시:

```
점검 결과: Critical N건 / Major M건 / Minor K건
권고: {2 또는 3}-stage 분할
  Stage 1: ... (X건)
  Stage 2: ... (Y건)
  (Stage 3: ... Z건)
적용 범위 어떻게?
  [이대로 적용 (권고)]  [일부만 적용]  [수동 분할 다시]
```

승인 후 STAGE prompt write.

---

## §4 STAGE prompt 산출 (뒤 점검 통합)

각 `STAGE{N}_PROMPT.md` 는 **새 세션에 그대로 붙여넣어 실행 가능한 self-contained 형태**. write 시 템플릿 내 `{{SKILL_DIR}}` 토큰은 현재 머신의 절대 스킬 경로로 치환해 기록한다 (새 세션엔 치환 로직 없음 — 경로가 concrete 여야 함). 5 섹션:

1. **사전 컨텍스트** — docx 절대경로, 이전 audit 디렉터리 경로, `--simjongseol` 시 CLAUDE.md·tracks·`scripts/snapshot.py` 위치 + 컨벤션 요약 (§1.2 가드 3 의 3-파일 불변식을 STAGE 세션에 그대로 전파 — snapshot.py 경로 누락 시 §4-4 검증 단계가 실행 불가)
2. **적용할 항목 enumerate** — `[P###]` 또는 `[Table N R# / Fig N]` 위치 + 현 텍스트 (verbatim ≤15 단어) + 권고 replacement + 근거 (어느 에이전트 어느 항목)
3. **작업 순서** — read → needle 확인 → patch.py 작성 → 실행 → verify. `--simjongseol` 이면 patch 파일명 `patch_v{N}_to_v{N+1}.py` + tracks JSON 작성 (`target_version` 필수)
4. **검증 (뒤 점검)** — `--simjongseol` 시 `python scripts/snapshot.py v{N+1} --check` 자동 실행 + 결과 보고. 일반 docx 면 needle grep + drawing 태그 재카운트 (`probe_template.py` 재실행) + 캡션·본문 cross-check. **검증 통과 후 §5.2 docx 배치 규칙 적용** — 루트엔 최신 1개만, 직전 버전들은 `archive/docx/` 로 이동
5. **롤백 조건** — 검증 FAIL 시 새 버전 폐기 (archive 로 옮기지 않음) + 원인 보고. 자동 수정 시도 금지

---

## §5 정책·금지 사항 (반복 실수 방지)

이 섹션은 내가 과거에 실제로 저지른 실수 + 사용자가 명시한 정책. 모든 에이전트와 STAGE prompt 가 준수해야 함.

### 5.1 절대 금지

- **in-place docx 수정**: 항상 patch script 경유. `python-docx` 로 docx 를 직접 열어 save 한 후 같은 경로에 덮어쓰는 행위 금지
- **tracks JSON `target_version` 필드 누락**: 누락하면 cumulative 책임이 영원히 남음. v191→v193 컨벤션 위반 history 가 메모리에 기록된 이유
- **ref 연도 ≥ 2020 정책 자동 적용**: 사용자 메모리 명시. 자동으로 2020 이전 ref 를 reject 하지 말 것
- **ref PDF abstract 만으로 mismatch 판단**: mg/g vs wt% 같은 scale 차이는 main-text 재확인 후에만 mismatch 보고 (v127 C5 RESOLVED 사례)
- **자동 수정 시도**: 본 스킬은 read-only + 보고 + STAGE prompt 산출까지. 실제 patch 작성·실행은 별도 세션 (STAGE prompt 실행) 에서만 수행

### 5.2 필수 행동

- 출력 언어 한국어 (`--lang en` 명시 시 영어). 코드·파일명·git commit·schema 키는 영문
- 8개 에이전트 dispatch 는 **단일 메시지 안의 다중 Agent call** (병렬). 순차 dispatch 금지 — 시간 낭비
- 본문 인용은 항상 verbatim ≤ 15 단어 (저작권·재현성)
- 모든 보고서 항목은 `[P###]` 또는 `[Table N R# / Fig N]` 위치 명시
- snapshot.py 존재 시 `--check` (light) 호출. milestone keyword 등장 시에만 `--all` (heavy). 단 **STAGE3(최종 stage)은 milestone 산출 목적상 키워드 무관 `--all`** (templates/STAGE3 + stage_split_logic.md §3 정합 — 이 예외만 키워드 게이팅 밖)
- **`--simjongseol` docx 배치 (사용자 정책, 2026-06-02 명시)**: 새 `v{N+1}.docx` 산출 후 프로젝트 루트에는 **최신 버전 하나만** 남기고, 직전까지의 모든 `플라즈마_미생물_플라스틱분해_리뷰_v{*}.docx` 는 `archive/docx/` 로 **이동**(move, 삭제 아님). 즉 루트 = 최신 truth 1개, 나머지 전 버전 = `archive/docx/`. (중간발표 등 버전 체인 밖 문서는 건드리지 않음. 이름 충돌 시 이동 전 확인.)

### 5.3 caveman 모드 등 톤 정책

스킬 보고서·STAGE prompt 본문은 정상 한국어. 사용자가 명시적으로 "caveman 모드" 요청 안 했으면 caveman 적용 금지 — 학술 문서 prompt 라 정밀도가 우선.

---

## §6 기존 워크플로 재현성

| 원본 audit | 재현 명령 |
|-----------|----------|
| v127 (7 agents, abstract+priority) | `--agents 7 --simjongseol --quick` |
| v148 (8 agents, full) | `--agents 8 --simjongseol --full` |
| v191 (8 agents, full) | `--agents 8 --simjongseol --full` |
| 일반 한국어 학술 docx | (flag 없음, default) |
| 일반 영어 학술 docx | `--lang en` |

---

## §7 참고 파일

- `assets/recurring_mistakes.md` — 13개 반복 실수 패턴 + agent 매핑
- `assets/ai_isms_ko.md` — 한국어 AI tells, 외국어+조사 공백 규칙
- `assets/acs_format_rules.md` — ACS 인용 포맷 (et al, DOI, italic)
- `assets/recap_promise_patterns.md` — Abstract 약속 → recap 매핑 검출 규칙
- `assets/severity_rubric.md` — Critical/Major/Minor 분류 기준
- `prompts/_shared_header.md` — 8 에이전트 공통 머리말
- `prompts/agent{1..8}_*.md` — 각 축 prompt
- `scripts/probe_template.py` — paragraph dump + drawing 태그 카운트
- `scripts/extract_ref_pdftxt.py` — ref PDF → page-marked `.txt` 사전추출 (fitz→pdfplumber→pypdf 폴백) + `--figures` 시 figure-page PNG·`_index.json` 렌더
- `scripts/snapshot_probe.py` — 심종설 snapshot.py wrapper (snapshot_check.txt 산출)
- `scripts/stage_split_logic.md` — 0/1/2/3-stage 분기 규칙 (단일 권위)
- `templates/FINAL_REPORT.md`, `templates/PROFESSOR_EVAL.md`, `templates/STAGE{1..3}_PROMPT.md`
