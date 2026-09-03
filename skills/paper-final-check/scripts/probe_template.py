"""
probe_template.py — paragraph dump + drawing 태그 카운트 + media enumerate

사용법:
    python probe_template.py <docx_path> [--audit-dir <dir>]

산출 (audit_dir 안에):
    fulltext.md          — paragraph index dump ([Pxxx] 형식)
    drawing_count.txt    — <w:drawing> 태그 수 + Fig N 캡션 grep 결과
    media_inventory.txt  — word/media/image* enumerate + sha256

Windows OneDrive 한글 경로 대응: docx 를 BytesIO 로 우회 read.
"""
import sys
import io
import os
import re
import argparse
import zipfile
import hashlib
import datetime


def utf8_stdout():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')


def read_docx_bytes(docx_path):
    """한글 경로 우회 — open binary 후 BytesIO."""
    with open(docx_path, 'rb') as f:
        return f.read()


def dump_paragraphs(docx_bytes, out_path):
    """python-docx 로 paragraph index dump."""
    from docx import Document
    buf = io.BytesIO(docx_bytes)
    d = Document(buf)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(f"# Paragraph dump\n\n")
        f.write(f"Generated: {datetime.datetime.now().isoformat()}\n\n")
        f.write(f"Total paragraphs: {len(d.paragraphs)}\n\n")
        f.write("---\n\n")
        for i, p in enumerate(d.paragraphs):
            text = p.text
            f.write(f"[P{i:03d}] {text}\n\n")
        if d.tables:
            f.write("\n---\n\n## Tables\n\n")
            f.write("> ⚠ 아래 'Table N' 은 python-docx **0-기반 열거 인덱스**일 뿐 문서 캡션 라벨(Table 1/2/3a…)과 무관하다. "
                    "인덱스와 캡션 번호 불일치를 결함으로 보고하지 말 것 — 표 객체 수 = 캡션 수 인지만 확인.\n\n")
            for ti, t in enumerate(d.tables):
                f.write(f"### Table (dump index {ti} — 캡션 라벨 아님)\n\n")
                for ri, row in enumerate(t.rows):
                    cells = [c.text.replace('\n', ' / ') for c in row.cells]
                    f.write(f"R{ri}: " + " | ".join(cells) + "\n")
                f.write("\n")


def count_drawings(docx_bytes, out_path):
    """word/document.xml 에서 <w:drawing> 태그 카운트 + Fig 캡션 grep."""
    buf = io.BytesIO(docx_bytes)
    with zipfile.ZipFile(buf) as z:
        try:
            xml_bytes = z.read('word/document.xml')
        except KeyError:
            with open(out_path, 'w', encoding='utf-8') as f:
                f.write("ERROR: word/document.xml not found in docx zip\n")
            return
    xml_text = xml_bytes.decode('utf-8', errors='replace')
    drawing_count = len(re.findall(r'<w:drawing[\s>]', xml_text))
    pic_count = len(re.findall(r'<pic:pic[\s>]', xml_text))

    # Fig/Table 캡션 grep (python-docx text 기반 재추출)
    # P6 fix: 라인선두 앵커로 '진짜 캡션'(Fig. N. … / Table N. …)만 카운트.
    #         본문 중간의 'Fig. 6 참조' 류 호출은 mention 으로 분리 집계(노이즈 차단).
    from docx import Document
    d = Document(io.BytesIO(docx_bytes))
    fig_cap_re = re.compile(r'^\s*(Fig(?:ure)?\.?|그림)\s*(\d+)\s*[.．]', re.IGNORECASE)
    fig_mention_re = re.compile(r'(Fig(?:ure)?|그림)\s*\.?\s*(\d+)', re.IGNORECASE)
    tbl_cap_re = re.compile(r'^\s*(Table|표)\s*(\d+[a-z]?)\s*[.．]', re.IGNORECASE)
    tbl_mention_re = re.compile(r'(Table|표)\s*\.?\s*(\d+[a-z]?)', re.IGNORECASE)
    fig_captions, tbl_captions = [], []
    fig_mentions, tbl_mentions = set(), set()
    for i, p in enumerate(d.paragraphs):
        mf = fig_cap_re.match(p.text)
        if mf:
            fig_captions.append((i, mf.group(0).strip(), p.text[:120]))
        for mm in fig_mention_re.finditer(p.text):
            fig_mentions.add(mm.group(2))
        mt = tbl_cap_re.match(p.text)
        if mt:
            tbl_captions.append((i, mt.group(0).strip(), p.text[:120]))
        for mm in tbl_mention_re.finditer(p.text):
            tbl_mentions.add(mm.group(2).lower())

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(f"# drawing/figure inventory\n\n")
        f.write(f"Generated: {datetime.datetime.now().isoformat()}\n\n")
        f.write(f"## counts\n\n")
        f.write(f"`<w:drawing>` tags: {drawing_count}\n")
        f.write(f"`<pic:pic>` tags: {pic_count}\n")
        f.write(f"Fig captions (line-start): {len(fig_captions)}  |  Fig mentions (본문 호출 고유 번호): {sorted(fig_mentions, key=lambda x:int(x))}\n")
        f.write(f"Table captions (line-start): {len(tbl_captions)}  |  Table mentions: {sorted(tbl_mentions)}\n")
        f.write("> 캡션=라인선두 'Fig. N.'/'Table N.' 만. mention=본문 중간 호출(참조). 둘은 의도적으로 분리 — mention 수가 캡션보다 많은 건 정상.\n\n")
        f.write(f"## Fig caption list\n\n")
        for idx, label, snippet in fig_captions:
            f.write(f"- [P{idx:03d}] **{label}**: {snippet}...\n")
        f.write(f"\n## Table caption list\n\n")
        for idx, label, snippet in tbl_captions:
            f.write(f"- [P{idx:03d}] **{label}**: {snippet}...\n")
        f.write(f"\n## Sanity check\n\n")
        if fig_captions:
            max_fig = max(int(re.search(r'\d+', label).group()) for _, label, _ in fig_captions)
            f.write(f"- Highest Fig N in captions: **{max_fig}**\n")
            f.write(f"- `<w:drawing>` tags: **{drawing_count}**\n")
            if max_fig > drawing_count:
                f.write(f"- ⚠ **MISMATCH**: Fig N highest ({max_fig}) > drawing tags ({drawing_count}). 일부 Figure 미삽입 가능성\n")
            elif max_fig < drawing_count:
                f.write(f"- ℹ drawing tags ({drawing_count}) > Fig captions ({max_fig}). 캡션 미부여 image 또는 schematic 가능\n")
            else:
                f.write(f"- ✓ drawing tags = Fig N highest = {drawing_count}\n")


def inventory_media(docx_bytes, out_path):
    """word/media/* enumerate + sha256."""
    buf = io.BytesIO(docx_bytes)
    rows = []
    with zipfile.ZipFile(buf) as z:
        for name in z.namelist():
            if name.startswith('word/media/'):
                data = z.read(name)
                sha = hashlib.sha256(data).hexdigest()[:16]
                rows.append((name, len(data), sha))
    rows.sort()
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(f"# media inventory\n\n")
        f.write(f"Generated: {datetime.datetime.now().isoformat()}\n\n")
        f.write(f"Total media files: {len(rows)}\n\n")
        f.write("| path | size (bytes) | sha256[:16] |\n")
        f.write("|------|-------------|-------------|\n")
        for name, sz, sha in rows:
            f.write(f"| {name} | {sz} | {sha} |\n")


def inventory_italics(docx_bytes, out_path):
    """P5 fix: 학명(scientific name) 이탤릭 검증용 run-level 서식 덤프.
    fulltext.md 는 서식 평탄화로 이탤릭을 잃으므로, 여기서 run.italic 을 직접 읽어
    학명 후보가 이탤릭인지(yes/no/partial) 판정한다. ACS 학명 이탤릭 점검의 권위 출처.
    """
    from docx import Document
    d = Document(io.BytesIO(docx_bytes))

    # 약어 속명(S. cerevisiae) + 전체 이명(Ideonella sakaiensis) 후보
    sci_re = re.compile(r'\b([A-Z]\.\s?[a-z]{3,}|[A-Z][a-z]{3,}\s[a-z]{3,})\b')
    # 흔한 오탐 제외(문장 첫 단어 등): 알려진 속/종 토큰 화이트리스트 보조
    GENERA = ('Ideonella', 'Escherichia', 'Saccharomyces', 'Pseudomonas', 'Aspergillus',
              'Penicillium', 'Chlamydomonas', 'Rhodococcus', 'Comamonas', 'Bacillus',
              'Clostridium', 'Yarrowia', 'Cupriavidus')

    def char_italic_map(para):
        """문단 텍스트 각 문자의 italic 여부 list."""
        flags = []
        for run in para.runs:
            it = bool(run.italic)
            flags.extend([it] * len(run.text))
        return flags

    def scan(paras, scope):
        rows = []
        for i, p in enumerate(paras):
            txt = p.text
            if not txt:
                continue
            flags = char_italic_map(p)
            for m in sci_re.finditer(txt):
                name = m.group(1)
                # 약어속명이거나 화이트리스트 속명으로 시작하는 이명만 채택
                if not (re.match(r'^[A-Z]\.', name) or name.split()[0] in GENERA):
                    continue
                s, e = m.span(1)
                seg = flags[s:e] if e <= len(flags) else []
                if seg and all(seg):
                    status = 'italic'
                elif seg and any(seg):
                    status = 'PARTIAL'
                else:
                    status = 'NOT-italic'
                rows.append((scope, i, name, status))
        return rows

    rows = scan(d.paragraphs, 'body')
    # 표 셀 스캔(학명은 표에도 등장)
    for ti, t in enumerate(d.tables):
        for ri, row in enumerate(t.rows):
            for ci, cell in enumerate(row.cells):
                rows.extend([(f"table{ti}.R{ri}C{ci}", -1, n, s)
                             for (_, _, n, s) in scan(cell.paragraphs, 'tbl')])

    bad = [r for r in rows if r[3] in ('NOT-italic', 'PARTIAL')]
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("# italic inventory — 학명 이탤릭 검증 (P5)\n\n")
        f.write(f"Generated: {datetime.datetime.now().isoformat()}\n\n")
        f.write(f"학명 후보 총 {len(rows)}건, **이탤릭 아님/부분 {len(bad)}건**\n\n")
        f.write("> run.italic 직접 판독. status=italic(정상) / NOT-italic(이탤릭 누락) / PARTIAL(일부 run 만)\n")
        f.write("> ⚠ 약어속명 첫 등장 full-term 정의·문장 첫 단어 오탐 가능 — NOT-italic/PARTIAL 만 검토하면 충분.\n\n")
        if bad:
            f.write("## ⚠ 이탤릭 누락/부분 (검토 대상)\n\n")
            for scope, idx, name, status in bad:
                loc = f"[P{idx:03d}]" if idx >= 0 else f"[{scope}]"
                f.write(f"- {loc} `{name}` → **{status}**\n")
        f.write("\n## 전체 학명 후보\n\n")
        for scope, idx, name, status in rows:
            loc = f"[P{idx:03d}]" if idx >= 0 else f"[{scope}]"
            mark = '✓' if status == 'italic' else '✗'
            f.write(f"- {mark} {loc} `{name}` ({status})\n")


def sweep_raw_index_tokens(docx_bytes, out_path):
    """누출된 raw paragraph-index 토큰(P###) 검출.

    본문 prose 에 [P049] 같은 문단 인덱스가 자연어로 노출된 편집 사고를 잡는다
    (예: '모듈 §4.3 P082', 'titer 25.4 mM; P045)' — v219 audit 누락분).
    화학/생화학 명칭(P450 cytochrome, P700/P680 광계 반응중심 등)은 화이트리스트로 제외.
    추가 신호: 토큰 숫자가 문단 인덱스 범위(< 총 문단수) 안이면 누출 가능성 높음으로 표시.
    """
    from docx import Document
    d = Document(io.BytesIO(docx_bytes))
    # 문단 인덱스가 아닌 표준 과학 약칭 — 오탐 제외
    WHITELIST = {
        'P450', 'P700', 'P680', 'P870',            # cytochrome / 광계 반응중심
        'P53', 'P38', 'P21', 'P16', 'P65', 'P50',  # 단백질·MAPK·cyclin·NF-κB
        'P22',                                       # phage
    }
    token_re = re.compile(r'(?<![A-Za-z0-9])P\d{2,3}\b')
    n_para = len(d.paragraphs)
    hits = []
    for i, p in enumerate(d.paragraphs):
        txt = p.text
        for m in token_re.finditer(txt):
            tok = m.group(0)
            if tok in WHITELIST:
                continue
            in_range = int(tok[1:]) < n_para  # 문단 인덱스 범위 내면 누출 의심
            s, e = max(0, m.start() - 45), min(len(txt), m.end() + 45)
            ctx = txt[s:e].replace('\n', ' ')
            hits.append((i, tok, in_range, ctx))
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("# raw paragraph-index 토큰 sweep\n\n")
        f.write(f"Generated: {datetime.datetime.now().isoformat()}\n\n")
        f.write(r"패턴 `(?<![A-Za-z0-9])P\d{2,3}\b`" + f", 화이트리스트 제외: {sorted(WHITELIST)}\n")
        f.write(f"총 문단수: {n_para} (토큰 숫자 < {n_para} 이면 '문단 인덱스 범위 내' = 누출 의심)\n\n")
        if not hits:
            f.write("## 결과: none\n\n본문에 누출된 raw 문단 인덱스 토큰 없음. ✓\n")
        else:
            f.write(f"## ⚠ 검출 {len(hits)}건\n\n")
            f.write("| 위치 | 토큰 | 인덱스 범위? | 문맥 (±45자) |\n")
            f.write("|------|------|------------|-------------|\n")
            for i, tok, in_range, ctx in hits:
                flag = '예(누출 의심)' if in_range else '아니오(용어 가능)'
                f.write(f"| [P{i:03d}] | `{tok}` | {flag} | …{ctx}… |\n")
            f.write("\n> '예(누출 의심)' = 토큰 숫자가 문단 인덱스 범위 내 → prose 에 노출된 raw 문단 토큰일 가능성. 직접 확인 후 제거 권장.\n")
            f.write("> '아니오' = 범위 밖 → 화학/표준 용어 가능성. 필요 시 WHITELIST 에 추가.\n")


def main():
    utf8_stdout()
    parser = argparse.ArgumentParser()
    parser.add_argument('docx_path', help='absolute path to .docx')
    parser.add_argument('--audit-dir', default='.', help='output directory')
    args = parser.parse_args()

    if not os.path.isfile(args.docx_path):
        print(f"ERROR: docx not found: {args.docx_path}", file=sys.stderr)
        sys.exit(1)
    # P7 가드: 산출물 경로를 절대경로로 고정해 에이전트가 엉뚱한 audit 디렉터리 fulltext.md 를
    #          Glob 으로 잡는 사고 방지. 출력 디렉터리·docx 를 절대경로로 echo.
    args.docx_path = os.path.abspath(args.docx_path)
    args.audit_dir = os.path.abspath(args.audit_dir)
    if not os.path.isdir(args.audit_dir):
        os.makedirs(args.audit_dir, exist_ok=True)

    print(f"Probing: {args.docx_path}")
    print(f"Output dir: {args.audit_dir}")

    docx_bytes = read_docx_bytes(args.docx_path)
    print(f"Read bytes: {len(docx_bytes)}")

    # 무결성 check
    try:
        with zipfile.ZipFile(io.BytesIO(docx_bytes)) as z:
            bad = z.testzip()
            if bad:
                print(f"ERROR: corrupted entry: {bad}", file=sys.stderr)
                sys.exit(2)
    except zipfile.BadZipFile:
        print(f"ERROR: not a valid zip / docx", file=sys.stderr)
        sys.exit(2)

    fulltext_path = os.path.join(args.audit_dir, 'fulltext.md')
    drawing_path = os.path.join(args.audit_dir, 'drawing_count.txt')
    media_path = os.path.join(args.audit_dir, 'media_inventory.txt')

    dump_paragraphs(docx_bytes, fulltext_path)
    print(f"  wrote {fulltext_path}")

    count_drawings(docx_bytes, drawing_path)
    print(f"  wrote {drawing_path}")

    inventory_media(docx_bytes, media_path)
    print(f"  wrote {media_path}")

    italic_path = os.path.join(args.audit_dir, 'italic_inventory.txt')
    inventory_italics(docx_bytes, italic_path)
    print(f"  wrote {italic_path}")

    sweep_path = os.path.join(args.audit_dir, 'raw_token_sweep.txt')
    sweep_raw_index_tokens(docx_bytes, sweep_path)
    print(f"  wrote {sweep_path}")

    print("Done.")


if __name__ == '__main__':
    main()
