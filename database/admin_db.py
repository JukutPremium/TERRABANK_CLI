from database.koneksi import getconnection


#KELOLA AKUN CS
def daftar_cs():
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT id_user, username, nama_lengkap, status
            FROM users
            WHERE role = 'cs'
            ORDER BY id_user
            """
        )
        return cur.fetchall()
    finally:
        conn.close()


def tambah_cs(username, password_hash, nama_lengkap):
    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (username, password_hash, nama_lengkap, role, status) "
            "VALUES (%s, %s, %s, 'cs', 'aktif')",
            (username, password_hash, nama_lengkap),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def ubah_cs(id_user, nama_lengkap, status):
    if status not in ("aktif", "nonaktif"):
        raise ValueError("Status harus 'aktif' atau 'nonaktif'.")

    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE users
            SET nama_lengkap = %s, status = %s
            WHERE id_user = %s AND role = 'cs'
            """,
            (nama_lengkap, status, id_user),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def nonaktifkan_cs(id_user):
    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE users
            SET status = 'nonaktif'
            WHERE id_user = %s AND role = 'cs'
            """,
            (id_user,),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


#LAPORAN GLOBAL
def laporan_total_saldo():
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT COUNT(*) AS jumlah_rekening,
                COALESCE(SUM(saldo), 0) AS total_saldo
            FROM rekening
            """
        )
        return cur.fetchone()
    finally:
        conn.close()


def laporan_transaksi_per_jenis():
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT jenis,
                COUNT(*) AS jumlah_transaksi,
                COALESCE(SUM(jumlah), 0) AS total_nominal
            FROM transaksi
            GROUP BY jenis
            """
        )
        return cur.fetchall()
    finally:
        conn.close()


def laporan_saldo_per_nasabah(min_saldo=0):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT n.id_nasabah, u.nama_lengkap,
                COUNT(r.no_rekening) AS jumlah_rekening,
                COALESCE(SUM(r.saldo), 0) AS total_saldo,
                COALESCE(AVG(r.saldo), 0) AS rata_rata_saldo
            FROM nasabah n
            JOIN users u ON u.id_user = n.id_user
            LEFT JOIN rekening r ON r.id_nasabah = n.id_nasabah
            GROUP BY n.id_nasabah, u.nama_lengkap
            HAVING COALESCE(SUM(r.saldo), 0) >= %s
            ORDER BY total_saldo DESC
            """,
            (min_saldo,),
        )
        return cur.fetchall()
    finally:
        conn.close()


#RESET PASSWORD (TAMBAHAN)
def daftar_semua_user():
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id_user, username, nama_lengkap, role, status "
            "FROM users ORDER BY id_user"
        )
        return cur.fetchall()
    finally:
        conn.close()


def reset_password(id_user, password_hash_baru):
    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET password_hash = %s WHERE id_user = %s",
            (password_hash_baru, id_user),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


# LIHAT LOG AKTIVITAS (TAMBAHAN) 
def ambil_log_aktivitas(batas=50):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT l.id_log, l.waktu, u.username, u.nama_lengkap,
                u.role, l.aktivitas
            FROM log_aktivitas l
            JOIN users u ON u.id_user = l.id_user
            ORDER BY l.waktu DESC
            LIMIT %s
            """,
            (batas,),
        )
        return cur.fetchall()
    finally:
        conn.close()
