import json
import bcrypt
from database.db import get_connection
from config import CAMPUS_DEFAULTS


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def seed_users(cursor):
    users = [
        ("ADMIN001", "Dr. Budi Santoso", "admin@uti.ac.id", hash_password("admin123"), "super_admin"),
        ("KPU001", "Rina Wati", "rina@uti.ac.id", hash_password("kpu123"), "kpu"),
        ("KPU002", "Andi Pratama", "andi@uti.ac.id", hash_password("kpu123"), "kpu"),
        ("2024001", "Ahmad Fauzi", "ahmad@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024002", "Siti Rahmawati", "siti@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024003", "Rizky Pratama", "rizky@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024004", "Dewi Lestari", "dewi@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024005", "Budi Santoso", "budi@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024006", "Ayu Permata", "ayu@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024007", "Hendra Wijaya", "hendra@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024008", "Rina Sari", "rina.sari@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024009", "Dani Kurniawan", "dani@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024010", "Maya Putri", "maya@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024011", "Fajar Nugroho", "fajar@uti.ac.id", hash_password("pass123"), "mahasiswa"),
        ("2024012", "Lia Anggraini", "lia@uti.ac.id", hash_password("pass123"), "mahasiswa"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO users (nim, name, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
        users,
    )


def seed_campus_config(cursor):
    cursor.execute(
        "INSERT OR IGNORE INTO campus_config (id, campus_name, latitude, longitude, radius_meters) VALUES (1, ?, ?, ?, ?)",
        (
            CAMPUS_DEFAULTS["campus_name"],
            CAMPUS_DEFAULTS["latitude"],
            CAMPUS_DEFAULTS["longitude"],
            CAMPUS_DEFAULTS["radius_meters"],
        ),
    )


def seed_election_phases(cursor):
    phases = [
        ("pendaftaran", "2026-06-01", "2026-06-15", 0, 1),
        ("verifikasi", "2026-06-16", "2026-06-20", 0, 1),
        ("kampanye", "2026-06-21", "2026-06-30", 0, 1),
        ("voting", "2026-07-01", "2026-07-02", 1, 1),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO election_phases (phase_name, start_date, end_date, is_active, round) VALUES (?, ?, ?, ?, ?)",
        phases,
    )


def seed_registrations(cursor):
    registrations = [
        (4, "presiden", "Visi: Mewujudkan BEM yang aspiratif, inovatif, dan berdaya saing.\n\nMisi:\n1. Memperkuat forum aspirasi mahasiswa\n2. Meningkatkan program kerja berbasis teknologi\n3. Memperjuangkan hak-hak mahasiswa", None, "approved", 1),
        (5, "wakil_presiden", "Visi: Bersama membangun BEM yang inklusif.\n\nMisi:\n1. Menjadi jembatan aspirasi seluruh mahasiswa\n2. Mengoptimalkan kerja sama antar divisi", None, "approved", 1),
        (6, "presiden", "Visi: BEM yang kolaboratif dan transparan untuk semua mahasiswa.\n\nMisi:\n1. Membuka akses informasi seluas-luasnya\n2. Mengadakan event kemahasiswaan rutin\n3. Membangun jaringan alumni", None, "approved", 1),
        (7, "wakil_presiden", "Visi: Transparansi dan kolaborasi.\n\nMisi:\n1. Memperkuat komunikasi antar fakultas\n2. Mengoptimalkan program kerja bersama", None, "approved", 1),
        (8, "presiden", "Visi: Perubahan nyata melalui kerja nyata dan kepedulian.\n\nMisi:\n1. Prioritas pada kesejahteraan mahasiswa\n2. Program studi banding antar fakultas\n3. Sustainability project untuk kampus", None, "approved", 1),
        (9, "wakil_presiden", "Visi: Kerja nyata untuk mahasiswa.\n\nMisi:\n1. Mendukung program presiden\n2. Mengaktifkan komunitas-komunitas kampus", None, "approved", 1),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO registrations (user_id, position, vision_mission, documents_path, status, reviewed_by) VALUES (?, ?, ?, ?, ?, ?)",
        registrations,
    )


def seed_candidates(cursor):
    candidates = [
        (1, "presiden", 1, 1, 3),
        (2, "wakil_presiden", 1, 1, 0),
        (3, "presiden", 1, 1, 2),
        (4, "wakil_presiden", 1, 1, 0),
        (5, "presiden", 1, 1, 1),
        (6, "wakil_presiden", 1, 1, 0),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO candidates (registration_id, position, round, is_active, total_votes) VALUES (?, ?, ?, ?, ?)",
        candidates,
    )


def seed_candidate_profiles(cursor):
    profiles = [
        (
            1,
            "Ahmad Fauzi",
            "2024001",
            "Teknik Informatika",
            None,
            "Visi: Mewujudkan BEM yang aspiratif, inovatif, dan berdaya saing.\n\nMisi:\n1. Memperkuat forum aspirasi mahasiswa\n2. Meningkatkan program kerja berbasis teknologi\n3. Memperjuangkan hak-hak mahasiswa",
            "@ahmad_siti_bem",
            None,
            None,
            None,
        ),
        (
            3,
            "Rizky Pratama",
            "2024003",
            "Sistem Informasi",
            None,
            "Visi: BEM yang kolaboratif dan transparan untuk semua mahasiswa.\n\nMisi:\n1. Membuka akses informasi seluas-luasnya\n2. Mengadakan event kemahasiswaan rutin\n3. Membangun jaringan alumni",
            "@rizky_dewi_bem",
            None,
            None,
            None,
        ),
        (
            5,
            "Budi Santoso",
            "2024005",
            "Manajemen Informatika",
            None,
            "Visi: Perubahan nyata melalui kerja nyata dan kepedulian.\n\nMisi:\n1. Prioritas pada kesejahteraan mahasiswa\n2. Program studi banding antar fakultas\n3. Sustainability project untuk kampus",
            "@budi_ayu_bem",
            None,
            None,
            None,
        ),
        (
            2,
            "Siti Rahmawati",
            "2024002",
            "Teknik Informatika",
            None,
            "Visi: Bersama membangun BEM yang inklusif.\n\nMisi:\n1. Menjadi jembatan aspirasi seluruh mahasiswa\n2. Mengoptimalkan kerja sama antar divisi\n3. Meningkatkan kualitas program kerja",
            "@ahmad_siti_bem",
            None,
            None,
            None,
        ),
        (
            4,
            "Dewi Lestari",
            "2024004",
            "Sistem Informasi",
            None,
            "Visi: Transparansi dan kolaborasi.\n\nMisi:\n1. Memperkuat komunikasi antar fakultas\n2. Mengoptimalkan program kerja bersama\n3. Membuka ruang diskusi mahasiswa",
            "@rizky_dewi_bem",
            None,
            None,
            None,
        ),
        (
            6,
            "Ayu Permata",
            "2024006",
            "Manajemen Informatika",
            None,
            "Visi: Kerja nyata untuk mahasiswa.\n\nMisi:\n1. Mendukung program presiden\n2. Mengaktifkan komunitas-komunitas kampus\n3. Mempererat silaturahmi antar angkatan",
            "@budi_ayu_bem",
            None,
            None,
            None,
        ),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO candidate_profiles (candidate_id, full_name, nim, faculty, photo_path, vision_mission, social_instagram, social_twitter, social_tiktok, campaign_documents) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        profiles,
    )


def seed_votes(cursor):
    votes = [
        (10, 1, 1, -6.200100, 106.816700, "mock_device_1"),
        (11, 1, 1, -6.200200, 106.816800, "mock_device_2"),
        (12, 3, 1, -6.200300, 106.816900, "mock_device_3"),
        (13, 3, 1, -6.200400, 106.817000, "mock_device_4"),
        (14, 1, 1, -6.200500, 106.817100, "mock_device_5"),
        (15, 5, 1, -6.200600, 106.817200, "mock_device_6"),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO votes (voter_id, candidate_id, round, latitude, longitude, device_fingerprint) VALUES (?, ?, ?, ?, ?, ?)",
        votes,
    )


def seed_campaign_info(cursor):
    cursor.execute(
        """INSERT OR IGNORE INTO campaign_info 
           (id, title, description, banner_image_path, video_url, social_instagram, social_twitter, social_tiktok, is_active, created_by)
           VALUES (1, ?, ?, NULL, ?, ?, ?, ?, 1, 1)""",
        (
            "PEMILU RAYA BEM UTI 2026",
            "Pemilihan Umum Badan Eksekutif Mahasiswa Universitas Teknologi Indonesia Tahun 2026.\n\nGunakan hak pilihmu dengan bijak! Setiap suara menentukan masa depan BEM kita.",
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
            "@bem_uti",
            "@bem_uti",
            "@bem_uti",
        ),
    )


def seed_qr_tokens(cursor):
    cursor.execute(
        "INSERT OR IGNORE INTO qr_tokens (token, round, phase_id, is_active, expires_at) VALUES (?, 1, 4, 1, '2026-07-02 23:59:59')",
        ("MOCKQR2026PUTARAN1",),
    )


def seed_all_mockup():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        seed_users(cursor)
        seed_campus_config(cursor)
        seed_election_phases(cursor)
        seed_registrations(cursor)
        seed_candidates(cursor)
        seed_candidate_profiles(cursor)
        seed_votes(cursor)
        seed_campaign_info(cursor)
        seed_qr_tokens(cursor)
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def reset_all_data():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        tables = [
            "votes",
            "qr_tokens",
            "candidate_profiles",
            "candidates",
            "registrations",
            "campaign_info",
            "election_phases",
            "campus_config",
            "users",
        ]
        for table in tables:
            cursor.execute(f"DELETE FROM {table}")
        cursor.execute("DELETE FROM sqlite_sequence")
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def reset_and_seed():
    reset_all_data()
    seed_all_mockup()
