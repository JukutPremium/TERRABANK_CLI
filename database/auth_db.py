from database.koneksi import getconnection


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
