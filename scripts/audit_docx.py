#!/usr/bin/env python3
"""
Pure-stdlib XML/ZIP structural auditor for formatted .docx deliverables.

Zero external packages required: inspects word/document.xml and footers inside
the OOXML archive for geometry, math OMML integrity, pagination/keepNext guards,
fixed table layout, orphan spacing, and sequential figure/table captions.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}

W = f"{{{NS['w']}}}"
M = f"{{{NS['m']}}}"

PROFILE_SPECS = {
    "zh-standard": {
        "page_w": 11906,
        "page_h": 16838,
        "margins": {"top": 2098, "left": 1587, "bottom": 1984, "right": 1474},
        "printable_dxa": 8844,
        "margin_tol": 40,
    },
    "en-standard": {
        "page_w": 11906,
        "page_h": 16838,
        "margins": {"top": 1440, "left": 1440, "bottom": 1440, "right": 1440},
        "printable_dxa": 9026,
        "margin_tol": 40,
    },
}

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
FIG_CAP_RE = re.compile(r"^(?:图|Figure|Fig\.?)\s*(\d+(?:[-.]\d+)?)\b", re.IGNORECASE)
TBL_CAP_RE = re.compile(r"^(?:表|Table)\s*(\d+(?:[-.]\d+)?)\b", re.IGNORECASE)
RAW_LATEX_LEAK_RE = re.compile(
    r"\\(?:frac|sum|int|sqrt|alpha|beta|gamma|delta|theta|lambda|sigma|omega)\b"
)


@dataclass
class AuditIssue:
    severity: str  # "ERROR" | "WARN"
    code: str
    message: str
    location: str = ""


def _para_text(p: ET.Element) -> str:
    return "".join(t.text or "" for t in p.iter(f"{W}t"))


def _detect_profile(paragraphs: List[ET.Element], requested: str) -> str:
    if requested in ("zh-standard", "en-standard"):
        return requested
    sample = " ".join(_para_text(p) for p in paragraphs[:60])
    return "zh-standard" if CJK_RE.search(sample) else "en-standard"


def _is_heading(p: ET.Element, styles_map: Dict[str, Tuple[Optional[str], Optional[int]]]) -> bool:
    pPr = p.find(f"{W}pPr")
    if pPr is None:
        return False
    if pPr.find(f"{W}outlineLvl") is not None:
        return True
    pStyle = pPr.find(f"{W}pStyle")
    if pStyle is not None:
        val = pStyle.get(f"{W}val", "")
        if re.match(r"^(Heading\s*[1-4]|H[1-4]|Title|标题\s*[1-4]?)$", val, re.IGNORECASE):
            return True
        name, lvl = styles_map.get(val, (None, None))
        if lvl is not None:
            return True
        if name and re.match(r"^(heading\s*[1-4]|Title)$", name, re.IGNORECASE):
            return True
    return False


def _read_styles_map(zf: zipfile.ZipFile) -> Dict[str, Tuple[Optional[str], Optional[int]]]:
    out: Dict[str, Tuple[Optional[str], Optional[int]]] = {}
    if "word/styles.xml" not in zf.namelist():
        return out
    try:
        root = ET.fromstring(zf.read("word/styles.xml"))
    except ET.ParseError:
        return out
    for st in root.findall(f"{W}style"):
        sid = st.get(f"{W}styleId")
        if not sid:
            continue
        name_el = st.find(f"{W}name")
        sname = name_el.get(f"{W}val") if name_el is not None else None
        pPr = st.find(f"{W}pPr")
        lvl = None
        if pPr is not None:
            ol = pPr.find(f"{W}outlineLvl")
            if ol is not None and ol.get(f"{W}val", "").isdigit():
                lvl = int(ol.get(f"{W}val", "0"))
        out[sid] = (sname, lvl)
    return out


def _is_code_paragraph(p: ET.Element, text: str) -> bool:
    pPr = p.find(f"{W}pPr")
    if pPr is not None:
        shd = pPr.find(f"{W}shd")
        pBdr = pPr.find(f"{W}pBdr")
        if shd is not None and pBdr is not None and pBdr.find(f"{W}left") is not None:
            return True
    if not text.strip():
        return False
    mono_runs = 0
    total_runs = 0
    for r in p.findall(f"{W}r"):
        rt = "".join(t.text or "" for t in r.iter(f"{W}t"))
        if not rt.strip():
            continue
        total_runs += 1
        rPr = r.find(f"{W}rPr")
        if rPr is not None:
            rf = rPr.find(f"{W}rFonts")
            if rf is not None:
                ascii_f = (rf.get(f"{W}ascii") or "").lower()
                if any(m in ascii_f for m in ("consolas", "menlo", "courier", "mono")):
                    mono_runs += 1
    return total_runs > 0 and mono_runs == total_runs


def _parse_seq_num(token: str) -> Tuple[int, ...]:
    return tuple(int(part) for part in re.split(r"[-.]", token) if part.isdigit())


def audit_file(
    docx_path: str | Path,
    profile: str = "auto",
    strict_margins: bool = False,
) -> Dict[str, object]:
    path = Path(docx_path)
    issues: List[AuditIssue] = []

    if not path.is_file():
        return {
            "path": str(path),
            "passed": False,
            "profile": profile,
            "stats": {},
            "issues": [asdict(AuditIssue("ERROR", "FILE_MISSING", f"File not found: {path}"))],
        }

    try:
        zf = zipfile.ZipFile(path, "r")
    except zipfile.BadZipFile as exc:
        return {
            "path": str(path),
            "passed": False,
            "profile": profile,
            "stats": {},
            "issues": [asdict(AuditIssue("ERROR", "INVALID_DOCX", f"Bad OOXML zip archive: {exc}"))],
        }

    with zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            return {
                "path": str(path),
                "passed": False,
                "profile": profile,
                "stats": {},
                "issues": [asdict(AuditIssue("ERROR", "NO_DOCUMENT_XML", "Missing word/document.xml"))],
            }

        try:
            doc_root = ET.fromstring(zf.read("word/document.xml"))
        except ET.ParseError as exc:
            return {
                "path": str(path),
                "passed": False,
                "profile": profile,
                "stats": {},
                "issues": [asdict(AuditIssue("ERROR", "XML_PARSE_ERROR", f"Malformed document.xml: {exc}"))],
            }

        styles_map = _read_styles_map(zf)
        body = doc_root.find(f"{W}body")
        if body is None:
            return {
                "path": str(path),
                "passed": False,
                "profile": profile,
                "stats": {},
                "issues": [asdict(AuditIssue("ERROR", "NO_BODY", "Missing w:body in document.xml"))],
            }

        body_children = list(body)
        all_paras = doc_root.findall(f".//{W}p")
        body_paras = [el for el in body_children if el.tag == f"{W}p"]
        tables = body.findall(f"{W}tbl")

        eff_profile = _detect_profile(body_paras, profile)
        spec = PROFILE_SPECS[eff_profile]

        # 1. Section geometry & margins
        sectPr = body.find(f"{W}sectPr")
        if sectPr is None:
            sectPr = doc_root.find(f".//{W}sectPr")
        printable_dxa = spec["printable_dxa"]
        if sectPr is not None:
            pgSz = sectPr.find(f"{W}pgSz")
            pgMar = sectPr.find(f"{W}pgMar")
            if pgSz is not None:
                pw = int(pgSz.get(f"{W}w", "0") or 0)
                ph = int(pgSz.get(f"{W}h", "0") or 0)
                if eff_profile == "zh-standard" and (
                    abs(pw - spec["page_w"]) > 60 or abs(ph - spec["page_h"]) > 60
                ):
                    issues.append(
                        AuditIssue("WARN", "PAGE_SIZE", f"Expected A4 ({spec['page_w']}x{spec['page_h']} dxa), found {pw}x{ph}")
                    )
            if pgMar is not None:
                lw = int(pgMar.get(f"{W}left", "0") or 0)
                rw = int(pgMar.get(f"{W}right", "0") or 0)
                tw = int(pgMar.get(f"{W}top", "0") or 0)
                bw = int(pgMar.get(f"{W}bottom", "0") or 0)
                if pw := (int(pgSz.get(f"{W}w", "0") or 0) if pgSz is not None else spec["page_w"]):
                    printable_dxa = max(pw - lw - rw, 1000)
                actual = {"top": tw, "left": lw, "bottom": bw, "right": rw}
                mismatches = [
                    f"{k}={actual[k]} (expected ~{spec['margins'][k]})"
                    for k in ("top", "left", "bottom", "right")
                    if abs(actual[k] - spec["margins"][k]) > spec["margin_tol"]
                ]
                if mismatches:
                    sev = "ERROR" if strict_margins else "WARN"
                    issues.append(
                        AuditIssue(sev, "MARGIN_MISMATCH", f"Non-standard {eff_profile} margins: " + ", ".join(mismatches))
                    )

        # 2. Math checks (0 empty oMath, non-exact spacing on oMath paragraphs)
        omaths = doc_root.findall(f".//{M}oMath")
        empty_omath = 0
        for om in omaths:
            text_nodes = [t.text or "" for t in om.iter(f"{M}t")]
            if not "".join(text_nodes).strip():
                empty_omath += 1
        if empty_omath:
            issues.append(AuditIssue("ERROR", "EMPTY_OMATH", f"Found {empty_omath} empty <m:oMath> formula element(s)"))

        exact_math_paras = 0
        for idx, p in enumerate(all_paras, 1):
            if p.find(f".//{M}oMath") is not None:
                pPr = p.find(f"{W}pPr")
                sp = pPr.find(f"{W}spacing") if pPr is not None else None
                if sp is not None and sp.get(f"{W}lineRule") == "exact":
                    exact_math_paras += 1
                    issues.append(
                        AuditIssue("ERROR", "EXACT_SPACING_ON_MATH", "Paragraph with OMML formula uses lineRule=exact (risk of vertical clipping)", f"p#{idx}")
                    )

        # 3. Heading & Figure pagination guards, consecutive blanks, leading spaces, raw LaTeX leaks
        consecutive_blanks = 0
        max_consecutive_blanks = 0
        leading_space_paras = 0
        heading_no_keep = 0
        figure_no_keep = 0
        fig_nums: List[Tuple[Tuple[int, ...], str]] = []
        tbl_nums: List[Tuple[Tuple[int, ...], str]] = []
        raw_latex_leaks = 0

        for idx, el in enumerate(body_children):
            if el.tag != f"{W}p":
                consecutive_blanks = 0
                continue
            txt = _para_text(el)
            stripped = txt.strip()
            has_drawing = el.find(f".//{W}drawing") is not None
            has_math = el.find(f".//{M}oMath") is not None
            has_br = el.find(f".//{W}br") is not None

            if not stripped and not has_drawing and not has_math and not has_br:
                consecutive_blanks += 1
                max_consecutive_blanks = max(max_consecutive_blanks, consecutive_blanks)
                continue
            consecutive_blanks = 0

            pPr = el.find(f"{W}pPr")
            has_keep_next = pPr is not None and pPr.find(f"{W}keepNext") is not None
            has_keep_lines = pPr is not None and pPr.find(f"{W}keepLines") is not None

            if _is_heading(el, styles_map):
                if not (has_keep_next and has_keep_lines):
                    heading_no_keep += 1
                    issues.append(
                        AuditIssue("ERROR", "HEADING_NO_KEEP", f"Heading lacks keepNext/keepLines: {stripped[:40]}", f"body#{idx}")
                    )

            if has_drawing:
                next_el = body_children[idx + 1] if idx + 1 < len(body_children) else None
                if next_el is not None and next_el.tag == f"{W}p" and FIG_CAP_RE.match(_para_text(next_el).strip()):
                    if not has_keep_next:
                        figure_no_keep += 1
                        issues.append(
                            AuditIssue("ERROR", "FIGURE_NO_KEEPNEXT", "Figure paragraph lacks keepNext before its caption", f"body#{idx}")
                        )

            fm = FIG_CAP_RE.match(stripped)
            if fm:
                fig_nums.append((_parse_seq_num(fm.group(1)), stripped[:40]))
            tm = TBL_CAP_RE.match(stripped)
            if tm:
                tbl_nums.append((_parse_seq_num(tm.group(1)), stripped[:40]))
                next_el = body_children[idx + 1] if idx + 1 < len(body_children) else None
                if next_el is not None and next_el.tag == f"{W}tbl" and not has_keep_next:
                    issues.append(
                        AuditIssue("ERROR", "TABLE_CAPTION_NO_KEEPNEXT", f"Table title lacks keepNext before table: {stripped[:40]}", f"body#{idx}")
                    )

            is_code = _is_code_paragraph(el, txt)
            if not is_code and re.match(r"^(?:\u3000{2,}|\s{2,})\S", txt):
                leading_space_paras += 1

            if not is_code and stripped and not has_math:
                # Ignore code-styled spans inside paragraph
                non_code_text = []
                for r in el.findall(f"{W}r"):
                    rPr = r.find(f"{W}rPr")
                    rf = rPr.find(f"{W}rFonts") if rPr is not None else None
                    af = (rf.get(f"{W}ascii") or "").lower() if rf is not None else ""
                    if not any(m in af for m in ("consolas", "menlo", "courier", "mono")):
                        non_code_text.append("".join(t.text or "" for t in r.iter(f"{W}t")))
                joined_non_code = "".join(non_code_text)
                if RAW_LATEX_LEAK_RE.search(joined_non_code):
                    raw_latex_leaks += 1
                    issues.append(
                        AuditIssue("WARN", "RAW_LATEX_TEXT", f"Unconverted LaTeX command in non-code prose: {stripped[:50]}", f"body#{idx}")
                    )

        if max_consecutive_blanks >= 2:
            issues.append(
                AuditIssue("ERROR", "CONSECUTIVE_BLANK_PARAS", f"Detected {max_consecutive_blanks} consecutive empty spacer paragraphs")
            )
        if leading_space_paras:
            issues.append(
                AuditIssue("WARN", "MANUAL_LEADING_SPACES", f"Found {leading_space_paras} non-code paragraph(s) with manual leading spaces instead of XML firstLine indent")
            )

        # 4. Sequential captions check
        for label, seq_list in (("Figure", fig_nums), ("Table", tbl_nums)):
            seen: List[Tuple[int, ...]] = []
            for num_tup, cap in seq_list:
                if seen and num_tup <= seen[-1]:
                    issues.append(
                        AuditIssue("WARN", "CAPTION_ORDER", f"{label} caption order regression/duplicate: '{cap}'")
                    )
                seen.append(num_tup)

        # 5. Table structure audit
        bad_tables = 0
        for t_idx, tbl in enumerate(tables, 1):
            tblPr = tbl.find(f"{W}tblPr")
            layout = tblPr.find(f"{W}tblLayout") if tblPr is not None else None
            if layout is None or layout.get(f"{W}type") != "fixed":
                bad_tables += 1
                issues.append(AuditIssue("ERROR", "TABLE_NOT_FIXED", f"Table #{t_idx} missing tblLayout=fixed"))
            tblW = tblPr.find(f"{W}tblW") if tblPr is not None else None
            tw_val = int(tblW.get(f"{W}w", "0") or 0) if tblW is not None else 0
            if tw_val <= 0 or abs(tw_val - printable_dxa) > 120:
                issues.append(
                    AuditIssue("WARN", "TABLE_WIDTH", f"Table #{t_idx} width {tw_val} dxa differs from printable width {printable_dxa} dxa")
                )
            rows = tbl.findall(f"{W}tr")
            if rows:
                tr0Pr = rows[0].find(f"{W}trPr")
                if tr0Pr is None or tr0Pr.find(f"{W}tblHeader") is None:
                    issues.append(AuditIssue("WARN", "TABLE_NO_HEADER_REPEAT", f"Table #{t_idx} row 0 missing tblHeader"))
                for r_idx, row in enumerate(rows):
                    trPr = row.find(f"{W}trPr")
                    if trPr is None or trPr.find(f"{W}cantSplit") is None:
                        issues.append(AuditIssue("WARN", "TABLE_ROW_SPLIT", f"Table #{t_idx} row {r_idx + 1} missing cantSplit"))

        # 6. Footer page numbers check
        footer_files = sorted(n for n in names if re.match(r"word/footer\d+\.xml$", n))
        has_page_field = False
        for fn in footer_files:
            froot = ET.fromstring(zf.read(fn))
            instrs = [el.text or "" for el in froot.iter(f"{W}instrText")]
            if any("PAGE" in ins for ins in instrs):
                has_page_field = True
        if not has_page_field:
            issues.append(AuditIssue("WARN", "NO_PAGE_FOOTER", "No Word PAGE field detected in footer XML"))

        stats = {
            "profile_detected": eff_profile,
            "paragraphs": len(body_paras),
            "tables": len(tables),
            "omath_elements": len(omaths),
            "empty_omath": empty_omath,
            "exact_spacing_math_paras": exact_math_paras,
            "heading_missing_keep": heading_no_keep,
            "figure_missing_keepnext": figure_no_keep,
            "max_consecutive_blanks": max_consecutive_blanks,
            "manual_leading_space_paras": leading_space_paras,
            "figures_captioned": len(fig_nums),
            "tables_captioned": len(tbl_nums),
            "bad_table_layout": bad_tables,
            "raw_latex_leaks": raw_latex_leaks,
            "has_page_footer": has_page_field,
        }
        error_count = sum(1 for it in issues if it.severity == "ERROR")
        warn_count = sum(1 for it in issues if it.severity == "WARN")
        return {
            "path": str(path),
            "passed": error_count == 0,
            "error_count": error_count,
            "warn_count": warn_count,
            "profile": eff_profile,
            "stats": stats,
            "issues": [asdict(it) for it in issues],
        }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Audit OOXML formatting quality of a .docx deliverable.")
    parser.add_argument("docx_path", help="Path to the .docx file to audit")
    parser.add_argument("--profile", choices=("auto", "zh-standard", "en-standard"), default="auto")
    parser.add_argument("--strict-margins", action="store_true", help="Treat margin deviations as errors")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    result = audit_file(args.docx_path, profile=args.profile, strict_margins=args.strict_margins)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        stats = result.get("stats", {})
        print(
            f"[{status}] {result['path']} | profile={result['profile']} | "
            f"paras={stats.get('paragraphs', 0)} tables={stats.get('tables', 0)} "
            f"omath={stats.get('omath_elements', 0)} errors={result.get('error_count', 0)} "
            f"warns={result.get('warn_count', 0)}"
        )
        for it in result["issues"]:
            loc = f" ({it['location']})" if it.get("location") else ""
            print(f"  - [{it['severity']}] {it['code']}{loc}: {it['message']}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
