# Review Paper Workflow

> English: [README.md](README.md)

26페이지 분량의 국문 학부 리뷰논문("저온 플라즈마와 합성 미생물의 융합 기반 플라스틱 분해 기술 리뷰")을 v85부터 v237까지 152차례 개정하면서 Claude Code로 만든 작성·검수 도구와 컨벤션을 모은 저장소다. 논문 본문(docx)은 포함하지 않는다. 아직 공개하거나 제출하지 않은 학부 논문이고 추후 제출될 수 있기 때문이다. 여기에는 다시 쓸 수 있는 부분만 담았다. docx 초안을 8개 병렬 에이전트로 감사하는 Claude Code Skill, 반복되는 결함이 다시 나타나지 않게 막는 결정론적 스캐너와 규칙 파일, 스크립트 변경 이력을 불변 문서 아카이브에 묶는 버전·패치 컨벤션이다.

---

## 왜 이 저장소가 필요했나

프로젝트의 편집 이력을 나중에 분석해 보니(`playbooks/README.md`), 논문은 v85부터 v236까지 적용된 change-spec 263개, 문단 단위 편집 1,847건, 전체 감사 19회를 거쳤다. 그런데 편집의 80%(1,847건 중 1,469건)가 후속 편집에 덮여 사라졌다. 같은 유형의 결함이 최대 14회 재발했고, 잘못된 수치 하나는 34개 버전이 지나서야 발견됐다.

규칙은 이미 있었다. 외국어 용어 뒤 한국어 조사 띄어쓰기 규칙은 감사 스킬의 스타일 가이드에 표까지 넣어 문서화해 두었는데도 9회 재발했다. 규칙을 적어 두기만 하고 매 버전 검사하지는 않았기 때문이다. `playbooks/`는 이 문제를 줄이려고 만들었다. 같은 결함이 2회 재발하면 산문 규칙을 스크립트 검사로 옮겨 매 버전 자동으로 돌린다.

---

## Claude Code가 여기서 한 일

이 프로젝트에서 Claude Code는 네 가지 역할을 맡았고, 매 단계에서 무엇을 받아들일지는 저자인 내가 결정했다.

- 패치 스크립트 작성: 버전이 올라갈 때마다 JSON change-spec을 바탕으로 일회성 `patch_v{N}_to_v{N+1}.py`를 작성했다. 작업 중인 `.docx`는 직접 수정하지 않았다.
- 8축 감사: `paper-final-check` 스킬이 같은 초안에 8개 병렬 에이전트(한국어 문법·AI투 표현, Figure/Table 무결성, 논리·전환, 참고문헌 PDF 대조 2종, 용어·단위, 인용 형식·이탤릭, 수식·수치)를 띄운다.
- 듀얼팀 교차검증: `--dual-team` 모드에서는 두 팀(고재현율의 적대적 팀, 고정밀도의 우호적 팀)이 같은 문서를 각자 감사하고, 확정으로 보고하기 전에 서로의 발견을 교차검증한다.
- 플레이북 스캐너 작성: `playbooks/check.py`를 작성하고 확장했다. 판단이 필요했던 항목이 2회 재발하면 stdlib만 쓰는 결정론적 정규식 검사로 옮겼다.

Claude가 자기 산출물을 스스로 승인한 적은 없다. 감사 결과, 패치, 검수 단계는 모두 다음 버전으로 넘어가기 전에 내가 검토해서 수용하거나 반려했다.

---

## 저장소 구성

| 경로 | 내용 |
|---|---|
| `skills/paper-final-check/` | Claude Code Skill 본체: `SKILL.md`, `README.md`, `assets/`(규칙 레퍼런스), `prompts/`(에이전트별 지시문), `scripts/`(docx/PDF 사전추출 헬퍼), `templates/`(보고서 양식) |
| `playbooks/` | `check.py`(결정론적 스캐너, 자동 판정 가능한 9개 규칙, "매칭 0건" 게이트), `RULES.md`(재발 횟수가 붙은 23개 누적 규칙), `OPEN_ITEMS.md`, `README.md` |
| `scripts/snapshot.py` | 버전별 회귀 검사. `--check`는 메모리 내에서 3개 검사, `--all`은 마일스톤 산출물 생성 + 5개 크로스체크 |
| `conventions/` | `tracks-README.md`(change-spec/버전 스키마), `project-CLAUDE.md`(Claude Code가 매 세션 시작 시 읽었던 프로젝트 지침 파일) |
| `samples/` | 실제 감사 산출물 1건(`audit-report-v229.md`, `professor-eval-v229.md`)과 실제 change-spec 1건(`track-spec-sample.json`) |
| `paper/ABSTRACT.md` | 초록 영문 번역 + 영문 목차(논문 본문 자체는 미포함) |

---

## 워크플로: 버전 하나 기준

1. change-spec `tracks/track_{ID}_{slug}.json`을 새로 쓴다. 무엇을 왜 바꾸는지 적고 `target_version`을 붙인다.
2. 일회성 패치 스크립트 `scripts/patch_v{N}_to_v{N+1}.py`가 이 change-spec을 이전 `.docx`에 적용해 `v{N+1}.docx`를 만든다. `.docx`는 직접 수정하지 않는다.
3. `scripts/snapshot.py v{N+1} --check`를 바로 실행한다. 메모리 안에서 빠르게 끝나는 구조 회귀 검사로, 트랙 적용 여부, 영구 콜아웃 존재 여부, 폰트 패밀리 일관성을 확인한다.
4. 추출한 텍스트에 `playbooks/check.py`를 실행해, `RULES.md`에서 기계적으로 판정할 수 있는 모든 규칙이 "매칭 0건"인지 확인한다.
5. 정규식으로 판정할 수 없는 나머지 항목은 `paper-final-check`가 8개 에이전트를 띄워 감사한다. 최종본이나 고신뢰가 필요한 버전에서는 `--dual-team`으로 두 독립 팀이 같은 초안을 감사하고 서로의 발견을 교차검증한 뒤 병합한다.
6. 내가 통합 보고서(Critical/Major/Minor + 교수 입장 평가)를 검토해 수용·보류·반려를 결정한다. 반려·보류 사유는 `playbooks/OPEN_ITEMS.md`에 기록해 다음 감사가 같은 것을 다시 찾아내지 않게 한다.
7. 수용한 항목이 다음 change-spec이 되고, `v{N+2}`에서 같은 과정을 반복한다.

---

## 수치

| 항목 | 값 |
|---|---|
| 논문 분량 | 26페이지 |
| 버전 범위 | v85 → v237 (152개 버전) |
| track(change-spec) JSON 파일 수 | 268개 |
| 아카이브된 `.docx` 버전 수 | 231개 |
| 원본 프로젝트의 스크립트 수 | 326개 |
| 전체 감사 라운드 수 | 19회 |
| 재발 분석 대상 change-spec 수 (v85 → v236) | 263개 |
| 분석 대상 문단 단위 편집 수 | 1,847건 |
| 후속 편집에 덮여 사라진 편집 비율 | 80% (1,469 / 1,847) |
| 최다 재발 결함 | 14회 |
| 가장 오래 살아남은 오류 수치 | 34개 버전 |

---

## 실제 산출물 예시

`samples/`에는 실제 감사 결과 1건이 그대로 들어 있다. `audit-report-v229.md`와 `professor-eval-v229.md`이며, `--dual-team --simjongseol` 모드(8축·에이전트 총 25개)로 만들었다. 결과는 Critical 0 / Major 0 / Minor 13건이었다. 처음에는 적대적 팀이 본문의 한 수치 환산(원 논문의 배치 귀속, 순도 가정)에 대해 Major 2건을 제기했다. 독립 조정자(adjudicator)가 인용된 원논문 PDF를 직접 다시 확인한 뒤 두 건 모두 phantom(오탐)으로 기각했다. 논문 본문의 원래 서술이 맞았고 감사팀의 1차 판정이 틀렸다. 확정된 Minor 13건은 대부분 수치 표기 통일, 인용 귀속, 한국어 AI투 문체 패턴이었고 출판을 막을 만한 항목은 없었다. `samples/track-spec-sample.json`은 `conventions/tracks-README.md`가 정의한 형식의 실제 change-spec 1건이다.

---

## 스킬 재사용하기

`skills/paper-final-check`는 독립적으로 동작하는 Claude Code Skill이다. 다른 프로젝트에서 쓰려면:

1. 폴더를 `~/.claude/skills/paper-final-check/`(모든 프로젝트에서 사용 가능) 또는 `<프로젝트>/.claude/skills/paper-final-check/`(해당 프로젝트에 한정)로 복사한다.
2. Claude Code에서 `/paper-final-check paper.docx`를 실행한다(디렉터리에 docx가 하나뿐이면 `/paper-final-check`만으로도 된다).
3. 선택 플래그: `--dual-team`(두 팀 교차검증), `--simjongseol`(본 프로젝트의 tracks/patch/snapshot 컨벤션), `--figures`(참고문헌 PDF의 그림 페이지를 렌더해 시각적으로 검증), `--quick` / `--agents 7`, `--lang en`.

이 스킬은 읽기 전용이다. 보고서와 단계별 수정 프롬프트를 만들고, 논문 본문은 직접 수정하지 않는다.

---

## 포함하지 않은 것

- 논문 본문(`.docx`), 모든 버전(미공개 학부 논문이며 추후 제출될 수 있다).
- 감사 에이전트가 주장을 대조한 참고문헌 PDF 원문.
- 300개가 넘는 일회성 `patch_v{N}_to_v{N+1}.py` 스크립트와 `track_*.json` change-spec. change-spec만 실제 예시 1건을 `samples/`에 남겼다.

---

## 라이선스

MIT. 이 저장소의 도구(스킬, 스크립트, 컨벤션)에 적용된다. 포함하지 않은 논문 본문에는 적용되지 않는다.
