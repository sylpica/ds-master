#!/usr/bin/env python3
"""DS検定 要点まとめPDF (summary.pdf) 生成スクリプト。

notebook-sources/ のモード別ソース文書（基盤／データサイエンス／
データエンジニアリング／価値創造／モデルカリキュラム）から要点まとめPDFを
生成する。Markdown の見出し・箇条書き・表を PDF の見出し・箇条書き・表へ
変換し、巻頭に範囲一覧表（data/scope-map.json 由来）を付ける。

使い方: python3 tools/build_summary_pdf.py
出力:   ~/workspace/ds-master/summary.pdf

依存: reportlab（無い場合は tools/_vendor へ自動インストールして再試行する）
フォント: IPAゴシック（ipag.ttf）を優先し、無ければ Noto Sans CJK を探す。
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "notebook-sources"
OUT = ROOT / "summary.pdf"

SOURCE_FILES = [
    "【ソース】基盤（2026-12-11）.md",
    "【ソース】データサイエンス（2026-12-11）.md",
    "【ソース】データエンジニアリング（2026-12-11）.md",
    "【ソース】価値創造（2026-12-11）.md",
    "【ソース】モデルカリキュラム（2026-12-11）.md",
]

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
    "/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
]


def ensure_reportlab():
    try:
        import reportlab  # noqa: F401
        return
    except ImportError:
        pass
    vendor = ROOT / "tools" / "_vendor"
    vendor.mkdir(exist_ok=True)
    sys.path.insert(0, str(vendor))
    try:
        import reportlab  # noqa: F401
        return
    except ImportError:
        pass
    print("reportlab ga nai tame tools/_vendor e install shimasu")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "--quiet",
         "--target", str(vendor), "reportlab"])
    import reportlab  # noqa: F401


def find_font():
    for cand in FONT_CANDIDATES:
        if Path(cand).exists():
            return cand
    noto = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    if noto.exists():
        return str(noto)
    raise FileNotFoundError("Japanese font not found")


def main():
    ensure_reportlab()
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate,
                                    Spacer, Table, TableStyle)

    font_path = find_font()
    try:
        pdfmetrics.registerFont(TTFont("JP", font_path))
    except Exception:
        pdfmetrics.registerFont(TTFont("JP", font_path, subfontIndex=0))
    print("font:", font_path)

    def style(name, size, leading, space_after=4, color=colors.black):
        return ParagraphStyle(name, fontName="JP", fontSize=size,
                              leading=leading, spaceAfter=space_after,
                              textColor=color)

    s_title = style("Title2", 22, 30, 10)
    s_h1 = style("H1", 16, 22, 8)
    s_h2 = style("H2", 13, 18, 6)
    s_h3 = style("H3", 11.5, 16, 4)
    s_body = style("Body", 10.5, 16, 5)
    s_bullet = style("Bullet", 10.5, 16, 3)
    s_cell = style("Cell", 9, 13, 0)
    s_note = style("Note", 9, 13, 4, colors.HexColor("#555555"))

    story = []
    story.append(Paragraph("DS検定 要点まとめ", s_title))
    story.append(Paragraph(
        "データサイエンティスト検定 リテラシーレベル（DS検定）／"
        "スキルチェックリスト ver.6 の4カテゴリ★1＋モデルカリキュラム（リテラシーレベル）",
        s_body))
    story.append(Paragraph(
        "本書は NotebookLM 用モード別ソース文書から生成した要点まとめである。"
        "合格基準は公式に非公開であり、本書の95%は学習上の到達基準（教育指標）として扱う。",
        s_note))

    scope = json.loads((ROOT / "data" / "scope-map.json").read_text(encoding="utf-8"))
    story.append(Paragraph("範囲一覧表", s_h1))
    rows = [[Paragraph("モード", s_cell), Paragraph("サブカテゴリ", s_cell),
             Paragraph("項目", s_cell)]]
    for mode in scope["modes"]:
        for sub, items in mode["subcategories"]:
            rows.append([Paragraph(mode["name"], s_cell),
                         Paragraph(sub, s_cell),
                         Paragraph("／".join(items), s_cell)])
    tbl = Table(rows, colWidths=[28 * mm, 38 * mm, 104 * mm], repeatRows=1)
    tbl.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "JP"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca3af")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(tbl)
    story.append(PageBreak())

    def parse_table(lines, i):
        header = None
        data = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                i += 1
                continue
            if header is None:
                header = cells
            else:
                data.append(cells)
            i += 1
        all_rows = [[Paragraph(c, s_cell) for c in (header or [])]]
        all_rows += [[Paragraph(c, s_cell) for c in r] for r in data]
        ncols = max(len(r) for r in all_rows) if all_rows else 1
        width = 170 * mm / ncols
        t = Table(all_rows, colWidths=[width] * ncols, repeatRows=1)
        t.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "JP"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca3af")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        return t, i

    for idx, fname in enumerate(SOURCE_FILES):
        text = (SOURCES / fname).read_text(encoding="utf-8")
        lines = text.splitlines()
        i = 0
        while i < len(lines):
            stripped = lines[i].strip()
            if stripped.startswith("|"):
                t, i = parse_table(lines, i)
                story.append(t)
                story.append(Spacer(1, 4))
                continue
            i += 1
            if not stripped or stripped == "---":
                continue
            if stripped.startswith("### "):
                story.append(Paragraph(stripped[4:], s_h3))
            elif stripped.startswith("## "):
                story.append(Paragraph(stripped[3:], s_h2))
            elif stripped.startswith("# "):
                story.append(Paragraph(stripped[2:], s_h1))
            elif stripped.startswith("- "):
                story.append(Paragraph("・" + stripped[2:], s_bullet))
            elif stripped.startswith("※"):
                story.append(Paragraph(stripped, s_note))
            else:
                story.append(Paragraph(stripped, s_body))
        if idx < len(SOURCE_FILES) - 1:
            story.append(PageBreak())

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("JP", 8)
        canvas.setFillColor(colors.HexColor("#6b7280"))
        canvas.drawString(15 * mm, 10 * mm,
                          "DS検定 要点まとめ（出典：一般社団法人データサイエンティスト協会／確認日 2026-12-11）")
        canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, str(doc.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                            leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm,
                            title="DS検定 要点まとめ", author="DS検定マスター")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("generated:", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
