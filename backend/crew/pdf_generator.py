# crew/pdf_generator.py
# =============================================
# PDF report generator using ReportLab
# =============================================

import os
from datetime import datetime
from typing import List, Dict, Optional
from loguru import logger

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    Table, TableStyle, PageBreak
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY


OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs", "reports")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_pdf_report(
    research_id: str,
    query: str,
    summary: str,
    report: str,
    sources: List[Dict],
) -> Optional[str]:
    """
    Generate a professional PDF research report.

    Args:
        research_id: Unique identifier for this research session.
        query: Original user query.
        summary: Executive summary text.
        report: Full report text (markdown-ish).
        sources: List of source dicts with title/url/snippet.

    Returns:
        Absolute path to the generated PDF file, or None on failure.
    """
    filename = f"report_{research_id[:8]}.pdf"
    filepath = os.path.join(OUTPUT_DIR, filename)

    # Check if file already exists to prevent duplicates
    if os.path.exists(filepath):
        logger.warning(f"[PDF] File already exists, skipping generation: {filepath}")
        return filepath

    try:
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=2 * cm,
            leftMargin=2 * cm,
            topMargin=2.5 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        # Custom styles
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=colors.HexColor("#1a1a2e"),
            spaceAfter=6,
        )
        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=11,
            textColor=colors.HexColor("#555555"),
            spaceAfter=20,
        )
        h1_style = ParagraphStyle(
            "H1",
            parent=styles["Heading1"],
            fontSize=15,
            textColor=colors.HexColor("#16213e"),
            spaceBefore=16,
            spaceAfter=6,
            borderPad=4,
        )
        h2_style = ParagraphStyle(
            "H2",
            parent=styles["Heading2"],
            fontSize=12,
            textColor=colors.HexColor("#0f3460"),
            spaceBefore=10,
            spaceAfter=4,
        )
        body_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=10,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceAfter=8,
        )
        source_style = ParagraphStyle(
            "Source",
            parent=styles["Normal"],
            fontSize=8,
            textColor=colors.HexColor("#0f3460"),
            leftIndent=10,
            spaceAfter=4,
        )

        story = []

        # ── Cover section ───────────────────────────────────────────
        story.append(Spacer(1, 1 * cm))
        story.append(Paragraph("ResearchOS", subtitle_style))
        story.append(Paragraph(f"Research Report: {query}", title_style))
        story.append(Paragraph(
            f"Generated: {datetime.utcnow().strftime('%B %d, %Y at %H:%M UTC')} | ID: {research_id[:8]}",
            subtitle_style,
        ))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#e94560")))
        story.append(Spacer(1, 0.5 * cm))

        # ── Executive Summary ────────────────────────────────────────
        story.append(Paragraph("Executive Summary", h1_style))
        for para in _split_paragraphs(summary):
            story.append(Paragraph(para, body_style))

        story.append(PageBreak())

        # ── Full Report ──────────────────────────────────────────────
        story.append(Paragraph("Full Research Report", h1_style))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dddddd")))
        story.append(Spacer(1, 0.3 * cm))

        # Parse basic markdown headings (## and ###) into styled paragraphs
        for line in report.splitlines():
            stripped = line.strip()
            if stripped.startswith("## "):
                story.append(Paragraph(stripped[3:], h1_style))
            elif stripped.startswith("### "):
                story.append(Paragraph(stripped[4:], h2_style))
            elif stripped.startswith("- ") or stripped.startswith("* "):
                story.append(Paragraph(f"• {stripped[2:]}", body_style))
            elif stripped:
                story.append(Paragraph(stripped, body_style))
            else:
                story.append(Spacer(1, 0.2 * cm))

        # ── Sources ──────────────────────────────────────────────────
        if sources:
            story.append(PageBreak())
            story.append(Paragraph("Sources & References", h1_style))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#dddddd")))
            story.append(Spacer(1, 0.3 * cm))

            for i, src in enumerate(sources, 1):
                story.append(Paragraph(
                    f"[{i}] <b>{src.get('title', 'Untitled')}</b>",
                    body_style,
                ))
                story.append(Paragraph(
                    f"URL: <link href='{src.get('url', '')}' color='blue'>{src.get('url', '')}</link>",
                    source_style,
                ))
                if src.get("snippet"):
                    story.append(Paragraph(src["snippet"][:200] + "...", source_style))
                story.append(Spacer(1, 0.2 * cm))

        # ── Footer note ──────────────────────────────────────────────
        story.append(Spacer(1, 1 * cm))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#eeeeee")))
        story.append(Paragraph(
            "This report was generated by ResearchOS — an AI-powered multi-agent research platform.",
            ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8,
                           textColor=colors.grey, alignment=TA_CENTER),
        ))

        doc.build(story)
        logger.info(f"[PDF] Report saved: {filepath}")
        return filepath

    except Exception as e:
        logger.error(f"[PDF] Failed to generate report: {e}")
        return None


def _split_paragraphs(text: str) -> List[str]:
    """Split text into non-empty paragraphs."""
    return [p.strip() for p in text.split("\n\n") if p.strip()]
