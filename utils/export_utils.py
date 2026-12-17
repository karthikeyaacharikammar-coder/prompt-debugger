"""
utils/export_utils.py
Export prompt history / analysis results to CSV and PDF.
"""

from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
from fpdf import FPDF


def prompts_to_dataframe(prompts: list) -> pd.DataFrame:
    """Convert a list of sqlite3.Row prompt records into a DataFrame."""
    rows = []
    for p in prompts:
        rows.append(
            {
                "ID": p["id"],
                "Original Prompt": p["original_prompt"],
                "Improved Prompt": p["improved_prompt"] or "",
                "Style": p["style"] or "",
                "Category": p["category"] or "",
                "Score": p["overall_score"] or 0,
                "Created At": p["created_at"],
            }
        )
    return pd.DataFrame(rows)


def export_csv(prompts: list) -> bytes:
    df = prompts_to_dataframe(prompts)
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue().encode("utf-8")


class _PromptPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(88, 28, 135)
        self.cell(0, 10, "Prompt Debugger - Export Report", ln=True, align="C")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, f"Generated {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", ln=True, align="C")
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def _sanitize(text: str) -> str:
    """FPDF core fonts are latin-1 only; strip characters they can't render."""
    if not text:
        return ""
    return text.encode("latin-1", "replace").decode("latin-1")


def export_pdf(prompts: list) -> bytes:
    pdf = _PromptPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    for idx, p in enumerate(prompts, start=1):
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(30, 30, 30)
        pdf.multi_cell(0, 7, _sanitize(f"{idx}. Score: {p['overall_score'] or 'N/A'}  |  "
                                        f"Category: {p['category'] or 'N/A'}  |  "
                                        f"Style: {p['style'] or 'N/A'}"))

        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(60, 60, 60)
        pdf.multi_cell(0, 6, _sanitize(f"Original: {p['original_prompt']}"))

        if p["improved_prompt"]:
            pdf.set_text_color(40, 90, 40)
            pdf.multi_cell(0, 6, _sanitize(f"Improved: {p['improved_prompt']}"))

        pdf.set_text_color(120, 120, 120)
        pdf.set_font("Helvetica", "I", 8)
        pdf.multi_cell(0, 5, _sanitize(f"Created: {p['created_at']}"))
        pdf.ln(3)
        pdf.set_draw_color(220, 220, 220)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

    output = pdf.output(dest="S")
    if isinstance(output, str):
        return output.encode("latin-1")
    return bytes(output)


def export_single_analysis_pdf(original: str, improved: str, analysis: dict) -> bytes:
    pdf = _PromptPDF()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(30, 30, 30)
    pdf.multi_cell(0, 7, _sanitize(f"Overall Score: {analysis.get('overall_score', 'N/A')}/100"))
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    for label in ["clarity", "specificity", "context", "structure", "ambiguity", "completeness"]:
        pdf.cell(0, 6, _sanitize(f"{label.capitalize()}: {analysis.get(label, 'N/A')}"), ln=True)

    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Original Prompt", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 6, _sanitize(original))

    if improved:
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Improved Prompt", ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, _sanitize(improved))

    if analysis.get("issues"):
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Issues Detected", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for issue in analysis["issues"]:
            pdf.multi_cell(0, 6, _sanitize(f"- {issue}"))

    if analysis.get("suggestions"):
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Suggestions", ln=True)
        pdf.set_font("Helvetica", "", 10)
        for s in analysis["suggestions"]:
            pdf.multi_cell(0, 6, _sanitize(f"- {s}"))

    output = pdf.output(dest="S")
    if isinstance(output, str):
        return output.encode("latin-1")
    return bytes(output)
