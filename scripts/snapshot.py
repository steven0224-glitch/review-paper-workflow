"""Unified snapshot tool for review paper docx versions.

Usage:
    python scripts/snapshot.py v87 --check               # ephemeral regression check (no files written)
    python scripts/snapshot.py v87 --text                # body text dump only
    python scripts/snapshot.py v87 --quick               # text + meta + crosscheck
    python scripts/snapshot.py v87 --all                 # everything (incl. images)
    python scripts/snapshot.py v87 --images --meta       # custom combo

Resolves docx automatically:
    1. {root}/플라즈마_미생물_플라스틱분해_리뷰_{ver}.docx          (current truth)
    2. {root}/archive/docx/플라즈마_미생물_플라스틱분해_리뷰_{ver}.docx  (archived)

Outputs (per version v_N):
    archive/text-dumps/{ver}_text.md             (--text/--quick/--all)
    archive/figures/{ver}/image{1..K}.<ext>      (--images/--all)
    archive/{ver}_snapshot_meta.json             (--meta/--quick/--all)
    --check writes nothing (in-memory only)

Read-only access to the docx — never modifies the source.
Exit code = number of FAIL items from --check/--crosscheck (0 if neither run).

Recommended cadence (per CLAUDE.md §2):
    Every version       → --check      (3 high-signal regression checks, 0 artifacts)
    Milestone versions  → --all        (submission, advisor review, publication prep)
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image
from docx import Document
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
DOCX_NAME_TEMPLATE = "플라즈마_미생물_플라스틱분해_리뷰_{ver}.docx"

KOPUB_FAMILY_PREFIX = "KoPubWorld돋움체_Pro"

# Body callouts that must remain present once introduced. Extend when new
# permanent structural changes ship (e.g., a future Table 4a/4b split).
PERMANENT_CALLOUTS = ["Table 3a", "Table 3b"]

DRAWING_BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
DRAWING_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
CAPTION_RE = re.compile(r"^\s*(Figure\s*\d|Fig\.?\s*\d|그림\s*\d)", re.IGNORECASE)
CITE_RE = re.compile(r"\[(\d+(?:\s*[,\-]\s*\d+)*)\]")
REF_DEF_RE = re.compile(r"^\s*\[(\d+)\]\s+\S")


def resolve_docx(ver: str) -> Path:
    name = DOCX_NAME_TEMPLATE.format(ver=ver)
    candidates = [ROOT / name, ROOT / "archive" / "docx" / name]
    for p in candidates:
        if p.exists():
            return p
    raise SystemExit(
        f"FATAL: docx for {ver} not found. Searched:\n  "
        + "\n  ".join(str(c) for c in candidates)
    )


def parse_cited(text: str) -> set[int]:
    cited: set[int] = set()
    for m in CITE_RE.finditer(text):
        for chunk in m.group(1).split(","):
            chunk = chunk.strip()
            if "-" in chunk:
                a, b = chunk.split("-", 1)
                try:
                    cited.update(range(int(a.strip()), int(b.strip()) + 1))
                except ValueError:
                    pass
            else:
                try:
                    cited.add(int(chunk))
                except ValueError:
                    pass
    return cited


# --------------------------------------------------------------------------- text
def cmd_text(ver: str, src: Path) -> Path:
    """Body text dump in v75-compatible format: [P###] paragraphs + [TABLE] blocks."""
    dst = ROOT / "archive" / "text-dumps" / f"{ver}_text.md"
    doc = Document(str(src))
    body = doc.element.body
    out: list[str] = []
    p_index = 0
    p_lookup = {p._p: p for p in doc.paragraphs}
    t_lookup = {t._tbl: t for t in doc.tables}

    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            para = p_lookup.get(child)
            if para is None:
                continue
            p_index += 1
            out.append(f"[P{p_index:03d}] {para.text}")
        elif child.tag == qn("w:tbl"):
            tbl = t_lookup.get(child)
            if tbl is None:
                continue
            out.append("")
            out.append("[TABLE]")
            for r_idx, row in enumerate(tbl.rows):
                cells = " || ".join(
                    "\n".join(p.text for p in c.paragraphs) for c in row.cells
                )
                out.append(f"  R{r_idx}: {cells}")
            out.append("[/TABLE]")
            out.append("")

    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"[text]   {dst}  ({dst.stat().st_size:,} bytes, {p_index} paragraphs)")
    return dst


# ------------------------------------------------------------------------- images
def cmd_images(ver: str, src: Path) -> Path:
    """Extract word/media/* + manifest with caption_guess."""
    out_dir = ROOT / "archive" / "figures" / ver
    out_dir.mkdir(parents=True, exist_ok=True)

    extracted: list[tuple[str, str, int]] = []
    with zipfile.ZipFile(src) as zf:
        media = [n for n in zf.namelist() if n.startswith("word/media/")]

        def sort_key(name: str) -> tuple[int, str]:
            m = re.search(r"(\d+)$", Path(name).stem)
            return (int(m.group(1)) if m else 9999, name)

        media.sort(key=sort_key)
        for idx, name in enumerate(media, start=1):
            internal = Path(name).name
            ext = Path(name).suffix.lower()
            dst_name = f"image{idx}{ext}"
            dst_path = out_dir / dst_name
            with zf.open(name) as s, dst_path.open("wb") as d:
                shutil.copyfileobj(s, d)
            extracted.append((internal, dst_name, dst_path.stat().st_size))

    # Walk paragraphs to derive caption_guess via embed rId.
    doc = Document(str(src))
    paras = list(doc.paragraphs)
    rid_to_caption: dict[str, str | None] = {}
    for i, p in enumerate(paras):
        embeds = [
            blip.get(DRAWING_EMBED)
            for blip in p._p.iter(DRAWING_BLIP)
            if blip.get(DRAWING_EMBED)
        ]
        if not embeds:
            continue
        next_text = paras[i + 1].text.strip() if i + 1 < len(paras) else ""
        cap = next_text[:80] if CAPTION_RE.match(next_text) else None
        for rid in embeds:
            if rid not in rid_to_caption or rid_to_caption[rid] is None:
                rid_to_caption[rid] = cap

    rel_map: dict[str, str] = {}
    for rid, rel in doc.part.rels.items():
        if "media/" in rel.target_ref:
            rel_map[rid] = Path(rel.target_ref).name
    internal_to_caption = {
        rel_map[rid]: cap for rid, cap in rid_to_caption.items() if rid in rel_map
    }

    manifest: dict[str, dict] = {}
    for internal, dst_name, size in extracted:
        dst_path = out_dir / dst_name
        try:
            with Image.open(dst_path) as im:
                w, h = im.width, im.height
        except Exception:
            w, h = None, None
        manifest[dst_name] = {
            "docx_internal_name": internal,
            "size_bytes": size,
            "width_px": w,
            "height_px": h,
            "caption_guess": internal_to_caption.get(internal),
        }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[images] {out_dir}  ({len(extracted)} images, manifest written)")
    return manifest_path


# ---------------------------------------------------------------------------- meta
def _build_meta(ver: str, src: Path) -> dict:
    """Build the snapshot meta dict in-memory (no I/O). Used by --meta and --check."""
    doc = Document(str(src))

    body_lines = [p.text for p in doc.paragraphs]
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    body_lines.append(p.text)
    full_text = "\n".join(body_lines)

    cited = parse_cited(full_text)
    defined: set[int] = set()
    for p in doc.paragraphs:
        m = REF_DEF_RE.match(p.text)
        if not m:
            continue
        rest = p.text[m.end():]
        if (
            re.search(r"\b(19|20)\d{2}\b", rest)
            or "DOI" in rest or "doi" in rest
            or "et al" in rest or ";" in rest
        ):
            defined.add(int(m.group(1)))

    references = {
        "cited_set": sorted(cited),
        "defined_set": sorted(defined),
        "cited_count": len(cited),
        "defined_count": len(defined),
        "cited_not_defined": sorted(cited - defined),
        "defined_not_cited": sorted(defined - cited),
        "max_cited": max(cited) if cited else None,
        "max_defined": max(defined) if defined else None,
        "contiguous_1_to_max_defined": (
            sorted(defined) == list(range(1, (max(defined) if defined else 0) + 1))
            if defined else False
        ),
    }

    # Font audit
    para_idx_map = {p._p: i for i, p in enumerate(doc.paragraphs)}
    total = 0
    kfam = 0
    weights: Counter = Counter()
    foreign: list[dict] = []
    for r in doc.element.body.iter(qn("w:r")):
        total += 1
        font = None
        rPr = r.find(qn("w:rPr"))
        if rPr is not None:
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is not None:
                for attr in ("eastAsia", "ascii", "hAnsi", "cs"):
                    v = rFonts.get(qn(f"w:{attr}"))
                    if v:
                        font = v
                        break
        if font is None:
            kfam += 1
            weights["(inherited)"] += 1
            continue
        if font.startswith(KOPUB_FAMILY_PREFIX):
            kfam += 1
            weights[font] += 1
            continue
        anc = r.getparent()
        pi = None
        tn = r.find(qn("w:t"))
        text_preview = (tn.text if tn is not None and tn.text else "")
        while anc is not None:
            if anc.tag == qn("w:p"):
                pi = para_idx_map.get(anc)
                break
            anc = anc.getparent()
        foreign.append({
            "paragraph_index": pi,
            "font": font,
            "text_preview": text_preview[:60],
        })
    font_audit = {
        "total_run_count": total,
        "kopub_family_run_count": kfam,
        "kopub_family_ratio": round(kfam / total, 4) if total else 0.0,
        "kopub_weight_distribution": dict(weights),
        "foreign_font_runs": foreign,
    }

    # tracks_applied — load every tracks/track_*.json (cumulative across versions)
    tracks_dir = ROOT / "tracks"
    tracks_applied: dict[str, dict] = {}
    for track_file in sorted(tracks_dir.glob("track_*.json")):
        try:
            tdata = json.loads(track_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            tracks_applied[track_file.stem] = {"file": track_file.name, "error": f"JSON parse: {e}"}
            continue
        tid = tdata.get("track", track_file.stem)
        report: dict = {
            "file": track_file.name,
            "purpose": tdata.get("purpose"),
            "target_version": tdata.get("target_version"),
        }
        pe_checks = []
        for edit in tdata.get("paragraph_edits", []):
            needle = edit.get("needle") or edit.get("replace", "")[:30]
            pe_checks.append({"needle": needle[:80], "found": needle in full_text})
        if pe_checks:
            report["paragraph_edits"] = pe_checks
        refs_list = tdata.get("refs") or ([tdata["ref"]] if "ref" in tdata else [])
        ref_checks = [
            {
                "ref_number": r.get("number"),
                "found_in_body": (f"[{r['number']}]" in full_text) if r.get("number") is not None else None,
            }
            for r in refs_list
        ]
        if ref_checks:
            report["refs"] = ref_checks
        tbl_checks = []
        for t in tdata.get("tables", []):
            cap = t.get("caption", "")
            cap_head = cap[:30]
            hdr = t.get("header", [])
            tbl_checks.append({
                "id": t.get("id"),
                "caption_head": cap_head,
                "caption_found": (cap_head in full_text) if cap_head else None,
                "header_first_found": (hdr[0] in full_text) if hdr else None,
                "header_last_found": (hdr[-1] in full_text) if hdr else None,
            })
        if tbl_checks:
            report["tables"] = tbl_checks
        tracks_applied[tid] = report

    permanent = {c: (c in full_text) for c in PERMANENT_CALLOUTS}
    permanent["all_present"] = all(permanent[c] for c in PERMANENT_CALLOUTS)

    with zipfile.ZipFile(src) as zf:
        fig_count = sum(1 for n in zf.namelist() if n.startswith("word/media/"))

    return {
        "source_docx": str(src),
        "version": ver,
        "paragraph_count": len(doc.paragraphs),
        "table_count": len(doc.tables),
        "figure_count": fig_count,
        "references": references,
        "font_audit": font_audit,
        "tracks_applied": tracks_applied,
        "permanent_callouts_present": permanent,
    }


def cmd_meta(ver: str, src: Path) -> Path:
    """Build and persist snapshot meta JSON."""
    dst = ROOT / "archive" / f"{ver}_snapshot_meta.json"
    meta = _build_meta(ver, src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    fa = meta["font_audit"]
    refs = meta["references"]
    print(f"[meta]   {dst}  ({dst.stat().st_size:,} bytes)")
    print(f"  paragraphs={meta['paragraph_count']}  tables={meta['table_count']}  figures={meta['figure_count']}")
    print(f"  refs cited={refs['cited_count']}, defined={refs['defined_count']}")
    print(f"  font kopub_family_ratio={fa['kopub_family_ratio']}, foreign={len(fa['foreign_font_runs'])}")
    print(f"  permanent_callouts all_present={meta['permanent_callouts_present']['all_present']}")
    return dst


# ----------------------------------------------------------------------- crosscheck
def _run_checks(ver: str, meta: dict, text_path: Path | None, fig_dir: Path | None) -> tuple[list[tuple[str, str, str]], int]:
    """Run cross-checks against an in-memory meta dict. Returns (results, n_fail).

    Checks 1 and 2 require artifacts on disk (text dump, image dir). When
    text_path/fig_dir is None or missing they are reported as SKIP. Checks 3-5
    only need the meta dict and always run.
    """
    results: list[tuple[str, str, str]] = []

    # 1. text cited == meta cited (requires text dump on disk)
    if text_path is not None and text_path.exists():
        text_cited = parse_cited(text_path.read_text(encoding="utf-8"))
        meta_cited = set(meta["references"]["cited_set"])
        if text_cited == meta_cited:
            results.append(("text_cited_eq_meta_cited", "PASS", f"both={sorted(text_cited)}"))
        else:
            results.append(("text_cited_eq_meta_cited", "FAIL",
                f"text_only={sorted(text_cited - meta_cited)}, meta_only={sorted(meta_cited - text_cited)}"))
    else:
        loc = text_path if text_path is not None else "(in-memory mode)"
        results.append(("text_cited_eq_meta_cited", "SKIP", f"no text dump ({loc})"))

    # 2. extracted images == meta figure_count (requires image dir on disk)
    if fig_dir is not None and fig_dir.exists():
        extracted = sorted(p for p in fig_dir.glob("image*.*") if p.is_file())
        if len(extracted) == meta["figure_count"]:
            results.append(("image_count_eq_figure_count", "PASS", f"both={len(extracted)}"))
        else:
            results.append(("image_count_eq_figure_count", "FAIL",
                f"extracted={len(extracted)}, meta={meta['figure_count']}"))
    else:
        loc = fig_dir if fig_dir is not None else "(in-memory mode)"
        results.append(("image_count_eq_figure_count", "SKIP", f"no image dir ({loc})"))

    # 3. tracks_applied all PASS (with supersession awareness)
    sup_path = ROOT / "tracks" / "_supersessions.json"
    superseded_needles: set[str] = set()
    superseded_refs: set[tuple[str, int]] = set()
    superseded_tables: set[tuple[str, str]] = set()
    if sup_path.exists():
        try:
            sup_data = json.loads(sup_path.read_text(encoding="utf-8"))
            for entry in sup_data.get("superseded_needles", []):
                n = entry.get("needle", "")
                if n:
                    # Match meta storage convention: needle[:80]
                    superseded_needles.add(n[:80])
            for entry in sup_data.get("superseded_refs", []):
                tid_e = entry.get("from_track")
                rn = entry.get("ref_number")
                if tid_e and rn is not None:
                    superseded_refs.add((str(tid_e), int(rn)))
            for entry in sup_data.get("superseded_tables", []):
                tid_e = entry.get("from_track")
                tbl_id = entry.get("table_id")
                if tid_e and tbl_id is not None:
                    superseded_tables.add((str(tid_e), str(tbl_id)))
        except json.JSONDecodeError as e:
            print(f"[crosscheck] WARN: _supersessions.json parse error: {e}")

    failures: list[str] = []
    superseded_count = 0
    auto_aged_count = 0
    for tid, rep in meta["tracks_applied"].items():
        if "error" in rep:
            failures.append(f"{tid}: {rep['error']}")
            continue
        # Auto-age: a track whose target_version is set and is NOT the current
        # version is considered closed at its own time. Its needles need not
        # survive to the current build; downstream wording drift is expected.
        # This eliminates the per-version supersession-registration loop.
        tv = rep.get("target_version")
        if tv and tv != ver:
            auto_aged_count += (
                len(rep.get("paragraph_edits", []))
                + len(rep.get("refs", []))
                + len(rep.get("tables", []))
            )
            continue
        for edit in rep.get("paragraph_edits", []):
            if not edit["found"]:
                if edit["needle"] in superseded_needles:
                    superseded_count += 1
                    continue
                failures.append(f"{tid}.needle: {edit['needle'][:50]}")
        for ref in rep.get("refs", []):
            if ref["found_in_body"] is False:
                rn = ref.get("ref_number")
                if rn is not None and (str(tid), int(rn)) in superseded_refs:
                    superseded_count += 1
                    continue
                failures.append(f"{tid}.ref[{ref['ref_number']}] not cited")
        for t in rep.get("tables", []):
            tbl_id = t.get("id")
            if tbl_id is not None and (str(tid), str(tbl_id)) in superseded_tables:
                superseded_count += 1
                continue
            if t["caption_found"] is False:
                failures.append(f"{tid}.table[{t['id']}] caption missing")
            if t.get("header_first_found") is False:
                failures.append(f"{tid}.table[{t['id']}] header_first missing")
            if t.get("header_last_found") is False:
                failures.append(f"{tid}.table[{t['id']}] header_last missing")
    if not failures:
        detail = "all needles & refs detected"
        bits = []
        if superseded_count > 0:
            bits.append(f"{superseded_count} explicit superseded")
        if auto_aged_count > 0:
            bits.append(f"{auto_aged_count} auto-aged (target_version older)")
        if bits:
            detail += " (" + ", ".join(bits) + ")"
        results.append(("tracks_applied_all_PASS", "PASS", detail))
    else:
        suffix_bits = []
        if superseded_count > 0:
            suffix_bits.append(f"+{superseded_count} superseded")
        if auto_aged_count > 0:
            suffix_bits.append(f"+{auto_aged_count} auto-aged")
        suffix = (" [" + ", ".join(suffix_bits) + " excluded]") if suffix_bits else ""
        results.append(("tracks_applied_all_PASS", "FAIL", "; ".join(failures[:10]) + suffix))

    # 4. permanent callouts present
    pc = meta["permanent_callouts_present"]
    if pc["all_present"]:
        results.append(("permanent_callouts_all_present", "PASS", ", ".join(PERMANENT_CALLOUTS)))
    else:
        missing = [c for c in PERMANENT_CALLOUTS if not pc.get(c, False)]
        results.append(("permanent_callouts_all_present", "FAIL", f"missing={missing}"))

    # 5. kopub family ratio >= 0.99 and zero foreign
    fa = meta["font_audit"]
    ratio = fa["kopub_family_ratio"]
    foreign = len(fa["foreign_font_runs"])
    if ratio >= 0.99 and foreign == 0:
        results.append(("kopub_family_ratio_ge_0.99", "PASS",
            f"ratio={ratio}, foreign=0, weights={fa['kopub_weight_distribution']}"))
    else:
        top5 = fa["foreign_font_runs"][:5]
        results.append(("kopub_family_ratio_ge_0.99", "FAIL",
            f"ratio={ratio}, foreign={foreign}, top5={top5}"))

    n_fail = sum(1 for _, status, _ in results if status == "FAIL")
    return results, n_fail


def _print_check_results(ver: str, results: list[tuple[str, str, str]], n_fail: int, header: str = "Cross-checks") -> None:
    print("=" * 70)
    print(f"{header} for {ver}")
    print("=" * 70)
    for label, status, detail in results:
        print(f"[{status}] {label}")
        print(f"        {detail}")
    print("=" * 70)
    print(f"Total: {len(results)} checks, {n_fail} FAIL")


def cmd_crosscheck(ver: str) -> int:
    """Run cross-checks against produced artifacts on disk. Return FAIL count."""
    text_path = ROOT / "archive" / "text-dumps" / f"{ver}_text.md"
    meta_path = ROOT / "archive" / f"{ver}_snapshot_meta.json"
    fig_dir = ROOT / "archive" / "figures" / ver

    if not meta_path.exists():
        print(f"[crosscheck] meta not found ({meta_path}) — run --meta first")
        return 1

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    results, n_fail = _run_checks(ver, meta, text_path, fig_dir)
    _print_check_results(ver, results, n_fail)
    return n_fail


def cmd_check(ver: str, src: Path) -> int:
    """Ephemeral regression check — build meta in-memory, run checks, write nothing.

    Reports the 3 high-signal checks (tracks_applied, permanent_callouts,
    kopub_family_ratio). Checks 1 (text↔meta cited) and 2 (image↔figure_count)
    are SKIP'd because they require persisted artifacts. Use --quick or --all
    when you want those archived too.
    """
    meta = _build_meta(ver, src)
    results, n_fail = _run_checks(ver, meta, text_path=None, fig_dir=None)
    _print_check_results(ver, results, n_fail, header="Ephemeral regression check")
    return n_fail


# --------------------------------------------------------------------------- main
def main() -> int:
    parser = argparse.ArgumentParser(
        description="Snapshot tool for review paper docx versions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Cadence: --check every version, --all on milestones.",
    )
    parser.add_argument("version", help="Version tag, e.g. v86 or v87 (leading 'v' optional)")
    parser.add_argument("--check", action="store_true",
                        help="Ephemeral regression check (in-memory, no artifacts written)")
    parser.add_argument("--text", action="store_true", help="Body text dump")
    parser.add_argument("--images", action="store_true", help="Extract figures + manifest")
    parser.add_argument("--meta", action="store_true", help="Snapshot meta JSON")
    parser.add_argument("--crosscheck", action="store_true", help="Run cross-checks against on-disk artifacts")
    parser.add_argument("--quick", action="store_true", help="Shortcut: --text --meta --crosscheck")
    parser.add_argument("--all", action="store_true",
                        help="Shortcut: --text --images --meta --crosscheck")
    args = parser.parse_args()

    ver = args.version if args.version.startswith("v") else f"v{args.version}"
    if args.all:
        args.text = args.images = args.meta = args.crosscheck = True
    elif args.quick:
        args.text = args.meta = args.crosscheck = True

    if not (args.check or args.text or args.images or args.meta or args.crosscheck):
        parser.error("no mode selected; pass --check (default cadence) or --text/--images/--meta/--crosscheck or --quick/--all")

    src = resolve_docx(ver)
    print(f"[snapshot] {ver}  source={src}")

    check_fail = 0
    if args.check:
        check_fail = cmd_check(ver, src)
    if args.text:
        cmd_text(ver, src)
    if args.images:
        cmd_images(ver, src)
    if args.meta:
        cmd_meta(ver, src)
    if args.crosscheck:
        return cmd_crosscheck(ver)
    return check_fail


if __name__ == "__main__":
    sys.exit(main())
