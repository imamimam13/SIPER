import uuid
import qrcode
import io
import base64
from database.db import get_connection


def generate_qr_token(round_num, phase_id):
    token = f"SIPER-{round_num}-{uuid.uuid4().hex[:12].upper()}"
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO qr_tokens (token, round, phase_id, is_active, expires_at) VALUES (?, ?, ?, 1, NULL)",
            (token, round_num, phase_id),
        )
        conn.commit()
    finally:
        conn.close()
    return token


def validate_qr_token(token):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM qr_tokens WHERE token = ? AND is_active = 1", (token,)
    ).fetchone()
    conn.close()
    if not row:
        return False, "QR code tidak valid atau sudah tidak aktif."
    if row["expires_at"]:
        from datetime import datetime

        if datetime.now().isoformat() > row["expires_at"]:
            return False, "QR code sudah kedaluwarsa."
    return True, dict(row)


def generate_qr_image(token, campus_name="PEMILU RAYA BEM"):
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
    qr.add_data(token)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


def generate_qr_base64(token):
    buf = generate_qr_image(token)
    return base64.b64encode(buf.read()).decode()


def get_active_tokens(round_num=None):
    conn = get_connection()
    if round_num:
        rows = conn.execute(
            "SELECT * FROM qr_tokens WHERE round = ? AND is_active = 1 ORDER BY created_at DESC",
            (round_num,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM qr_tokens WHERE is_active = 1 ORDER BY created_at DESC"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
