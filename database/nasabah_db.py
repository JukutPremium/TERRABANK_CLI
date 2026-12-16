from database.koneksi import getconnection


def daftar_rekening_saya(id_user):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT r.no_rekening, r.jenis, r.saldo, r.status, r.tanggal_buka
            FROM rekening r
            JOIN nasabah n ON n.id_nasabah = r.id_nasabah
            WHERE n.id_user = %s
            ORDER BY r.no_rekening
            """,
            (id_user,),
        )
        return cur.fetchall()
    finally:
        conn.close()


def cek_saldo(no_rekening, id_user):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT r.no_rekening, r.jenis, r.saldo, r.status
            FROM rekening r
            JOIN nasabah n ON n.id_nasabah = r.id_nasabah
            WHERE r.no_rekening = %s AND n.id_user = %s
            """,
            (no_rekening, id_user),
        )
        return cur.fetchone()
    finally:
        conn.close()
