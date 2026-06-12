from database.db import init_db
from database.mockup_data import seed_all_mockup, reset_and_seed, reset_all_data


def ensure_database():
    init_db()
