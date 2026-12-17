import hashlib

from database import auth_db


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def cek_login(username, password):
    user = auth_db.cari_username(username)
    if user is None:
        return None
    if user["password_hash"] != hash_password(password):
        return None
    return user
