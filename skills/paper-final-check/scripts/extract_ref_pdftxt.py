#!/usr/bin/env python
# extract_ref_pdftxt.py — ref PDF 디렉터리를 (1) page-marked .txt + (2) figure PNG 로 사전추출.
#
# 왜: workflow 에이전트 샌드박스에 poppler(pdftoppm/pdfinfo) 미설치 → Read(pdf) 가
# 페이지 rasterize 시도하다 실패하고, 원본 PDF 직접 read 는 거대(단일 7.5MB 관측)·비효율.
# 메인스레드가 1회 추출해 주면 에이전트는 clean text 를 grep + 필요한 figure PNG 만 Read(멀티모달).
# (paper-final-check §1.3 / dual-team --dual-team 디스패치 전.)
#
# 사용:
#   python extract_ref_pdftxt.py "<ref_pdf_dir>" --out "<audit_dir>/_pdftxt"
#   python extract_ref_pdftxt.py "<ref_pdf_dir>" --out "<audit_dir>/_pdftxt" --figures        # figure PNG 도
#   옵션: --fig-dpi 110 (figure 렌더 해상도)  --all-pages (figure-page 만 말고 전 페이지 렌더)
#
# 텍스트 엔진 우선순위: fitz(PyMuPDF) → pdfplumber → pypdf. 셋 다 없으면 해당 PDF skip + 보고.
# figure 렌더: fitz 의 MuPDF 자체 rasterizer (poppler 불요). figure 가 있는 페이지만 타겟 렌더 →
#   plot 곡선·scheme·표 이미지 등 '.txt 가 못 잡는 그림 데이터'를 에이전트가 PNG 로 검증 가능.
#   _figures/_index.json 이 ref→figure 캡션→page→png 매핑을 제공(에이전트가 'Royer Fig.4'→해당 PNG).
# OneDrive 한글 경로: open(...,'rb').read()→stream 으로 우회(파일명 직접 open 회피).

import sys, io, os, glob, re, argparse, json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 라인 선두 figure 캡션. 'Fig. 3' / 'Figure 4b' / 'Fig 12' 등.
FIG_CAP = re.compile(r'(?im)^\s*(Fig(?:ure)?\.?\s*\d+[A-Za-z]?)\b')


# ---------- 텍스트 추출 ----------
def _extract_fitz(data):
    import fitz
    doc = fitz.open(stream=data, filetype='pdf')
    out = []
    for i, page in enumerate(doc):
        out.append(f'\n----- [page {i+1}] -----\n' + page.get_text('text'))
    doc.close()
    return ''.join(out)


def _extract_pdfplumber(data):
    import pdfplumber
    out = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for i, page in enumerate(pdf.pages):
            out.append(f'\n----- [page {i+1}] -----\n' + (page.extract_text() or ''))
    return ''.join(out)


def _extract_pypdf(data):
    from pypdf import PdfReader
    r = PdfReader(io.BytesIO(data))
    out = []
    for i, page in enumerate(r.pages):
        out.append(f'\n----- [page {i+1}] -----\n' + (page.extract_text() or ''))
    return ''.join(out)


TXT_ENGINES = [('fitz', _extract_fitz), ('pdfplumber', _extract_pdfplumber), ('pypdf', _extract_pypdf)]


def extract_text(path):
    with open(path, 'rb') as f:
        data = f.read()
    for name, fn in TXT_ENGINES:
        try:
            txt = fn(data)
            if txt and txt.strip():
                return data, txt, name
        except Exception:
            continue
    with open(path, 'rb') as f:
        return f.read(), None, None


# ---------- figure 렌더 (fitz — poppler 불요) ----------
def render_figures(data, stem, fig_dir, dpi, all_pages):
    """figure 가 있는 페이지(캡션 or 큰 임베드 이미지)만 PNG 로 렌더. [{page,png,captions}] 반환."""
    try:
        import fitz
    except Exception:
        return None  # fitz 없으면 figure 모드 불가
    doc = fitz.open(stream=data, filetype='pdf')
    entries = []
    for i, pg in enumerate(doc):
        txt = pg.get_text('text')
        caps = sorted(set(m.group(1).strip() for m in FIG_CAP.finditer(txt)))
        big = False
        try:
            parea = abs(pg.rect.width * pg.rect.height) or 1.0
            for info in pg.get_image_info():
                bb = info.get('bbox')
                if bb:
                    a = abs((bb[2] - bb[0]) * (bb[3] - bb[1]))
                    if a / parea > 0.12:
                        big = True
                        break
        except Exception:
            pass
        if not (all_pages or caps or big):
            continue
        pix = pg.get_pixmap(dpi=dpi)
        png_name = f'{stem}__p{i+1:02d}.png'
        with open(os.path.join(fig_dir, png_name), 'wb') as f:
            f.write(pix.tobytes('png'))
        entries.append({'page': i + 1, 'png': png_name, 'captions': caps,
                        'w': pix.width, 'h': pix.height})
    doc.close()
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ref_dir')
    ap.add_argument('--out', default=None)
    ap.add_argument('--figures', action='store_true', help='figure-page 를 PNG 로도 렌더')
    ap.add_argument('--fig-dpi', type=int, default=110)
    ap.add_argument('--all-pages', action='store_true', help='figure-page 만 말고 전 페이지 렌더')
    args = ap.parse_args()

    ref_dir = os.path.abspath(args.ref_dir)
    out_dir = os.path.abspath(args.out) if args.out else os.path.join(ref_dir, '_pdftxt')
    os.makedirs(out_dir, exist_ok=True)
    fig_dir = os.path.join(out_dir, '_figures')
    if args.figures:
        os.makedirs(fig_dir, exist_ok=True)

    pdfs = sorted(glob.glob(os.path.join(ref_dir, '*.pdf')))
    print(f'ref_dir: {ref_dir}')
    print(f'out_dir: {out_dir}   figures: {args.figures} (dpi {args.fig_dpi}{", all-pages" if args.all_pages else ""})')
    print(f'PDFs: {len(pdfs)}')

    manifest, fig_index, ok, fail, n_png = [], {}, 0, 0, 0
    fitz_unavailable = False
    for p in pdfs:
        stem = os.path.splitext(os.path.basename(p))[0]
        data, txt, eng = extract_text(p)
        if txt is None:
            print(f'  [FAIL] {stem}  (no engine extracted text — scanned-image?)')
            fail += 1
            manifest.append({'pdf': os.path.basename(p), 'txt': None, 'engine': None, 'chars': 0})
            continue
        with open(os.path.join(out_dir, stem + '.txt'), 'w', encoding='utf-8') as f:
            f.write(txt)
        ok += 1
        rec = {'pdf': os.path.basename(p), 'txt': stem + '.txt', 'engine': eng, 'chars': len(txt)}

        if args.figures:
            ents = render_figures(data, stem, fig_dir, args.fig_dpi, args.all_pages)
            if ents is None:
                fitz_unavailable = True
                print('  ⚠ fitz 없음 — figure 렌더 skip')
            else:
                n_png += len(ents)
                rec['figure_pages'] = len(ents)
                fig_index[stem] = ents
        manifest.append(rec)
        extra = f"  · fig-pages {rec.get('figure_pages', 0)}" if args.figures else ''
        print(f'  [OK:{eng}] {stem}  ({len(txt)} chars){extra}')

    with open(os.path.join(out_dir, '_manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    if args.figures:
        with open(os.path.join(fig_dir, '_index.json'), 'w', encoding='utf-8') as f:
            json.dump(fig_index, f, ensure_ascii=False, indent=1)
        if fitz_unavailable and n_png == 0:
            marker = os.path.join(fig_dir, '_FITZ_UNAVAILABLE.txt')
            with open(marker, 'w', encoding='utf-8') as f:
                f.write('fitz(PyMuPDF) import 실패 또는 미설치 — figure 렌더 불가.\n'
                        'figure 검증 SKIP — fitz/PyMuPDF 설치 필요.\n')
            print('WARNING: --figures requested but fitz unavailable — 0 figures rendered, '
                  'figure 검증 누락', file=sys.stderr)
        print(f'figure PNGs: {n_png}  → {fig_dir}  (index: _figures/_index.json — ref→캡션→page→png)')
    print(f'Done. {ok} OK / {fail} FAIL  → {out_dir}')
    if fail:
        print('⚠ FAIL 항목은 scanned-image PDF 가능 — 해당 ref 만 에이전트가 원본 PDF Read 폴백.')


if __name__ == '__main__':
    main()
