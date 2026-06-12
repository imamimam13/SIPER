import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data", "siper.db")
STATIC_DIR = os.path.join(BASE_DIR, "static")
DATA_DIR = os.path.join(BASE_DIR, "data")

CAMPUS_DEFAULTS = {
    "campus_name": "Universitas Teknologi Indonesia",
    "latitude": -6.200000,
    "longitude": 106.816666,
    "radius_meters": 500,
}

ROLES = {
    "SUPER_ADMIN": "super_admin",
    "KPU": "kpu",
    "MAHASISWA": "mahasiswa",
}

PHASES = {
    "PENDAFTARAN": "pendaftaran",
    "VERIFIKASI": "verifikasi",
    "KAMPANYE": "kampanye",
    "VOTING": "voting",
}

POSITIONS = {
    "PRESIDEN": "presiden",
    "WAKIL": "wakil_presiden",
}

CANDIDATE_STATUS = {
    "PENDING": "pending",
    "APPROVED": "approved",
    "REJECTED": "rejected",
}

DEFAULT_PASSWORDS = {
    "super_admin": "admin123",
    "kpu": "kpu123",
    "mahasiswa": "pass123",
}
