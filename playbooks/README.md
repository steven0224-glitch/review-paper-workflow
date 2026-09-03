# playbooks/ — 반복 결함 축적처

이 논문은 v85 → v236 까지 **263개 트랙 · 1,847건의 문단 편집 · 19회 감사**를 거쳤다.
그런데 `_supersessions.json` 기준 **편집의 80%(1,469/1,847)가 후속 편집에 덮여 사라졌다.**
같은 결함이 최대 **14회** 재발했고, 한 값은 **34버전을 생존**했다.

이 디렉토리는 그 재발을 멈추기 위한 것이다.

---

## 무엇이 문제였나

트랙 이력은 **무엇을 고쳤는지**는 완벽하게 남긴다. 남기지 않는 것은 **왜 그게 지적당했는지**다.
그래서 다음 감사가 같은 것을 다시 발견하고, 다시 고치고, 또 사라진다.

결정적 증거 하나: **조사 띄어쓰기 규칙은 `paper-final-check/assets/ai_isms_ko.md` §I 에
표까지 갖춰 이미 존재했다.** 그런데도 9회 재발했다.

> 규칙을 문서에 적는 것과, 매번 검사하는 것은 다른 일이다.

그래서 이 디렉토리의 중심은 규칙 목록이 아니라 **`check.py`** 다.

---

## 구성

| 파일 | 역할 |
|---|---|
| `check.py` | **결정론적 스캐너.** 자동 판정 가능한 9개 규칙을 "매칭 0건" 으로 검사 |
| `RULES.md` | 23개 규칙 전문 — 축 태그(K/F/L/P/S/T/A/M), 재발 횟수, 트랙 근거 |
| `OPEN_ITEMS.md` | v229 까지 살아남은 지적 + 감사 신뢰성 기록 + 손대면 안 되는 항목 |

---

## 쓰는 법

### 새 버전을 만든 직후

```bash
# 1) docx → 텍스트 (paper-final-check 를 돌렸다면 그쪽 fulltext.md 를 쓸 것)
python -c "
import zipfile,re; from pathlib import Path
z=zipfile.ZipFile('플라즈마_미생물_플라스틱분해_리뷰_v236.docx')
xml=z.read('word/document.xml').decode('utf-8')
paras=re.findall(r'<w:p[ >].*?</w:p>',xml,re.S)
out=[]
for p in paras:
    t=''.join(re.findall(r'<w:t[^>]*>(.*?)</w:t>',p,re.S))
    t=t.replace('&amp;','&').replace('&lt;','<').replace('&gt;','>')
    if t.strip(): out.append(t)
Path('playbooks/_fulltext.md').write_text('\n\n'.join(out),encoding='utf-8')
"

# 2) 검사
python playbooks/check.py playbooks/_fulltext.md
```

### 감사를 시작하기 전

`OPEN_ITEMS.md` 를 먼저 읽는다. **이미 아는 지적**과 **새로 나온 지적**을 구분하기 위함이다.
특히 §2.5 ACS cite-order 는 **의도적 보류 항목**이라 건드리면 안 된다.

### 8축 감사 에이전트를 띄울 때

각 에이전트에게 담당 축의 규칙만 주면 된다:

```bash
python playbooks/check.py playbooks/_fulltext.md --axis K   # agent1
python playbooks/check.py playbooks/_fulltext.md --axis F   # agent2
```

`RULES.md` 에서 해당 축 절을 프롬프트에 함께 전달한다.

---

## 규칙을 추가하는 규약

**같은 유형이 2회째 지적되면 추가한다. 1회는 사고, 2회는 패턴이다.**

1. `RULES.md` 에 규칙을 쓴다 — 축 태그 · 재발 횟수 · 트랙 번호 근거 포함
2. 정규식 판정이 가능하면 `check.py` 에 함수를 추가하고 **selftest 케이스도 함께** 추가
3. 자동화가 불가하면 `○` 로 남기고 해당 축 감사가 읽게 한다

`check.py --selftest` 는 **모든 규칙이 실제로 발동하는지** 확인한다. 죽은 검사가
배포되는 것을 막는 장치다 — 발동하지 않는 검사는 통과를 보장하는 게 아니라
아무것도 안 보고 있는 것이다.

---

## 정확도에 관하여

`check.py` 의 첫 버전은 v236 에서 73건을 보고했는데 그중 절반 이상이 오탐이었다
(참고문헌 행두 대괄호를 본문 인용으로 오인). 정밀도를 올려 34건으로 줄였다.

**오탐이 많은 검사는 무시당하고, 무시당하는 검사는 재발을 막지 못한다.**
규칙을 추가할 때 재현율보다 정밀도를 우선할 것. 놓친 결함은 8축 감사가 잡지만,
양치기 소년이 된 스캐너는 아무도 다시 돌리지 않는다.

`○` 규칙을 억지로 `⚙` 로 만들지 말 것. 자동화할 수 없는 판단이 존재한다.

---

## 경계

| 저장소 | 담는 것 |
|---|---|
| `playbooks/` | **이 논문에서 반복된 결함**과 재발 방지 규칙 |
| `tracks/` | 이미 적용된 변경 명세 (archive — 수정·삭제 금지) |
| `~/.claude/lessons/` | 도구·환경 교훈 (docx 처리 함정 등) |
| auto memory | 사람의 선호·정책 |

주기 감사는 `weekly-lint` 스킬이 한다 — `OPEN_ITEMS.md` 의 항목이 실제로 해결됐는데도
남아 있는지, 새 반복 패턴이 `RULES.md` 에 미등록인지 점검.
