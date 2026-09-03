# CLAUDE.md — 심종설 리뷰논문 작성

이 프로젝트 디렉터리에서 작업할 때의 규칙.

---

## 1. 빌드 메커니즘 (반드시 먼저 이해할 것)

본 프로젝트의 working medium 은 **docx 자체** 이며, JSON → docx 빌드 파이프라인은 **존재하지 않는다.**

```
archive/docx/v{N}.docx                      (이전 버전 본문)
+ tracks/track_*.json                       (해당 버전에서 적용한 변경 명세 — change-spec)
+ scripts/patch_v{N}_to_v{N+1}.py           (해당 버전 전용 일회성 스크립트)
                ↓
플라즈마_미생물_플라스틱분해_리뷰_v{N+1}.docx   (다음 버전 본문, 루트에 위치)
```

- 현재 truth: 루트의 `플라즈마_미생물_플라스틱분해_리뷰_v{N}.docx` (가장 최신)
- 이전 버전: `archive/docx/`
- `tracks/*.json` 은 source 가 아니라 **이미 적용된 변경 사항의 archive**. 함부로 수정·삭제 금지.
- 자세한 내용은 `tracks/README.md` 참조.

---

## 2. 새 버전 산출 후 자동 회귀 검사 (필수)

Claude 가 새로운 `플라즈마_미생물_플라스틱분해_리뷰_v{N}.docx` 를 만들거나 수정한 직후 (patch 스크립트 실행, 직접 docx 편집, sub-agent 결과 등 어떤 경로든)에는 다음을 **자동으로 실행하고 결과를 보고**한다. 사용자가 명시적으로 요청하지 않아도 진행한다.

### 2.1 기본 — 매 버전 `--check` (산출물 없음)

```bash
python scripts/snapshot.py v{N} --check
```

`--check` = meta 를 메모리에서 빌드하여 회귀 검사 3개 (tracks_applied / permanent_callouts / kopub_family_ratio) 를 즉시 보고. **디스크에 아무것도 쓰지 않음.** 1~2초 소요.

검사 1·2 (text↔meta cited, image↔figure_count) 는 SKIP 처리됨 — 둘 다 영구 산출물 (text dump, image dir) 이 있어야 하는데 일상 cadence 에서는 archive 중복을 피하기 위해 만들지 않음. milestone 에서만 생성.

archive 자체는 v{N}.docx 파일 자체로 충분 (immutable archive). 회귀 시그널 (track 누락, callout 사라짐, 폰트 깨짐) 은 `--check` 의 3개 PASS/FAIL 로 즉시 감지됨.

### 2.2 milestone — `--all` (영구 산출물 생성)

사용자 메시지에 다음 중 하나라도 등장하면 `--check` 대신 `--all` 사용:

- "milestone", "마일스톤"
- "제출", "제출용", "submission"
- "출판", "게재", "publication"
- "지도교수", "심사", "리뷰", "review draft"
- "최종", "final"

```bash
python scripts/snapshot.py v{N} --all
```

산출물:
- `archive/text-dumps/v{N}_text.md`
- `archive/figures/v{N}/image{1..K}.<ext>` + `manifest.json`
- `archive/v{N}_snapshot_meta.json`
- crosscheck 5개 전부 (text↔meta cited, image↔figure_count, tracks_applied, permanent_callouts, kopub_family_ratio)

### 2.3 보고 형식

- `--check`: PASS/FAIL/SKIP 카운트. 산출물 경로 보고 안 함 (없으므로).
- `--all`: 산출물 경로 + crosscheck 통과 수.
- FAIL 이 있으면 항목명만 명시. raw detail 은 메타 JSON 참조 안내 (milestone 일 때).

FAIL 이 발생해도 자동 수정 시도 금지. 사용자 판단에 맡긴다.

### 2.4 실행 생략 조건

다음 경우엔 자동 실행 생략:
- patch 스크립트 작성만 하고 실행하지 않은 경우 (실행은 사용자가 별도 진행 예정)

---

## 3. docx 직접 수정 금지 원칙

기존 v{N}.docx 를 in-place 수정하지 말 것. 변경이 필요하면 항상 `patch_v{N}_to_v{N+1}.py` 신규 스크립트로 다음 버전을 만든다.

이전 버전 보존 의무:
- `archive/docx/v13~v{N-1}.docx` 삭제 금지
- `archive/text-dumps/`, `archive/figures/`, `archive/v{*}_snapshot_meta.json` 의 과거 버전 산출물 삭제 금지
- `tracks/track_*.json` 수정·삭제 금지

---

## 3.5 반복 결함 방지 — `playbooks/` (2026-07-20 신설)

`tracks/track_*.json` 전수 이력 분석 결과, **같은 결함이 최대 14회 재발**했고 한 값은 34버전을 생존했다.
편집의 80%가 후속 편집에 덮여 사라진다. 원인은 규칙의 부재가 아니라 **검사의 부재**였다 —
조사 띄어쓰기 규칙은 이미 있었는데도 9회 재발했다.

### 새 버전 산출 후 (§2 회귀 검사와 함께)

( `_fulltext.md`는 생성물 — 없으면 먼저 생성)
```bash
python playbooks/check.py playbooks/_fulltext.md
```

자동 판정 가능한 9개 규칙을 "매칭 0건" 으로 검사한다. `_fulltext.md` 생성법은
`playbooks/README.md` 참조 (paper-final-check 를 돌렸다면 그쪽 `fulltext.md` 를 쓸 것).

### 감사·수정 작업 전에 반드시

1. **`playbooks/OPEN_ITEMS.md` 를 먼저 읽는다** — 이미 아는 지적과 새 지적을 구분하기 위함.
   특히 §2.5 **ACS cite-order 는 의도적 보류 항목이라 건드리면 안 된다**
   (v225 결정: 대상 저널 정책 확인 전까지 무조건 손대지 말 것).
2. `playbooks/RULES.md` 에서 담당 축(K/F/L/P/S/T/A/M)의 규칙을 읽는다.

### 감사 결과를 수용하기 전에

이 프로젝트의 감사는 **두 번 스스로를 반증했다** (v203 재감사 상반, v211 Critical 5건 phantom
철회). `S1_v145` 는 감사를 그대로 따랐다가 **맞던 Chen OD 값을 틀리게 바꾼** 사례다.

- 원논문 수치는 **abstract 가 아니라 본문·표·그림**에서 확인한다 (규칙 11)
- 이전 트랙이 건드린 문자열을 다시 고칠 때는 그 트랙의 `verification_note` 를 먼저 읽는다 (규칙 22)
- 같은 값을 3회 이상 바꾼 이력이 있으면 **자동 수정을 멈추고 사용자에게 묻는다** (규칙 23)

### 같은 유형이 2회째 지적되면

`RULES.md` 에 추가한다. 1회는 사고, 2회는 패턴이다. 정규식 판정이 가능하면 `check.py` 에
함수 + **selftest 케이스**를 함께 추가한다 (죽은 검사 배포 방지).

---

## 4. 새 트랙 추가

새 변경 사항을 도입할 때는 `tracks/README.md` §4 의 가이드 따를 것:
- `tracks/track_{ID}_{slug}.json` 신규 작성
- **`target_version: "v{N+1}"` 필드를 반드시 포함** (§5 의 auto-aging 동작 트리거)
- `paragraph_edits[].needle` 은 신규 고유 substring (이전 버전에 미존재)
- `refs[]` 의 신규 ref 는 DOI resolve / ≥2020 / 피어리뷰 / et al 미사용 사전 검증
- `scripts/patch_v{N}_to_v{N+1}.py` 신규 작성하여 적용
- 적용 후 §2 의 자동 스냅샷이 needle 등장을 cross-check

---

## 5. supersession auto-aging (토큰 절약 정책)

`snapshot.py --check` 의 3번 검사 (`tracks_applied_all_PASS`) 는 **트랙 JSON 의 `target_version` 필드를 기준으로 자동 면제**한다.

- 트랙에 `target_version` 이 설정되어 있고 현재 docx 버전과 다르면 → 그 트랙의 needle/ref/table 검사는 자동 SKIP (auto-aged).
- 트랙에 `target_version` 이 없으면 → 종전 cumulative 검사 (모든 버전에서 needle 검색).
- 즉, **자기 버전이 지난 트랙은 더 이상 cumulative 책임을 지지 않는다**. 후속 버전이 그 needle 의 문구를 자연어로 바꾸어도 FAIL 이 나지 않는다.

### 5.1 운영 규칙

- **새 트랙 작성 시 `target_version` 필드를 빠뜨리지 말 것** — 이 필드가 없으면 그 트랙은 영원히 cumulative 책임을 진다.
- `_supersessions.json` 의 기존 535+ 건 entry 는 archive 로 그대로 둔다 (target_version 미설정 옛 트랙 호환용).
- `tracks/_supersessions.json` 신규 등록은 **다음 두 경우에만 필요**:
  1. 그 needle 을 가진 트랙이 `target_version` 필드 없이 작성된 옛 트랙 (현재 종전 archive 상태로 남은 것)
  2. 같은 버전 내에서 한 트랙이 다른 트랙의 needle 을 의도적으로 덮어쓰는 매우 드문 경우
- 그 외 (이전 버전 트랙의 needle 이 현 버전 본문에서 사라지는 경우) 는 auto-aging 으로 자동 처리되므로 **수동 supersession 등록 금지**.

### 5.2 snapshot.py 보고 형식

- PASS 시: `all needles & refs detected (N explicit superseded, M auto-aged (target_version older))`
- 처음 등장하는 auto-aged 카운트는 정상 동작 신호. M 이 누적해서 증가하는 것은 패치 누적의 자연스러운 결과.

