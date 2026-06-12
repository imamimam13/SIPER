import math
from database.db import get_connection


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def get_campus_config():
    conn = get_connection()
    row = conn.execute("SELECT * FROM campus_config WHERE id = 1").fetchone()
    conn.close()
    if row:
        return dict(row)
    return {
        "campus_name": "Universitas Teknologi Indonesia",
        "latitude": -6.200000,
        "longitude": 106.816666,
        "radius_meters": 500,
    }


def is_within_campus(latitude, longitude):
    campus = get_campus_config()
    distance = haversine(latitude, longitude, campus["latitude"], campus["longitude"])
    return distance <= campus["radius_meters"], distance, campus["radius_meters"]
