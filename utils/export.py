import io
import json
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from database.db import get_connection
from config import DATA_DIR


SIGNATURES_FILE = os.path.join(DATA_DIR, "signatures.json")


def get_signatures():
    if os.path.exists(SIGNATURES_FILE):
        with open(SIGNATURES_FILE, "r") as f:
            return json.load(f)
    return {
        "kpu_name": "Rina Wati",
        "kpu_title": "Ketua KPU",
        "admin_name": "Dr. Budi Santoso",
        "admin_title": "Super Admin / Pembina Kampus",
    }


def save_signatures(data):
    os.makedirs(os.path.dirname(SIGNATURES_FILE), exist_ok=True)
    with open(SIGNATURES_FILE, "w") as f:
        json.dump(data, f, indent=2)


def generate_berita_acara(round_num=1):
    conn = get_connection()
    campus = conn.execute("SELECT * FROM campus_config WHERE id = 1").fetchone()
    candidates = conn.execute(
        """SELECT c.*, u.name as candidate_name, cp.full_name, cp.faculty
           FROM candidates c
           JOIN registrations r ON c.registration_id = r.id
           JOIN users u ON r.user_id = u.id
           LEFT JOIN candidate_profiles cp ON cp.candidate_id = c.id
           WHERE c.round = ? AND c.position = 'presiden'
           ORDER BY c.total_votes DESC""",
        (round_num,),
    ).fetchall()
    total_votes = conn.execute(
        "SELECT COUNT(DISTINCT voter_id) as total FROM votes WHERE round = ?", (round_num,)
    ).fetchone()
    conn.close()

    sigs = get_signatures()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm, leftMargin=2.5 * cm, rightMargin=2.5 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], fontSize=16, alignment=TA_CENTER, spaceAfter=6)
    subtitle_style = ParagraphStyle("SubtitleCustom", parent=styles["Normal"], fontSize=12, alignment=TA_CENTER, spaceAfter=20)
    normal_style = styles["Normal"]
    normal_style.fontSize = 11
    normal_style.leading = 16
    story = []

    story.append(Paragraph("BERITA ACARA", title_style))
    story.append(Paragraph("PEMILU RAYA BEM", subtitle_style))
    story.append(Paragraph(f"Putaran: {round_num}", normal_style))
    story.append(Paragraph(f"Tanggal: {datetime.now().strftime('%d %B %Y')}", normal_style))
    story.append(Paragraph(f"Kampus: {campus['campus_name'] if campus else '-'}", normal_style))
    story.append(Spacer(1, 0.5 * cm))
    story.append(Paragraph("HASIL PERHITUNGAN SUARA", title_style))
    story.append(Spacer(1, 0.3 * cm))

    data = [["No", "Nama Calon Presiden", "Fakultas", "Total Suara"]]
    for i, c in enumerate(candidates, 1):
        data.append([str(i), c["full_name"] or c["candidate_name"], c["faculty"] or "-", str(c["total_votes"])])

    data.append(["", "", "TOTAL VOTE", str(total_votes["total"])])
    table = Table(data, colWidths=[1.5 * cm, 7 * cm, 5 * cm, 3.5 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a237e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, 0), 11),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 1), (-1, -1), 10),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ALIGN", (1, 1), (1, -1), "LEFT"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e8eaf6")),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 1.5 * cm))
    story.append(Paragraph("Keterangan:", normal_style))
    story.append(Paragraph("Berita acara ini sah dan merupakan hasil resmi perhitungan suara pemilu BEM.", normal_style))
    story.append(Spacer(1, 2 * cm))

    col_width = 8 * cm
    title_style_right = ParagraphStyle("TitleRight", parent=styles["Normal"], fontSize=11, alignment=TA_CENTER)
    name_style = ParagraphStyle("NameStyle", parent=styles["Normal"], fontSize=11, alignment=TA_CENTER, fontName="Helvetica-Bold")

    sign_data = [
        [Paragraph(sigs["kpu_title"], title_style_right), Paragraph(sigs["admin_title"], title_style_right)],
        ["", ""],
        ["", ""],
        ["", ""],
        ["", ""],
        ["", ""],
        ["______________________", "______________________"],
        [Paragraph(sigs["kpu_name"], name_style), Paragraph(sigs["admin_name"], name_style)],
    ]

    sign_table = Table(sign_data, colWidths=[col_width, col_width])
    sign_table.setStyle(TableStyle([
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 6), (-1, 6), 1),
        ("BOTTOMPADDING", (0, 6), (-1, 6), 0),
    ]))
    story.append(sign_table)
    doc.build(story)
    buf.seek(0)
    return buf
