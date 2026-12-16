from mysql.connector import DatabaseError, IntegrityError

from database.koneksi import getconnection


# Function Customer Servis
def daftar_nasabah():
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT n.id_nasabah, u.id_user, u.username, u.nama_lengkap,
                n.nik, n.no_hp, n.alamat, u.status, n.tanggal_daftar 
            FROM nasabah n 
            JOIN users u ON u.id_user = n.id_user 
            ORDER BY n.id_nasabah
            """
        )
        return cur.fetchall()
    finally:
        conn.close()


def tambah_nasabah(username, password_hash, nama_lengkap, nik, no_hp, alamat):
    conn = getconnection()
    try:
        conn.start_transaction()
        cur = conn.cursor()

        # buat di tabel user dulu pake role nasabah
        cur.execute(
            "INSERT INTO users (username, password_hash, nama_lengkap, role, status) "
            "VALUES (%s, %s, %s, 'nasabah', 'aktif')",
            (username, password_hash, nama_lengkap),
        )
        id_user = cur.lastrowid

        # nambahin di tabel nasabah pake user_id yg baru di buat
        cur.execute(
            "INSERT INTO nasabah (id_user, nik, no_hp, alamat) VALUES (%s, %s, %s, %s)",
            (id_user, nik, no_hp, alamat),
        )
        id_nasabah = cur.lastrowid

        conn.commit()
        return id_nasabah

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ubah_nasabah(id_nasabah, nama_lengkap, no_hp, alamat):
    conn = getconnection()
    try:
        conn.start_transaction()
        cur = conn.cursor()

        cur.execute(
            "UPDATE nasabah SET no_hp = %s, alamat = %s WHERE id_nasabah = %s",
            (no_hp, alamat, id_nasabah),
        )
        cur.execute(
            """
            UPDATE users u 
            JOIN nasabah n ON n.id_user = u.id_user 
            SET u.nama_lengkap = %s 
            WHERE n.id_nasabah = %s    
            """,
            (nama_lengkap, id_nasabah),
        )
        conn.commit()
        return cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def nonaktifkan_nasabah(id_nasabah):
    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE users u 
            JOIN nasabah n ON n.id_user = u.id_user
            SET u.status = 'nonaktif' 
            WHERE n.id_nasabah = %s
            """,
            (id_nasabah,),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


# Mengelola Rekening (Buka, Blokir, Aktifin)
def buka_rekening(no_rekening, id_nasabah, jenis, saldo_awal, id_petugas):
    if saldo_awal < 0:
        raise ValueError("saldo tidak boleh negatif.")

    pesan_batas = (
        f"Nasabah sudah memiliki rekening {jenis} yang aktif. "
        "Maksimal 1 tabungan dan 1 giro aktif per nasabah."
    )

    conn = getconnection()
    try:
        conn.start_transaction()
        cur = conn.cursor()

        # cek dulu, nasabah udah punya rekening aktif dengan jenis ini belum
        cur.execute(
            "SELECT COUNT(*) FROM rekening "
            "WHERE id_nasabah = %s AND jenis = %s AND status = 'aktif'",
            (id_nasabah, jenis),
        )
        if cur.fetchone()[0] > 0:
            raise ValueError(pesan_batas)

        cur.execute(
            "INSERT INTO rekening (no_rekening, id_nasabah, jenis, saldo, status) "
            "VALUES (%s, %s, %s, %s, 'aktif')",
            (no_rekening, id_nasabah, jenis, saldo_awal),
        )

        if saldo_awal > 0:
            cur.execute(
                "INSERT INTO transaksi (no_rekening, jenis, jumlah, id_petugas, keterangan) "
                "VALUES (%s, 'saldo_awal', %s, %s, 'Setoran saldo awal')",
                (no_rekening, saldo_awal, id_petugas),
            )
        conn.commit()
    except IntegrityError as e:
        conn.rollback()
        # pengaman kalau 2 proses buka rekening barengan
        if "uq_nasabah_rekening_aktif" in str(e):
            raise ValueError(pesan_batas)
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def ubah_status_rekening(no_rekening, status_baru):
    if status_baru not in ("aktif", "diblokir"):
        raise ValueError("Status harus 'aktif' atau 'diblokir'.")

    conn = getconnection()
    try:
        conn.start_transaction()
        cur = conn.cursor()
        cur.execute(
            "UPDATE rekening SET status = %s WHERE no_rekening = %s",
            (status_baru, no_rekening),
        )
        conn.commit()
        return cur.rowcount
    except DatabaseError as e:
        conn.rollback()
        # 1644 = error dari SIGNAL di trigger (blokir permanen)
        if e.errno == 1644:
            raise ValueError(e.msg)
        # unique key: sudah ada rekening aktif lain dengan jenis yang sama
        if isinstance(e, IntegrityError) and "uq_nasabah_rekening_aktif" in str(e):
            raise ValueError(
                "Nasabah sudah memiliki rekening aktif dengan jenis yang sama."
            )
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# cek rekening & mutasi nasabah
def cari_rekening(kata_kunci):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT r.no_rekening, r.jenis, r.saldo, r.status, r.tanggal_buka,
                n.id_nasabah, n.nik, u.nama_lengkap
            FROM rekening r
            JOIN nasabah n ON n.id_nasabah = r.id_nasabah
            JOIN users u ON u.id_user = n.id_user
            WHERE r.no_rekening = %s OR n.nik = %s
            """,
            (kata_kunci, kata_kunci),
        )
        return cur.fetchall()
    finally:
        conn.close()


def mutasi_rekening(no_rekening):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT t.id_transaksi, t.waktu, t.jenis, t.jumlah,
                t.rekening_lawan, t.keterangan, u.nama_lengkap AS petugas 
            FROM transaksi t 
            LEFT JOIN users u ON u.id_user = t.id_petugas 
            WHERE t.no_rekening = %s 
            ORDER BY t.waktu DESC
            """,
            (no_rekening,),
        )
        return cur.fetchall()
    finally:
        conn.close()


# transfer duit
def transfer_dana(rek_asal, rek_tujuan, nominal, keterangan="", id_petugas=None):
    if nominal <= 0:
        raise ValueError("Nominal transfer harus lebih dari 0.")
    if rek_asal == rek_tujuan:
        raise ValueError("Rekening tujuan tidak boleh sama dengan rekening asal.")

    conn = getconnection()
    try:
        conn.start_transaction()
        cur = conn.cursor(dictionary=True)

        # Kunci dan cek rekening pengirim
        cur.execute(
            "SELECT saldo, status FROM rekening WHERE no_rekening = %s FOR UPDATE",
            (rek_asal,),
        )
        asal = cur.fetchone()
        if asal is None:
            raise ValueError("Rekening pengirim tidak ditemukan.")
        if asal["status"] != "aktif":
            raise ValueError("Rekening pengirim sedang diblokir.")
        if asal["saldo"] < nominal:
            raise ValueError("Saldo rekening pengirim tidak mencukupi.")

        # Kunci dan cek rekening penerima
        cur.execute(
            "SELECT status FROM rekening WHERE no_rekening = %s FOR UPDATE",
            (rek_tujuan,),
        )
        tujuan = cur.fetchone()
        if tujuan is None:
            raise ValueError("Rekening tujuan tidak ditemukan.")
        if tujuan["status"] != "aktif":
            raise ValueError("Rekening tujuan sedang diblokir.")

        # Potong saldo pengirim & tambah saldo penerima
        cur.execute(
            "UPDATE rekening SET saldo = saldo - %s WHERE no_rekening = %s",
            (nominal, rek_asal),
        )
        cur.execute(
            "UPDATE rekening SET saldo = saldo + %s WHERE no_rekening = %s",
            (nominal, rek_tujuan),
        )

        # Catat mutasi keluar & masuk
        cur.execute(
            "INSERT INTO transaksi (no_rekening, jenis, jumlah, rekening_lawan, id_petugas, keterangan) "
            "VALUES (%s, 'transfer_keluar', %s, %s, %s, %s)",
            (rek_asal, nominal, rek_tujuan, id_petugas, keterangan),
        )
        cur.execute(
            "INSERT INTO transaksi (no_rekening, jenis, jumlah, rekening_lawan, id_petugas, keterangan) "
            "VALUES (%s, 'transfer_masuk', %s, %s, %s, %s)",
            (rek_tujuan, nominal, rek_asal, id_petugas, keterangan),
        )

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# laporan transaksi harian
def laporan_transaksi_harian(tanggal=None):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            """
            SELECT t.waktu, t.no_rekening, u.nama_lengkap AS pemilik,
                t.jenis, t.jumlah, t.rekening_lawan, t.keterangan
            FROM transaksi t
            JOIN rekening r ON r.no_rekening = t.no_rekening
            JOIN nasabah n ON n.id_nasabah = r.id_nasabah
            JOIN users u ON u.id_user = n.id_user
            WHERE DATE(t.waktu) = COALESCE(%s, CURDATE())
            ORDER BY t.waktu DESC
            """,
            (tanggal,),
        )
        return cur.fetchall()
    finally:
        conn.close()


# pengaduan nasabah
def daftar_pengaduan(status=None):
    conn = getconnection()
    try:
        cur = conn.cursor(dictionary=True)
        if status:
            cur.execute(
                """
                SELECT p.id_pengaduan, p.no_rekening, u.nama_lengkap AS nasabah,
                    p.alasan, p.status, p.tanggapan, p.waktu_ajuan, p.waktu_tanggapan
                FROM pengaduan p
                JOIN nasabah n ON n.id_nasabah = p.id_nasabah
                JOIN users u ON u.id_user = n.id_user
                WHERE p.status = %s
                ORDER BY p.waktu_ajuan DESC
                """,
                (status,),
            )
        else:
            cur.execute(
                """
                SELECT p.id_pengaduan, p.no_rekening, u.nama_lengkap AS nasabah,
                    p.alasan, p.status, p.tanggapan, p.waktu_ajuan, p.waktu_tanggapan
                FROM pengaduan p
                JOIN nasabah n ON n.id_nasabah = p.id_nasabah
                JOIN users u ON u.id_user = n.id_user
                ORDER BY p.waktu_ajuan DESC
                """
            )
        return cur.fetchall()
    finally:
        conn.close()


def tanggapi_pengaduan(id_pengaduan, status_baru, tanggapan, id_petugas):
    if status_baru not in ("disetujui", "ditolak"):
        raise ValueError("Status keputusan harus 'disetujui' atau 'ditolak'.")
    if not tanggapan.strip():
        raise ValueError("Tanggapan tidak boleh kosong.")

    conn = getconnection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            UPDATE pengaduan
            SET status = %s,
                tanggapan = %s,
                id_petugas = %s,
                waktu_tanggapan = NOW()
            WHERE id_pengaduan = %s AND status = 'menunggu'
            """,
            (status_baru, tanggapan.strip(), id_petugas, id_pengaduan),
        )
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
