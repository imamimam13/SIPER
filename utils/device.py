import hashlib
import time


def generate_device_fingerprint(canvas_data, webgl_data, user_agent):
    raw = f"{canvas_data}|{webgl_data}|{user_agent}"
    return hashlib.sha256(raw.encode()).hexdigest()


def get_device_token(user_id, fingerprint):
    raw = f"{user_id}|{fingerprint}|{int(time.time())}"
    return hashlib.sha256(raw.encode()).hexdigest()[:64]


def verify_device(stored_token, current_fingerprint):
    if not stored_token:
        return True
    return stored_token == current_fingerprint
