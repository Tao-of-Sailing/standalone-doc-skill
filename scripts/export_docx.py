#!/usr/bin/env python3
"""
Convert a frozen Markdown (.md) deliverable into a clean, print-ready formal Word (.docx)
using built-in plain official-body typography (no red masthead, seal, or archive colophon).

Zero-side-effect `--check-env` probes dependencies before any export attempt.
Supports Chinese formal standard (zh-standard: A4 37/28/35/26mm, FangSong/SimHei/KaiTi/XiaoBiaoSong)
and English academic/engineering formal standard (en-standard: A4 25.4mm margins, Times New Roman).
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.dont_write_bytecode = True


CJK_RE = re.compile(r"[\u4e00-\u9fff]")

DEFAULT_XSL_CANDIDATES = [
    os.environ.get("DOCX_MATHML_XSL", ""),
    "/Applications/Microsoft Word.app/Contents/Resources/mathml2omml.xsl",
    "/Library/Application Support/Microsoft/Office365/mathml2omml.xsl",
    r"C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL",
    r"C:\Program Files (x86)\Microsoft Office\root\Office16\MML2OMML.XSL",
]


def find_mathml_xsl(explicit_xsl: Optional[str] = None) -> Optional[str]:
    if explicit_xsl is not None:
        if explicit_xsl.lower() in ("none", "off", "false", ""):
            return None
        return str(Path(explicit_xsl)) if Path(explicit_xsl).is_file() else None
    for item in DEFAULT_XSL_CANDIDATES:
        if item and Path(item).is_file():
            return str(Path(item))
    return None


def probe_environment(explicit_xsl: Optional[str] = None) -> Dict[str, object]:
    modules = {}
    for mod in ("docx", "lxml", "latex2mathml", "PIL"):
        try:
            loaded = importlib.import_module(mod)
            modules[mod] = {
                "installed": True,
                "version": getattr(loaded, "__version__", "unknown"),
            }
        except ImportError:
            modules[mod] = {"installed": False, "version": None}

    xsl_path = find_mathml_xsl(explicit_xsl)
    bins = {
        name: shutil.which(name)
        for name in ("soffice", "libreoffice", "pdftoppm", "qlmanage")
    }
    if bins.get("qlmanage") is None and platform.system() == "Darwin" and Path("/usr/bin/qlmanage").is_file():
        bins["qlmanage"] = "/usr/bin/qlmanage"

    can_export = modules["docx"]["installed"] and modules["lxml"]["installed"]
    can_native_omml = can_export and modules["latex2mathml"]["installed"] and bool(xsl_path)
    can_images = modules["PIL"]["installed"]

    if bins.get("soffice") or bins.get("libreoffice"):
        if bins.get("pdftoppm"):
            visual_backend = "libreoffice+pdftoppm"
        else:
            visual_backend = "libreoffice-pdf-only"
    elif bins.get("qlmanage"):
        visual_backend = "qlmanage-first-page-preview"
    else:
        visual_backend = "none"

    return {
        "python": sys.version.split()[0],
        "platform": platform.system(),
        "modules": modules,
        "mathml2omml_xsl": xsl_path,
        "binaries": bins,
        "capabilities": {
            "core_docx_export": can_export,
            "native_omml_math": can_native_omml,
            "aspect_bounded_images": can_images,
            "visual_preview": visual_backend,
        },
    }


def main_check_env(args: argparse.Namespace) -> int:
    env = probe_environment(args.xsl)
    if args.json:
        print(json.dumps(env, ensure_ascii=False, indent=2))
    else:
        caps = env["capabilities"]
        mods = env["modules"]
        print(f"Python: {env['python']} ({env['platform']})")
        for name, info in mods.items():
            state = f"OK ({info['version']})" if info["installed"] else "MISSING"
            print(f"  - module {name}: {state}")
        print(f"  - mathml2omml.xsl: {env['mathml2omml_xsl'] or 'MISSING (will fall back to Unicode/superscript math)'}")
        print(f"  - visual preview: {caps['visual_preview']}")
        if not caps["core_docx_export"]:
            print("Required packages missing: install python-docx and lxml (e.g., pip install python-docx lxml latex2mathml pillow).")
    return 0 if env["capabilities"]["core_docx_export"] else 1


def _clean_cell_text(txt: str) -> str:
    txt = re.sub(r"\$\$([^$]+)\$\$", r"\1", txt)
    txt = re.sub(r"\$([^$]+)\$", r"\1", txt)
    txt = re.sub(r"`([^`]+)`", r"\1", txt)
    txt = re.sub(r"\*\*([^*]+)\*\*", r"\1", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    return txt.strip()


def _display_width(s: str) -> float:
    w = 0.0
    for ch in s:
        w += 1.9 if CJK_RE.match(ch) else 1.0
    return w


def export_markdown_to_docx(
    input_path: Path,
    output_path: Path,
    profile: str = "auto",
    include_toc: bool = False,
    explicit_xsl: Optional[str] = None,
) -> Dict[str, object]:
    import docx
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.opc.constants import RELATIONSHIP_TYPE as RT
    from docx.shared import Mm, Pt, RGBColor
    from lxml import etree

    try:
        import latex2mathml.converter
    except ImportError:
        latex2mathml = None

    try:
        from PIL import Image
    except ImportError:
        Image = None

    raw_text = input_path.read_text(encoding="utf-8")
    # Strip YAML frontmatter cleanly if present
    raw_text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", raw_text, count=1, flags=re.DOTALL)

    eff_profile = profile if profile in ("zh-standard", "en-standard") else (
        "zh-standard" if CJK_RE.search(raw_text) else "en-standard"
    )

    M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

    xsl_path = find_mathml_xsl(explicit_xsl)
    xslt_transform = None
    if latex2mathml is not None and xsl_path:
        xslt_transform = etree.XSLT(etree.parse(xsl_path))

    BLACK = RGBColor(0x00, 0x00, 0x00)
    MUTED = RGBColor(0x47, 0x55, 0x69)
    CODE_FG = RGBColor(0x1E, 0x29, 0x3B)

    if eff_profile == "zh-standard":
        cfg = {
            "top_mm": 37.0,
            "left_mm": 28.0,
            "bottom_mm": 35.0,
            "right_mm": 26.0,
            "header_mm": 15.0,
            "footer_mm": 25.0,
            "printable_mm": 156.0,
            "printable_dxa": 8844,
            "latin_font": "Times New Roman",
            "cn_font": "仿宋",
            "title_cn": "方正小标宋简体",
            "h2_cn": "黑体",
            "h3_cn": "楷体",
            "h4_cn": "仿宋",
            "table_hdr_cn": "黑体",
            "caption_cn": "黑体",
            "fig_caption_cn": "楷体",
            "footer_cn": "宋体",
            "mono_font": "Menlo" if platform.system() == "Darwin" else "Consolas",
            "title_pt": 22.0,
            "body_pt": 16.0,
            "body_line_pt": 28.0,
            "first_line_pt": 32.0,
            "tbl_pt": 10.5,
            "tbl_dense_pt": 9.0,
            "tbl_title_pt": 14.0,
            "fig_cap_pt": 12.0,
            "footer_pt": 14.0,
            "code_pt": 10.5,
            "quote_pt": 14.0,
        }
    else:
        cfg = {
            "top_mm": 25.4,
            "left_mm": 25.4,
            "bottom_mm": 25.4,
            "right_mm": 25.4,
            "header_mm": 15.0,
            "footer_mm": 15.0,
            "printable_mm": 159.2,
            "printable_dxa": 9026,
            "latin_font": "Times New Roman",
            "cn_font": "宋体",
            "title_cn": "黑体",
            "h2_cn": "黑体",
            "h3_cn": "黑体",
            "h4_cn": "宋体",
            "table_hdr_cn": "黑体",
            "caption_cn": "黑体",
            "fig_caption_cn": "宋体",
            "footer_cn": "Times New Roman",
            "mono_font": "Menlo" if platform.system() == "Darwin" else "Consolas",
            "title_pt": 18.0,
            "body_pt": 12.0,
            "body_line_pt": 18.0,
            "first_line_pt": 0.0,
            "tbl_pt": 10.0,
            "tbl_dense_pt": 8.5,
            "tbl_title_pt": 11.0,
            "fig_cap_pt": 10.5,
            "footer_pt": 10.5,
            "code_pt": 9.5,
            "quote_pt": 11.0,
        }

    warnings: List[str] = []
    stats = {"omml_converted": 0, "math_fallback": 0, "tables": 0, "images": 0, "missing_images": 0}

    def set_run_font(
        run,
        latin: str = cfg["latin_font"],
        east_asia: str = cfg["cn_font"],
        size_pt: float = cfg["body_pt"],
        bold: bool = False,
        italic: bool = False,
        color: RGBColor = BLACK,
    ):
        run.font.name = latin
        run.font.size = Pt(size_pt)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        rPr = run._r.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        rFonts.set(qn("w:ascii"), latin)
        rFonts.set(qn("w:hAnsi"), latin)
        rFonts.set(qn("w:eastAsia"), east_asia)
        rFonts.set(qn("w:cs"), latin)

    def normalize_latex(expr: str) -> str:
        s = expr.strip()
        s = s.replace(r"\,", r"\ ")
        s = s.replace("–", "-").replace("—", "-")
        s = s.replace("·", r"\cdot ")
        return s

    def is_simple_scalar_or_unit(expr: str) -> bool:
        e = expr.strip()
        if re.search(
            r"\\(?:frac|dot|bar|tilde|hat|sum|int|sqrt|left|right|in|varphi|eta|varepsilon|xi|partial|nabla|prod|lim|max|min|log|exp|forall|exists|subset|cup|cap|begin)(?![A-Za-z])|\\\|\s*|_",
            e,
        ):
            return False
        cleaned = re.sub(r"\^\{?\\circ\}?", "", e)
        cleaned = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{[^}]*\}", "", cleaned)
        cleaned = re.sub(
            r"\\(?:rightarrow|leftarrow|geq|leq|approx|neq|times|cdot|qquad|quad|circ|ge|le|pm|mu|to|infty|alpha|beta|gamma|delta|Delta|epsilon|zeta|eta|theta|kappa|lambda|nu|xi|pi|rho|sigma|tau|phi|chi|psi|omega|Omega|Sigma|Phi)(?![A-Za-z])|\\[%, ]",
            "",
            cleaned,
        )
        cleaned = re.sub(r"\^\{?[-+0-9a-zA-Z]+\}?", "", cleaned)
        return bool(re.fullmatch(r"[\s0-9.,:;/\-–—~+=<>()%±×·≠∞A-Za-z°μ\[\]@]*", cleaned))

    def append_fallback_math_runs(para, expr: str, size_pt: float, bold: bool, italic: bool, color: RGBColor, east_asia: str):
        s = expr.strip()
        has_mathbf = r"\mathbf{" in s
        s = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{([^}]*)\}", r"\1", s)
        # Convert simple \frac{a}{b}, accents, and structural operators for readable fallback
        for _ in range(3):
            s_next = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
            if s_next == s:
                break
            s = s_next
        s = re.sub(r"\\hat\{([^{}]+)\}", lambda m: m.group(1) + "\u0302", s)
        s = re.sub(r"\\bar\{([^{}]+)\}", lambda m: m.group(1) + "\u0304", s)
        s = re.sub(r"\\tilde\{([^{}]+)\}", lambda m: m.group(1) + "\u0303", s)
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", s)
        sym_map = [
            (r"\rightarrow", " → "),
            (r"\leftarrow", " ← "),
            (r"\to", " → "),
            (r"\geq", "≥"),
            (r"\ge", "≥"),
            (r"\leq", "≤"),
            (r"\le", "≤"),
            (r"\neq", "≠"),
            (r"\approx", "≈"),
            (r"\pm", "±"),
            (r"\times", "×"),
            (r"\cdot", "·"),
            (r"\infty", "∞"),
            (r"\sum", "∑"),
            (r"\int", "∫"),
            (r"\prod", "∏"),
            (r"\partial", "∂"),
            (r"\nabla", "∇"),
            (r"\forall", "∀"),
            (r"\exists", "∃"),
            (r"\in", "∈"),
            (r"\|", "‖"),
            (r"\alpha", "α"),
            (r"\beta", "β"),
            (r"\gamma", "γ"),
            (r"\delta", "δ"),
            (r"\Delta", "Δ"),
            (r"\epsilon", "ε"),
            (r"\zeta", "ζ"),
            (r"\eta", "η"),
            (r"\theta", "θ"),
            (r"\kappa", "κ"),
            (r"\lambda", "λ"),
            (r"\mu", "μ"),
            (r"\nu", "ν"),
            (r"\xi", "ξ"),
            (r"\pi", "π"),
            (r"\rho", "ρ"),
            (r"\sigma", "σ"),
            (r"\Sigma", "Σ"),
            (r"\tau", "τ"),
            (r"\phi", "φ"),
            (r"\Phi", "Φ"),
            (r"\chi", "χ"),
            (r"\psi", "ψ"),
            (r"\omega", "ω"),
            (r"\Omega", "Ω"),
            (r"^\circ", "°"),
            (r"^{\circ}", "°"),
            (r"\circ", "°"),
            (r"\%", "%"),
            (r"\,", " "),
            (r"\ ", " "),
            (r"\quad", "  "),
        ]
        for a, b in sym_map:
            s = s.replace(a, b)
        s = re.sub(r"\s{2,}", " ", s).strip().replace("° C", "°C").replace(" °C", "°C")
        is_single_var = bool(re.fullmatch(r"[A-Za-z]", s))
        eff_bold = bold or has_mathbf
        eff_italic = italic or is_single_var

        script_pat = re.compile(r"(\^|_)(?:\{([^}]+)\}|([0-9a-zA-Z+-]))")
        pos = 0
        for m in script_pat.finditer(s):
            if m.start() > pos:
                r = para.add_run(s[pos:m.start()])
                set_run_font(r, east_asia=east_asia, size_pt=size_pt, bold=eff_bold, italic=eff_italic, color=color)
            kind = m.group(1)
            val = m.group(2) or m.group(3)
            rs = para.add_run(val)
            set_run_font(rs, east_asia=east_asia, size_pt=size_pt, bold=eff_bold, italic=False, color=color)
            if kind == "^":
                rs.font.superscript = True
            else:
                rs.font.subscript = True
            pos = m.end()
        if pos < len(s):
            r = para.add_run(s[pos:])
            set_run_font(r, east_asia=east_asia, size_pt=size_pt, bold=eff_bold, italic=eff_italic, color=color)

    def latex_to_omml_element(expr: str, size_pt: float, bold: bool, display: bool):
        mml = latex2mathml.converter.convert(normalize_latex(expr))
        mml_tree = etree.fromstring(mml.encode("utf-8"))
        omml_root = xslt_transform(mml_tree).getroot()
        half_pts = str(int(round(size_pt * 2)))
        for mr in omml_root.iter(f"{{{M_NS}}}r"):
            rPr = mr.find(f"{{{W_NS}}}rPr")
            if rPr is None:
                rPr = etree.Element(f"{{{W_NS}}}rPr")
                mr.insert(0, rPr)
            rFonts = rPr.find(f"{{{W_NS}}}rFonts")
            if rFonts is None:
                rFonts = etree.SubElement(rPr, f"{{{W_NS}}}rFonts")
            rFonts.set(f"{{{W_NS}}}ascii", "Cambria Math")
            rFonts.set(f"{{{W_NS}}}hAnsi", "Cambria Math")
            rFonts.set(f"{{{W_NS}}}eastAsia", cfg["cn_font"])
            for tag in ("sz", "szCs"):
                el = rPr.find(f"{{{W_NS}}}{tag}")
                if el is None:
                    el = etree.SubElement(rPr, f"{{{W_NS}}}{tag}")
                el.set(f"{{{W_NS}}}val", half_pts)
            col = rPr.find(f"{{{W_NS}}}color")
            if col is None:
                col = etree.SubElement(rPr, f"{{{W_NS}}}color")
            col.set(f"{{{W_NS}}}val", "000000")
            if bold and rPr.find(f"{{{W_NS}}}b") is None:
                etree.SubElement(rPr, f"{{{W_NS}}}b")
        if display:
            wrap = etree.Element(f"{{{M_NS}}}oMathPara")
            wrap.append(omml_root)
            return wrap
        return omml_root

    def add_hyperlink(para, text: str, url: str, size_pt: float, east_asia: str, bold: bool):
        r_id = para.part.relate_to(url, RT.HYPERLINK, is_external=True)
        hlink = OxmlElement("w:hyperlink")
        hlink.set(qn("r:id"), r_id)
        r = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), cfg["latin_font"])
        rFonts.set(qn("w:hAnsi"), cfg["latin_font"])
        rFonts.set(qn("w:eastAsia"), east_asia)
        rPr.append(rFonts)
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(round(size_pt * 2))))
        rPr.append(sz)
        col = OxmlElement("w:color")
        col.set(qn("w:val"), "0F4C81")
        rPr.append(col)
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rPr.append(u)
        if bold:
            rPr.append(OxmlElement("w:b"))
        r.append(rPr)
        t = OxmlElement("w:t")
        t.text = text
        r.append(t)
        hlink.append(r)
        para._p.append(hlink)

    INLINE_PAT = re.compile(
        r"(\\\$)"                                     # 1: escaped dollar
        r"|(`[^`]+`)"                                 # 2: inline code
        r"|(\$\$[^$]+?\$\$)"                          # 3: inline $$
        r"|((?<!\\)(?<!\$)\$(?!\$)[^$\n]+?(?<!\\)(?<!\$)\$(?!\$))"  # 4: inline $math$
        r"|(\*\*[^*]+?\*\*)"                          # 5: **bold**
        r"|(\*[^*\n]+?\*)"                            # 6: *italic*
        r"|(\[[^\]]+\]\([^)]+\))"                     # 7: [label](url)
    )

    def ensure_para_atleast_spacing(para, line_pt: float):
        if para.paragraph_format.line_spacing_rule == WD_LINE_SPACING.EXACTLY:
            para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            para.paragraph_format.line_spacing = Pt(line_pt)

    def append_inline(
        para,
        text: str,
        size_pt: float = cfg["body_pt"],
        bold: bool = False,
        italic: bool = False,
        color: RGBColor = BLACK,
        east_asia: str = cfg["cn_font"],
        line_pt_hint: float = cfg["body_line_pt"],
    ):
        pos = 0
        for m in INLINE_PAT.finditer(text):
            if m.start() > pos:
                plain = text[pos:m.start()].replace(r"\$", "$")
                if plain:
                    r = para.add_run(plain)
                    set_run_font(r, east_asia=east_asia, size_pt=size_pt, bold=bold, italic=italic, color=color)
            g_esc, g_code, g_dmath, g_imath, g_bold, g_ital, g_link = m.groups()
            if g_esc:
                r = para.add_run("$")
                set_run_font(r, east_asia=east_asia, size_pt=size_pt, bold=bold, italic=italic, color=color)
            elif g_code:
                r = para.add_run(g_code[1:-1])
                set_run_font(
                    r,
                    latin=cfg["mono_font"],
                    east_asia=east_asia,
                    size_pt=max(size_pt - 1.5, 8.5),
                    bold=bold,
                    italic=False,
                    color=CODE_FG,
                )
            elif g_dmath or g_imath:
                expr = (g_dmath[2:-2] if g_dmath else g_imath[1:-1]).strip()
                if is_simple_scalar_or_unit(expr):
                    append_fallback_math_runs(para, expr, size_pt, bold, italic, color, east_asia)
                elif xslt_transform is not None:
                    try:
                        omml_el = latex_to_omml_element(expr, size_pt=size_pt, bold=bold, display=False)
                        para._p.append(omml_el)
                        ensure_para_atleast_spacing(para, line_pt_hint)
                        stats["omml_converted"] += 1
                    except Exception:
                        stats["math_fallback"] += 1
                        append_fallback_math_runs(para, expr, size_pt, bold, italic, color, east_asia)
                else:
                    stats["math_fallback"] += 1
                    append_fallback_math_runs(para, expr, size_pt, bold, italic, color, east_asia)
            elif g_bold:
                append_inline(para, g_bold[2:-2], size_pt=size_pt, bold=True, italic=italic, color=color, east_asia=east_asia, line_pt_hint=line_pt_hint)
            elif g_ital:
                append_inline(para, g_ital[1:-1], size_pt=size_pt, bold=bold, italic=True, color=color, east_asia=east_asia, line_pt_hint=line_pt_hint)
            elif g_link:
                lm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", g_link)
                if lm:
                    label, url = lm.group(1), lm.group(2).strip()
                    if url.startswith(("http://", "https://", "mailto:")):
                        add_hyperlink(para, label, url, size_pt, east_asia, bold)
                    else:
                        append_inline(para, label, size_pt=size_pt, bold=bold, italic=italic, color=color, east_asia=east_asia, line_pt_hint=line_pt_hint)
            pos = m.end()
        if pos < len(text):
            tail = text[pos:].replace(r"\$", "$")
            if tail:
                r = para.add_run(tail)
                set_run_font(r, east_asia=east_asia, size_pt=size_pt, bold=bold, italic=italic, color=color)

    doc = Document()

    # Settings: update fields when opened
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        uf = OxmlElement("w:updateFields")
        uf.set(qn("w:val"), "true")
        settings.append(uf)

    sec = doc.sections[0]
    sec.page_width = Mm(210.0)
    sec.page_height = Mm(297.0)
    sec.top_margin = Mm(cfg["top_mm"])
    sec.left_margin = Mm(cfg["left_mm"])
    sec.bottom_margin = Mm(cfg["bottom_mm"])
    sec.right_margin = Mm(cfg["right_mm"])
    sec.header_distance = Mm(cfg["header_mm"])
    sec.footer_distance = Mm(cfg["footer_mm"])

    # Configure Normal and Heading 1..4 styles
    normal = doc.styles["Normal"]
    normal.font.name = cfg["latin_font"]
    normal.font.size = Pt(cfg["body_pt"])
    normal.font.color.rgb = BLACK
    nrPr = normal.element.get_or_add_rPr()
    nrf = nrPr.find(qn("w:rFonts"))
    if nrf is None:
        nrf = OxmlElement("w:rFonts")
        nrPr.insert(0, nrf)
    nrf.set(qn("w:ascii"), cfg["latin_font"])
    nrf.set(qn("w:hAnsi"), cfg["latin_font"])
    nrf.set(qn("w:eastAsia"), cfg["cn_font"])

    h_defs = [
        ("Heading 1", cfg["title_pt"], cfg["title_cn"], True, 6, 28, WD_ALIGN_PARAGRAPH.CENTER, 0.0),
        ("Heading 2", cfg["body_pt"] if eff_profile == "zh-standard" else 14.0, cfg["h2_cn"], True, 14, 4, WD_ALIGN_PARAGRAPH.LEFT, cfg["first_line_pt"]),
        ("Heading 3", cfg["body_pt"] if eff_profile == "zh-standard" else 12.5, cfg["h3_cn"], True, 8, 2, WD_ALIGN_PARAGRAPH.LEFT, cfg["first_line_pt"]),
        ("Heading 4", cfg["body_pt"] if eff_profile == "zh-standard" else 12.0, cfg["h4_cn"], True, 5, 1, WD_ALIGN_PARAGRAPH.LEFT, cfg["first_line_pt"]),
    ]
    for sname, spt, scn, sbold, sb, sa, salign, sfind in h_defs:
        st = doc.styles[sname]
        st.font.name = cfg["latin_font"]
        st.font.size = Pt(spt)
        st.font.bold = sbold
        st.font.color.rgb = BLACK
        st.paragraph_format.alignment = salign
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        st.paragraph_format.line_spacing = Pt(max(cfg["body_line_pt"], spt * 1.3))
        st.paragraph_format.first_line_indent = Pt(sfind)
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.keep_together = True
        srPr = st.element.get_or_add_rPr()
        srf = srPr.find(qn("w:rFonts"))
        if srf is None:
            srf = OxmlElement("w:rFonts")
            srPr.insert(0, srf)
        srf.set(qn("w:ascii"), cfg["latin_font"])
        srf.set(qn("w:hAnsi"), cfg["latin_font"])
        srf.set(qn("w:eastAsia"), scn)

    # Footer: — PAGE —
    ftr = sec.footer
    ftr.is_linked_to_previous = False
    fp = ftr.paragraphs[0] if ftr.paragraphs else ftr.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_pre = fp.add_run("— ")
    set_run_font(r_pre, east_asia=cfg["footer_cn"], size_pt=cfg["footer_pt"])
    for fpart in ("begin", "PAGE", "separate", "end"):
        fr = fp.add_run()
        set_run_font(fr, east_asia=cfg["footer_cn"], size_pt=cfg["footer_pt"])
        if fpart in ("begin", "separate", "end"):
            fld = OxmlElement("w:fldChar")
            fld.set(qn("w:fldCharType"), fpart)
            fr._r.append(fld)
        else:
            ins = OxmlElement("w:instrText")
            ins.set(qn("xml:space"), "preserve")
            ins.text = " PAGE "
            fr._r.append(ins)
    r_post = fp.add_run(" —")
    set_run_font(r_post, east_asia=cfg["footer_cn"], size_pt=cfg["footer_pt"])

    def add_body_para(text: str):
        # Strip accidental manual leading indent spaces when XML firstLine handles indent
        cleaned = re.sub(r"^(?:\u3000+|\s+)", "", text) if cfg["first_line_pt"] > 0 else text.strip()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if eff_profile == "zh-standard" else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(cfg["first_line_pt"])
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0 if eff_profile == "zh-standard" else 6)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY if eff_profile == "zh-standard" else WD_LINE_SPACING.AT_LEAST
        p.paragraph_format.line_spacing = Pt(cfg["body_line_pt"])
        append_inline(p, cleaned)
        return p

    def add_heading_para(level: int, text: str):
        lvl = min(max(level, 1), 4)
        p = doc.add_paragraph(style=f"Heading {lvl}")
        h_font_map = {1: cfg["title_cn"], 2: cfg["h2_cn"], 3: cfg["h3_cn"], 4: cfg["h4_cn"]}
        h_size_map = {
            1: cfg["title_pt"],
            2: cfg["body_pt"] if eff_profile == "zh-standard" else 14.0,
            3: cfg["body_pt"] if eff_profile == "zh-standard" else 12.5,
            4: cfg["body_pt"] if eff_profile == "zh-standard" else 12.0,
        }
        # Ensure paragraph XML has explicit keepNext and keepLines
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
        append_inline(
            p,
            text.strip(),
            size_pt=h_size_map[lvl],
            bold=True,
            italic=(lvl == 4 and eff_profile == "en-standard"),
            east_asia=h_font_map[lvl],
            line_pt_hint=max(cfg["body_line_pt"], h_size_map[lvl] * 1.3),
        )
        return p

    def add_display_equation(expr: str):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        p.paragraph_format.line_spacing = Pt(cfg["body_line_pt"])
        if xslt_transform is not None:
            try:
                omml_para = latex_to_omml_element(expr, size_pt=cfg["body_pt"], bold=False, display=True)
                p._p.append(omml_para)
                stats["omml_converted"] += 1
                return p
            except Exception as exc:
                warnings.append(f"Display math fallback used for '{expr[:35]}': {exc}")
        stats["math_fallback"] += 1
        append_fallback_math_runs(p, expr, cfg["body_pt"], False, False, BLACK, cfg["cn_font"])
        return p

    def add_blockquote(qlines: List[str]):
        for q_idx, raw_q in enumerate(qlines):
            qtxt = re.sub(r"^>\s?", "", raw_q).strip()
            if not qtxt:
                continue
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.left_indent = Pt(14)
            p.paragraph_format.right_indent = Pt(8)
            p.paragraph_format.space_before = Pt(4 if q_idx == 0 else 1)
            p.paragraph_format.space_after = Pt(6 if q_idx == len(qlines) - 1 else 2)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.line_spacing = Pt(max(cfg["body_line_pt"] - 4, 16))
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F8FAFC"/>'))
            pPr.append(
                parse_xml(
                    f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="18" w:space="8" w:color="475569"/></w:pBdr>'
                )
            )
            append_inline(p, qtxt, size_pt=cfg["quote_pt"], color=MUTED)

    def add_code_block(code_lines: List[str], lang: str):
        label_txt = "[Mermaid Diagram Source]" if lang.lower() == "mermaid" else (f"[{lang}]" if lang else "")
        rendered_lines = ([label_txt] if label_txt else []) + code_lines
        if not rendered_lines:
            rendered_lines = [""]
        for idx, line_txt in enumerate(rendered_lines):
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.left_indent = Pt(8)
            p.paragraph_format.right_indent = Pt(8)
            p.paragraph_format.space_before = Pt(4 if idx == 0 else 0)
            p.paragraph_format.space_after = Pt(6 if idx == len(rendered_lines) - 1 else 0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.line_spacing = Pt(14)
            p.paragraph_format.keep_together = True
            if idx < len(rendered_lines) - 1 and len(rendered_lines) <= 20:
                p.paragraph_format.keep_with_next = True
            pPr = p._p.get_or_add_pPr()
            pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F7F8FA"/>'))
            pPr.append(
                parse_xml(
                    f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="12" w:space="6" w:color="94A3B8"/></w:pBdr>'
                )
            )
            is_label = bool(label_txt and idx == 0)
            r = p.add_run(line_txt if line_txt else " ")
            set_run_font(
                r,
                latin=cfg["mono_font"],
                east_asia=cfg["cn_font"],
                size_pt=cfg["code_pt"],
                bold=is_label,
                color=MUTED if is_label else CODE_FG,
            )

    def add_list_item(text: str, marker: str, indent_lvl: int):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Pt(18 + indent_lvl * 14)
        p.paragraph_format.first_line_indent = Pt(-12)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2 if eff_profile == "zh-standard" else 4)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        p.paragraph_format.line_spacing = Pt(cfg["body_line_pt"] if eff_profile == "zh-standard" else 17)
        rm = p.add_run(f"{marker} ")
        set_run_font(rm, size_pt=cfg["body_pt"], bold=False, color=BLACK)
        append_inline(p, text.strip())

    def add_table(tlines: List[str]):
        rows_raw: List[List[str]] = []
        for idx, tl in enumerate(tlines):
            parts = [c.strip() for c in tl.strip().strip("|").split("|")]
            if idx == 1 and all(re.fullmatch(r":?-{2,}:?", c or "---") for c in parts):
                continue
            rows_raw.append(parts)
        if not rows_raw:
            return
        ncols = max(len(r) for r in rows_raw)
        rows = [r + [""] * (ncols - len(r)) for r in rows_raw]

        # Proportional column widths constrained to exact printable_dxa with token-aware floors
        weights = []
        min_mms = []
        base_min_mm = 14.0 if ncols <= 6 else 11.0
        for col_i in range(ncols):
            col_vals = [_clean_cell_text(r[col_i]) for r in rows]
            hdr_w = _display_width(col_vals[0]) + 1.0
            body_vals = col_vals[1:] or [""]
            body_w = max((_display_width(v) for v in body_vals), default=4.0)
            short_w = max((_display_width(v) for v in body_vals if _display_width(v) <= 13.0), default=0.0)
            tok_len = max((len(t) for v in col_vals for t in re.findall(r"[A-Za-z0-9_./:-]+", v)), default=0)
            floor_mm = max(base_min_mm, min(38.0, max(tok_len * 2.15 + 4.5, short_w * 2.0 + 4.5, hdr_w * 2.0 + 3.5)))
            min_mms.append(floor_mm)
            eff_w = max(min(max(hdr_w, body_w * 0.72), 48.0), 7.0)
            weights.append(eff_w)

        max_floor_budget = cfg["printable_mm"] * 0.75
        if sum(min_mms) > max_floor_budget:
            fscale = max_floor_budget / sum(min_mms)
            min_mms = [max(base_min_mm * 0.85, m * fscale) for m in min_mms]

        min_dxa_list = [int(round(m / 25.4 * 1440)) for m in min_mms]
        rem_dxa = max(cfg["printable_dxa"] - sum(min_dxa_list), 0)
        excess_weights = [max(w - (m / 2.2), 0.5) for w, m in zip(weights, min_mms)]
        ew_sum = sum(excess_weights) or 1.0
        dxa_cols = [m_dxa + int(round(rem_dxa * (ew / ew_sum))) for m_dxa, ew in zip(min_dxa_list, excess_weights)]
        dxa_cols[-1] += cfg["printable_dxa"] - sum(dxa_cols)

        table = doc.add_table(rows=len(rows), cols=ncols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False

        tblPr = table._tbl.tblPr
        for old_tag in ("w:tblLayout", "w:tblW", "w:tblBorders"):
            for existing in tblPr.findall(qn(old_tag)):
                tblPr.remove(existing)
        tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
        tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{cfg["printable_dxa"]}" w:type="dxa"/>'))
        tblPr.append(
            parse_xml(
                f'<w:tblBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
                f'<w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
                f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                f'<w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                f'<w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                f'</w:tblBorders>'
            )
        )
        for gridCol, w_dxa in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), dxa_cols):
            gridCol.set(qn("w:w"), str(w_dxa))

        cell_pt = cfg["tbl_dense_pt"] if ncols >= 6 else cfg["tbl_pt"]
        for r_idx, rdata in enumerate(rows):
            row = table.rows[r_idx]
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            if r_idx == 0:
                trPr.append(OxmlElement("w:tblHeader"))
            for c_idx, val in enumerate(rdata):
                cell = row.cells[c_idx]
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                tcPr = cell._tc.get_or_add_tcPr()
                tcW = tcPr.find(qn("w:tcW"))
                if tcW is None:
                    tcW = OxmlElement("w:tcW")
                    tcPr.insert(0, tcW)
                tcW.set(qn("w:w"), str(dxa_cols[c_idx]))
                tcW.set(qn("w:type"), "dxa")
                tcPr.append(
                    parse_xml(
                        f'<w:tcMar {nsdecls("w")}>'
                        f'<w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
                        f'<w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>'
                        f'</w:tcMar>'
                    )
                )
                if r_idx == 0:
                    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F2F2F2"/>'))
                cp = cell.paragraphs[0]
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if r_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
                cp.paragraph_format.first_line_indent = Pt(0)
                cp.paragraph_format.space_before = Pt(0)
                cp.paragraph_format.space_after = Pt(0)
                cp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
                cp.paragraph_format.line_spacing = Pt(cell_pt * 1.35)
                append_inline(
                    cp,
                    val.strip(),
                    size_pt=cell_pt,
                    bold=(r_idx == 0),
                    east_asia=cfg["table_hdr_cn"] if r_idx == 0 else cfg["cn_font"],
                    line_pt_hint=cell_pt * 1.35,
                )
        stats["tables"] += 1

    def add_figure(rel_path: str, alt: str):
        candidate = Path(rel_path)
        if not candidate.is_absolute():
            candidate = (input_path.parent / candidate).resolve()
        if candidate.is_file():
            w_mm = min(cfg["printable_mm"] - 2.0, 148.0)
            if Image is not None:
                try:
                    with Image.open(candidate) as im:
                        px_w, px_h = im.size
                        aspect = (px_h / px_w) if px_w > 0 else 0.65
                        if w_mm * aspect > 188.0:
                            w_mm = 188.0 / aspect
                except Exception as exc:
                    warnings.append(f"Pillow image size check warning on {rel_path}: {exc}")
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = bool(alt.strip())
            try:
                p.add_run().add_picture(str(candidate), width=Mm(w_mm))
                stats["images"] += 1
            except Exception as exc:
                stats["missing_images"] += 1
                warnings.append(f"Could not embed image '{rel_path}' ({exc}); inserted placeholder.")
                r = p.add_run(f"[Image format unsupported for embedding: {alt or rel_path}]")
                set_run_font(r, size_pt=cfg["fig_cap_pt"], italic=True, color=MUTED)
        else:
            stats["missing_images"] += 1
            warnings.append(f"Image not found at '{rel_path}'; inserted text placeholder.")
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = bool(alt.strip())
            r = p.add_run(f"[Image missing / not embedded: {alt or rel_path}]")
            set_run_font(r, size_pt=cfg["fig_cap_pt"], italic=True, color=MUTED)
        if alt.strip():
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.first_line_indent = Pt(0)
            cap.paragraph_format.space_before = Pt(0)
            cap.paragraph_format.space_after = Pt(8)
            append_inline(cap, alt.strip(), size_pt=cfg["fig_cap_pt"], east_asia=cfg["fig_caption_cn"])

    # Parse lines into block structures cleanly
    lines = raw_text.splitlines()
    i = 0
    n = len(lines)
    toc_inserted = False

    def maybe_insert_toc():
        nonlocal toc_inserted
        if not include_toc or toc_inserted:
            return
        toc_inserted = True
        hp = doc.add_paragraph()
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        hp.paragraph_format.space_before = Pt(6)
        hp.paragraph_format.space_after = Pt(6)
        hp.paragraph_format.keep_with_next = True
        hr = hp.add_run("目录" if eff_profile == "zh-standard" else "Table of Contents")
        set_run_font(hr, east_asia=cfg["h2_cn"], size_pt=cfg["tbl_title_pt"], bold=True)
        tp = doc.add_paragraph()
        tp.paragraph_format.first_line_indent = Pt(0)
        for part in ("begin", 'TOC \\o "2-3" \\h \\z \\u', "separate", "end"):
            tr = tp.add_run()
            set_run_font(tr, size_pt=10.5)
            if part in ("begin", "separate", "end"):
                fld = OxmlElement("w:fldChar")
                fld.set(qn("w:fldCharType"), part)
                tr._r.append(fld)
            else:
                ins = OxmlElement("w:instrText")
                ins.set(qn("xml:space"), "preserve")
                ins.text = f" {part} "
                tr._r.append(ins)

    tbl_cap_pat = re.compile(r"^(?:\*\*)?((?:表|Table)\s*\d+(?:[-.]\d+)?[^*\n]*)(?:\*\*)?$", re.IGNORECASE)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped or re.fullmatch(r"[-*_]{3,}", stripped):
            i += 1
            continue

        # HTML comment block (outside code fences)
        if stripped.startswith("<!--"):
            if "-->" not in stripped:
                i += 1
                while i < n and "-->" not in lines[i]:
                    i += 1
            i += 1
            continue

        # Fenced code block
        fm = re.match(r"^```(\S*)", stripped)
        if fm:
            lang = fm.group(1)
            i += 1
            code_buf: List[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code_buf.append(lines[i])
                i += 1
            i += 1  # consume closing fence
            add_code_block(code_buf, lang)
            continue

        # Display $$ block
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                add_display_equation(stripped[2:-2].strip())
                i += 1
            else:
                eq_buf = [stripped[2:]]
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    eq_buf.append(lines[i])
                    i += 1
                if i < n:
                    end_part = lines[i].strip()[:-2]
                    if end_part:
                        eq_buf.append(end_part)
                    i += 1
                add_display_equation("\n".join(eq_buf).strip())
            continue

        # Heading # .. ####
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            add_heading_para(lvl, hm.group(2))
            if lvl == 1:
                maybe_insert_toc()
            i += 1
            continue

        # Standalone image ![alt](path)
        im_m = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if im_m:
            add_figure(im_m.group(2).strip(), im_m.group(1).strip())
            i += 1
            continue

        # Table caption immediately preceding a pipe table (skip optional blank lines)
        tcm = tbl_cap_pat.match(stripped)
        if tcm:
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and lines[j].strip().startswith("|"):
                cp = doc.add_paragraph()
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cp.paragraph_format.first_line_indent = Pt(0)
                cp.paragraph_format.space_before = Pt(10)
                cp.paragraph_format.space_after = Pt(4)
                cp.paragraph_format.keep_with_next = True
                append_inline(cp, tcm.group(1).strip(), size_pt=cfg["tbl_title_pt"], bold=True, east_asia=cfg["caption_cn"])
                i += 1
                continue

        # Markdown Pipe Table
        if stripped.startswith("|") and i + 1 < n and "|" in lines[i + 1] and re.search(r"-{2,}", lines[i + 1]):
            tbuf: List[str] = []
            while i < n and lines[i].strip().startswith("|"):
                tbuf.append(lines[i])
                i += 1
            add_table(tbuf)
            continue

        # Blockquote
        if stripped.startswith(">"):
            qbuf: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                qbuf.append(lines[i])
                i += 1
            add_blockquote(qbuf)
            continue

        # List item (- / * / + / 1.)
        lm = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.+)$", line)
        if lm:
            indent_lvl = len(lm.group(1)) // 2
            marker = "•" if lm.group(2) in ("-", "*", "+") else lm.group(2)
            item_lines = [lm.group(3).strip()]
            i += 1
            # Collect wrapped continuation lines belonging to same list item
            while i < n and lines[i].strip() and not re.match(r"^(\s*)([-*+]|\d+[.)])\s+|^#{1,4}\s+|^```|^\$\$|^>|^\|", lines[i]):
                item_lines.append(lines[i].strip())
                i += 1
            joiner = "" if eff_profile == "zh-standard" else " "
            add_list_item(joiner.join(item_lines), marker, indent_lvl)
            continue

        # Plain paragraph (merge consecutive plain lines cleanly inside same paragraph)
        pbuf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i]
            nxts = nxt.strip()
            if (
                not nxts
                or re.fullmatch(r"[-*_]{3,}", nxts)
                or re.match(r"^(#{1,4}\s+|```|\$\$|>|\||!\[)", nxts)
                or re.match(r"^\s*([-*+]|\d+[.)])\s+", nxt)
            ):
                break
            pbuf.append(nxts)
            i += 1
        joiner = "" if eff_profile == "zh-standard" else " "
        add_body_para(joiner.join(pbuf))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return {
        "input": str(input_path),
        "output": str(output_path),
        "profile": eff_profile,
        "xslt_used": xsl_path,
        "stats": stats,
        "warnings": warnings,
    }


def render_visual_preview(docx_path: Path, preview_dir: Path, env: Dict[str, object]) -> Dict[str, object]:
    preview_dir.mkdir(parents=True, exist_ok=True)
    bins = env["binaries"]
    soffice = bins.get("soffice") or bins.get("libreoffice")
    pdftoppm = bins.get("pdftoppm")
    qlmanage = bins.get("qlmanage")
    generated: List[str] = []

    if soffice:
        subprocess.run(
            [soffice, "--headless", "--convert-to", "pdf", "--outdir", str(preview_dir), str(docx_path)],
            check=False,
            capture_output=True,
            text=True,
        )
        pdf_file = preview_dir / f"{docx_path.stem}.pdf"
        if pdf_file.is_file() and pdftoppm:
            prefix = preview_dir / f"{docx_path.stem}_page"
            subprocess.run(
                [pdftoppm, "-png", "-r", "150", str(pdf_file), str(prefix)],
                check=False,
                capture_output=True,
                text=True,
            )
            generated = sorted(str(p) for p in preview_dir.glob(f"{docx_path.stem}_page*.png"))
            return {"backend": "libreoffice+pdftoppm", "files": generated}
        return {"backend": "libreoffice-pdf-only", "files": [str(pdf_file)] if pdf_file.is_file() else []}

    if qlmanage:
        subprocess.run(
            [qlmanage, "-t", "-s", "1600", "-o", str(preview_dir), str(docx_path)],
            check=False,
            capture_output=True,
            text=True,
        )
        thumb = preview_dir / f"{docx_path.name}.png"
        if thumb.is_file():
            generated.append(str(thumb))
        return {"backend": "qlmanage-first-page-preview", "files": generated}

    return {"backend": "none", "files": []}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Export a frozen Markdown document to built-in formal Word (.docx).")
    parser.add_argument("--check-env", action="store_true", help="Probe dependencies and exit cleanly without exporting")
    parser.add_argument("--json", action="store_true", help="Print JSON diagnostics")
    parser.add_argument("-i", "--input", help="Input reviewed Markdown path")
    parser.add_argument("-o", "--output", help="Output .docx path (default: <input-stem>.docx)")
    parser.add_argument("--profile", choices=("auto", "zh-standard", "en-standard"), default="auto")
    parser.add_argument("--toc", action="store_true", help="Insert Word TOC field after H1 title")
    parser.add_argument("--xsl", help="Optional explicit path to mathml2omml.xsl (use 'none' to disable OMML)")
    parser.add_argument("--no-omml", action="store_true", help="Disable OMML math conversion and use Unicode/script fallback")
    parser.add_argument("--preview-dir", help="Render PNG/PDF preview pages into directory if viewer tools exist")
    parser.add_argument("--skip-audit", action="store_true", help="Skip automatic XML audit_docx verification")
    args = parser.parse_args(argv)
    eff_xsl = "none" if args.no_omml else args.xsl

    if args.check_env:
        args.xsl = eff_xsl
        return main_check_env(args)

    if not args.input:
        parser.error("--input is required unless --check-env is passed")

    env = probe_environment(eff_xsl)
    if not env["capabilities"]["core_docx_export"]:
        msg = "Cannot export .docx: missing required Python packages (python-docx, lxml). Run --check-env for details."
        if args.json:
            print(json.dumps({"error": msg, "env": env}, ensure_ascii=False, indent=2))
        else:
            print(msg, file=sys.stderr)
        return 2

    in_path = Path(args.input).resolve()
    if not in_path.is_file():
        print(f"Input file not found: {in_path}", file=sys.stderr)
        return 2
    out_path = Path(args.output).resolve() if args.output else in_path.with_suffix(".docx")

    report = export_markdown_to_docx(
        in_path,
        out_path,
        profile=args.profile,
        include_toc=args.toc,
        explicit_xsl=eff_xsl,
    )

    audit_report = None
    if not args.skip_audit:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import audit_docx

        audit_report = audit_docx.audit_file(out_path, profile=report["profile"], strict_margins=True)

    preview_report = None
    if args.preview_dir:
        preview_report = render_visual_preview(out_path, Path(args.preview_dir).resolve(), env)

    exit_code = 0 if (audit_report is None or audit_report["passed"]) else 1

    if args.json:
        print(
            json.dumps(
                {"export": report, "audit": audit_report, "preview": preview_report},
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        st = report["stats"]
        print(
            f"[EXPORT OK] {out_path} (profile={report['profile']}, "
            f"omml={st['omml_converted']}, math_fallback={st['math_fallback']}, "
            f"tables={st['tables']}, images={st['images']})"
        )
        for w in report["warnings"]:
            print(f"  [WARN] {w}")
        if audit_report is not None:
            astat = "PASS" if audit_report["passed"] else "FAIL"
            print(
                f"[XML AUDIT {astat}] errors={audit_report['error_count']} "
                f"warns={audit_report['warn_count']}"
            )
            for it in audit_report["issues"]:
                loc = f" ({it['location']})" if it.get("location") else ""
                print(f"  - [{it['severity']}] {it['code']}{loc}: {it['message']}")
        if preview_report is not None:
            print(f"[PREVIEW {preview_report['backend']}] files={preview_report['files']}")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
