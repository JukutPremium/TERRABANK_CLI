import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _wajib(nama, boleh_kosong=False):
    nilai = os.getenv(nama)
    if nilai is None or (nilai == "" and not boleh_kosong):
        raise RuntimeError(f"Variabel {nama} belum diatur di file .env")
    return nilai


CONFIG = {
    "host": _wajib("DB_HOST"),
    "port": int(_wajib("DB_PORT")),
    "user": _wajib("DB_USER"),
    "password": _wajib("DB_PASSWORD", boleh_kosong=True),
    "database": _wajib("DB_NAME"),
}


def getconnection():
    return mysql.connector.connect(**CONFIG)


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