import mysql.connector

from database.koneksi import getconnection


def daftar_rekening_saya(id_user):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionery=True)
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


# buat pengaduan sama cek pengaduan
def kirim_pengaduan(id_user, no_rekening, alasan):
    if not alasan.strip():
        raise ValueError("Alasan pengaduan tidak boleh kosong.")

    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT r.id_nasabah
            FROM rekening r
            JOIN nasabah n ON n.id_nasabah = r.id_nasabah
            WHERE r.no_rekening = %s AND n.id_user = %s
            """,
            (no_rekening, id_user),
        )
        data = cur.fetchone()
        if data is None:
            raise ValueError("Rekening tidak ditemukan atau bukan milik Anda.")

        cur.execute(
            "INSERT INTO pengaduan (id_nasabah, no_rekening, alasan) "
            "VALUES (%s, %s, %s)",
            (data["id_nasabah"], no_rekening, alasan.strip()),
        )
        conn.commit()
        return cur.lastrowid
    except mysql.connector.IntegrityError as e:
        conn.rollback()
        if "uq_pengaduan_menunggu" in str(e):
            raise ValueError(
                "Rekening ini masih memiliki pengaduan yang menunggu diproses."
            )
        raise
    finally:
        conn.close()


def daftar_pengaduan_saya(id_user):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT p.id_pengaduan, p.no_rekening, p.alasan, p.status,
                p.tanggapan, p.waktu_ajuan, p.waktu_tanggapan,
                u_cs.nama_lengkap AS petugas
            FROM pengaduan p
            JOIN nasabah n ON n.id_nasabah = p.id_nasabah
            LEFT JOIN users u_cs ON u_cs.id_user = p.id_petugas
            WHERE n.id_user = %s
            ORDER BY p.waktu_ajuan DESC
            """,
            (id_user,),
        )
        return cur.fetchall()
    finally:
        conn.close()
