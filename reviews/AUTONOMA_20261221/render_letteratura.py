#!/usr/bin/env python3
"""Render the reviewed bibliography section to a self-contained A4 PDF."""
import argparse
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def markup(text):
    text = html.escape(text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', r'<link href="\2" color="#155c89"><u>\1</u></link>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'`([^`]+)`', r'<font color="#445569">\1</font>', text)
    return text


def render(source, dest):
    for suffix, file in [('', 'DejaVuSans.ttf'), ('Bold', 'DejaVuSans-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont('DVS' + suffix, '/usr/share/fonts/truetype/dejavu/' + file))
    pdfmetrics.registerFontFamily('DVS', normal='DVS', bold='DVSBold')
    normal = ParagraphStyle('Normal', fontName='DVS', fontSize=9.3, leading=12.0, textColor=colors.HexColor('#17212b'), spaceAfter=5)
    title = ParagraphStyle('Title', parent=normal, fontName='DVSBold', fontSize=18, leading=23, spaceAfter=12, keepWithNext=True)
    heading = ParagraphStyle('Heading', parent=normal, fontName='DVSBold', fontSize=12, leading=16, spaceBefore=7, spaceAfter=5, keepWithNext=True)
    bullet = ParagraphStyle('Bullet', parent=normal, leftIndent=11, firstLineIndent=-9, spaceAfter=5)
    story = []
    for block in source.read_text().split('\n\n'):
        block = block.strip()
        if not block:
            continue
        if block.startswith('# '):
            story.append(Paragraph(markup(block[2:]), title))
        elif block.startswith('## '):
            story.append(Paragraph(markup(block[3:]), heading))
        elif block.startswith('- '):
            for item in block.split('\n'):
                if item.startswith('- '):
                    story.append(Paragraph('• ' + markup(item[2:]), bullet))
                else:
                    story.append(Paragraph(markup(item), bullet))
        else:
            story.append(Paragraph(markup(block.replace('\n', ' ')), normal))

    def footer(canvas, doc):
        canvas.setStrokeColor(colors.HexColor('#cbd5df'))
        canvas.line(42, 37, A4[0]-42, 37)
        canvas.setFont('DVS', 8)
        canvas.setFillColor(colors.HexColor('#536475'))
        canvas.drawString(42, 25, 'BL–HMI · Appendice bibliografica · 23 dicembre 2026')
        canvas.drawRightString(A4[0]-42, 25, str(doc.page))

    pdf = SimpleDocTemplate(str(dest), pagesize=A4, leftMargin=42, rightMargin=42, topMargin=40, bottomMargin=48,
                            title='Confronto con la letteratura e contributi del progetto BL–HMI')
    pdf.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    render(args.source, args.destination)
