"""Addendum L (local dynamic quenching) to the report of 28/12: HTML built from reviews/QUENCHING_LOCALE_20261228/ADDENDUM_L_20261228.md (minimal
Markdown: title, paragraphs, one table, bullet lists, bold, code), then printed to PDF with Chrome as the report."""
import html
import re
import subprocess
from pathlib import Path

ROOT = Path("/home/gianluca/BL_v8_3_stable")
SRC = ROOT / "reviews/QUENCHING_LOCALE_20261228/ADDENDUM_L_20261228.md"
OUT = ROOT / "reports/RESOCONTO_EQ8_20261228"


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    return t


def main():
    lines = SRC.read_text().splitlines()
    out, i, para, in_ul = [], 0, [], False

    def flush():
        nonlocal para
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("# "):
            flush()
            out.append(f"<h1>{inline(ln[2:])}</h1>")
        elif ln.startswith("## "):
            flush()
            out.append(f"<h2>{inline(ln[3:])}</h2>")
        elif ln.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip().replace("\x00", "|") for c in lines[i].replace("\\|", "\x00").strip().strip("|").split("|")])
                i += 1
            out.append("<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in rows[0]) + "</tr>")
            for r in rows[2:]:
                out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            out.append("</table>")
            continue
        elif ln.startswith("- "):
            flush()
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            item = [ln[2:]]
            while i + 1 < len(lines) and lines[i + 1].startswith("  ") and not lines[i + 1].startswith("- "):
                i += 1
                item.append(lines[i].strip())
            out.append("<li>" + inline(" ".join(item)) + "</li>")
            if not (i + 1 < len(lines) and lines[i + 1].startswith("- ")):
                out.append("</ul>")
                in_ul = False
        elif ln.strip() == "":
            flush()
        else:
            para.append(ln.strip())
        i += 1
    flush()
    css = ("@page { size: A4; margin: 16mm; } body { font-family: 'DejaVu Serif', Georgia, serif; font-size: 10pt; line-height: 1.4; }"
           "h1 { font-size: 15pt; } h2 { font-size: 12pt; border-bottom: 1px solid #999; } table { border-collapse: collapse; width: 100%;"
           " font-size: 8.6pt; } th, td { border: 1px solid #bbb; padding: 3pt 4pt; vertical-align: top; text-align: left; } th { background: #eef1f5; }")
    doc = (f"<!DOCTYPE html><html lang='it'><head><meta charset='utf-8'><title>Addendum L</title><style>{css}</style></head><body>"
           + "\n".join(out) + "</body></html>")
    (OUT / "ADDENDUM_L_20261228.html").write_text(doc)
    subprocess.run(["google-chrome", "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT / 'ADDENDUM_L_20261228.pdf'}", str(OUT / "ADDENDUM_L_20261228.html")],
                   check=True, capture_output=True, timeout=120)
    print("ok")


if __name__ == "__main__":
    main()
