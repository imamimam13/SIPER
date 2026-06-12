from datetime import datetime
from database.db import get_connection


def get_next_voting_phase():
    conn = get_connection()
    now = datetime.now().isoformat()
    row = conn.execute(
        "SELECT * FROM election_phases WHERE phase_name = 'voting' AND start_date > ? ORDER BY start_date ASC LIMIT 1",
        (now,),
    ).fetchone()
    if not row:
        row = conn.execute(
            "SELECT * FROM election_phases WHERE phase_name = 'voting' AND is_active = 1 ORDER BY start_date DESC LIMIT 1"
        ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_countdown():
    phase = get_next_voting_phase()
    if not phase:
        return None
    now = datetime.now()
    try:
        target = datetime.fromisoformat(phase["start_date"])
    except Exception:
        return None
    delta = target - now
    if delta.total_seconds() <= 0:
        return {"status": "active", "message": "Voting sedang berlangsung!", "phase": phase}
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return {
        "status": "countdown",
        "days": days,
        "hours": hours,
        "minutes": minutes,
        "seconds": seconds,
        "message": f"{days} Hari {hours:02d}:{minutes:02d}:{seconds:02d}",
        "phase": phase,
    }


def get_active_voting_phase():
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM election_phases WHERE phase_name = 'voting' AND is_active = 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None
