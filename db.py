import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()
CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "terrabank"),
}


def getconnection():
    return mysql.connector.connect(**CONFIG)


def cari_username(username):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id_user, username, password_hash, nama_lengkap, role, status "
            "FROM users WHERE username = %s",
            (username,),
        )
        return cur.fetchone()
    finally:
        conn.close()


def catat_log(id_user, aktivitas):
    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO log_aktivitas (id_user, aktivitas) VALUES (%s, %s)",
            (id_user, aktivitas),
        )
        conn.commit()
    finally:
        conn.close()
