import functools

import mysql.connector
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

from keamanan import hash_password
from database import admin_db, cs_db
from database.koneksi import catat_log

console = Console()


# ============================================================
# HELPER UMUM
# ============================================================
def s(nilai):
    """Ubah nilai apa pun jadi teks aman untuk markup Rich."""
    return escape("" if nilai is None else str(nilai))


def rp(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def aman(fungsi):
    """Tangkap error database/validasi supaya program tidak keluar sendiri."""
    @functools.wraps(fungsi)
    def bungkus(*args, **kwargs):
        try:
            return fungsi(*args, **kwargs)
        except ValueError as e:
            console.print(f"[bold red]{escape(str(e))}[/]")
        except mysql.connector.IntegrityError:
            console.print("[bold red]Data duplikat: username atau NIK sudah terdaftar.[/]")
        except mysql.connector.Error as e:
            console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
    return bungkus


def catat(user, aktivitas):
    """Tulis ke log_aktivitas; kegagalan log tidak boleh menggagalkan aksi utama."""
    try:
        catat_log(user["id_user"], aktivitas)
    except Exception as e:
        console.print(f"[dim]Gagal mencatat log: {escape(str(e))}[/]")


def cari_username(rows, username):
    """Cari satu baris (dict) berdasarkan username, tidak peka huruf besar/kecil."""
    for r in rows:
        if str(r["username"]).lower() == username.lower():
            return r
    return None


def status_teks(status):
    warna = "green" if status == "aktif" else "red"
    return f"[{warna}]{s(status)}[/]"


# ============================================================
# HELPER TAMPILAN
# ============================================================
def jeda():
    Prompt.ask("[dim]Tekan Enter untuk kembali[/]", default="")


def tampilkan_menu(judul, opsi, warna="red", nol="Kembali", sapaan=""):
    """Cetak panel menu. `opsi` = list of (label, fungsi, tag_opsional)."""
    baris = []
    for i, (label, _, tag) in enumerate(opsi, start=1):
        tambahan = f" [dim]#{tag}[/]" if tag else ""
        baris.append(f"\\[{i}] {label}{tambahan}")
    baris.append(f"\\[0] {nol}")
    isi = (sapaan + "\n\n" if sapaan else "") + "\n".join(baris)
    console.clear()
    console.print(Panel.fit(isi, title=f"[bold]{judul}[/]", border_style=warna))


def jalankan_submenu(judul, opsi, jeda_setelah=True):
    """Loop submenu generik. Berhenti saat pengguna memilih 0 (Kembali).

    jeda_setelah=False dipakai bila isi opsi sendiri adalah submenu lain."""
    pilihan_valid = [str(i) for i in range(len(opsi) + 1)]
    while True:
        tampilkan_menu(judul, opsi)
        pilihan = Prompt.ask("Pilih menu", choices=pilihan_valid)
        if pilihan == "0":
            return
        _, fungsi, _ = opsi[int(pilihan) - 1]
        console.print()
        fungsi()
        if jeda_setelah:
            jeda()


def input_password_baru(label="Password"):
    """Minta password dua kali. Mengembalikan teks atau None bila tidak valid."""
    pw = Prompt.ask(label, password=True)
    if not pw:
        console.print("[bold red]Password wajib diisi.[/]")
        return None
    if Prompt.ask("Ulangi password", password=True) != pw:
        console.print("[bold red]Password tidak sama.[/]")
        return None
    return pw


def tabel_akun(rows, judul, dengan_role=False):
    t = Table(title=judul, header_style="bold red")
    t.add_column("ID")
    t.add_column("Username")
    t.add_column("Nama")
    if dengan_role:
        t.add_column("Role")
    t.add_column("Status")
    for r in rows:
        baris = [s(r["id_user"]), s(r["username"]), s(r["nama_lengkap"])]
        if dengan_role:
            baris.append(s(r["role"]))
        baris.append(status_teks(r["status"]))
        t.add_row(*baris)
    return t


# ============================================================
# [1] FITUR OPERASIONAL CS
# ============================================================
def cari_nasabah_nik(nik):
    """Cari satu nasabah dari daftar_nasabah() berdasarkan NIK."""
    for n in cs_db.daftar_nasabah():
        if str(n["nik"]) == nik:
            return n
    return None


def tabel_nasabah(rows):
    t = Table(title="Data Nasabah", header_style="bold red")
    for kolom in ("ID", "Username", "Nama", "NIK", "No. HP", "Alamat", "Status", "Tgl Daftar"):
        t.add_column(kolom)
    for n in rows:
        t.add_row(
            s(n["id_nasabah"]), s(n["username"]), s(n["nama_lengkap"]), s(n["nik"]),
            s(n["no_hp"]), s(n["alamat"]), status_teks(n["status"]), s(n["tanggal_daftar"]),
        )
    return t


@aman
def input_data_nasabah(user):
    console.print(Panel.fit("[bold]Input Data Nasabah[/]", border_style="red"))
    data = {
        "nama_lengkap": Prompt.ask("Nama lengkap").strip(),
        "nik": Prompt.ask("NIK (16 digit)").strip(),
        "alamat": Prompt.ask("Alamat").strip(),
        "no_hp": Prompt.ask("No. HP").strip(),
        "username": Prompt.ask("Username untuk login nasabah").strip(),
    }
    if not all(data.values()):
        console.print("[bold red]Semua data wajib diisi.[/]")
        return
    if not (data["nik"].isdigit() and len(data["nik"]) == 16):
        console.print("[bold red]NIK harus 16 digit angka.[/]")
        return
    password = input_password_baru("Password awal nasabah")
    if password is None:
        return

    id_nasabah = cs_db.tambah_nasabah(
        data["username"], hash_password(password), data["nama_lengkap"],
        data["nik"], data["no_hp"], data["alamat"],
    )
    catat(user, f"Menambah nasabah {data['nama_lengkap']} (ID {id_nasabah})")
    console.print(f"[bold green]Nasabah berhasil disimpan.[/] ID nasabah: {id_nasabah}")


@aman
def tampilkan_data_nasabah():
    rows = cs_db.daftar_nasabah()
    if not rows:
        console.print("[yellow]Belum ada data nasabah.[/]")
        return
    console.print(tabel_nasabah(rows))


@aman
def update_data_nasabah(user):
    nik = Prompt.ask("NIK nasabah yang akan diupdate").strip()
    if not nik:
        console.print("[bold red]NIK wajib diisi.[/]")
        return
    n = cari_nasabah_nik(nik)
    if n is None:
        console.print("[bold red]Nasabah dengan NIK tersebut tidak ditemukan.[/]")
        return

    console.print("[dim]Tekan Enter untuk mempertahankan nilai lama.[/]")
    nama = Prompt.ask("Nama lengkap", default=str(n["nama_lengkap"])).strip()
    no_hp = Prompt.ask("No. HP", default=str(n["no_hp"])).strip()
    alamat = Prompt.ask("Alamat", default=str(n["alamat"])).strip()
    if not (nama and no_hp and alamat):
        console.print("[bold red]Data tidak boleh kosong.[/]")
        return

    cs_db.ubah_nasabah(n["id_nasabah"], nama, no_hp, alamat)
    catat(user, f"Mengubah data nasabah ID {n['id_nasabah']}")
    console.print("[bold green]Data nasabah berhasil diperbarui.[/]")


@aman
def nonaktifkan_nasabah(user):
    nik = Prompt.ask("NIK nasabah yang akan dinonaktifkan").strip()
    if not nik:
        console.print("[bold red]NIK wajib diisi.[/]")
        return
    n = cari_nasabah_nik(nik)
    if n is None:
        console.print("[bold red]Nasabah dengan NIK tersebut tidak ditemukan.[/]")
        return
    if n["status"] == "nonaktif":
        console.print("[yellow]Nasabah ini sudah nonaktif.[/]")
        return

    if Confirm.ask(f"Yakin ingin [bold]menonaktifkan[/] {s(n['nama_lengkap'])} (NIK {s(nik)})?"):
        cs_db.nonaktifkan_nasabah(n["id_nasabah"])
        catat(user, f"Menonaktifkan nasabah ID {n['id_nasabah']}")
        console.print("[bold green]Nasabah berhasil dinonaktifkan.[/]")
    else:
        console.print("[dim]Dibatalkan.[/]")


def menu_kelola_nasabah(user):
    jalankan_submenu("Kelola Data Nasabah (Admin)", [
        ("Input Data Nasabah", lambda: input_data_nasabah(user), ""),
        ("Tampilkan Data Nasabah", tampilkan_data_nasabah, ""),
        ("Update Data Nasabah", lambda: update_data_nasabah(user), ""),
        ("Nonaktifkan Nasabah", lambda: nonaktifkan_nasabah(user), ""),
    ])


def menu_fitur_operasional_cs(user):
    jalankan_submenu("Fitur Operasional CS", [
        ("Kelola Data Nasabah", lambda: menu_kelola_nasabah(user), ""),
    ], jeda_setelah=False)


# ============================================================
# [2] KELOLA AKUN CS
# ============================================================
@aman
def buat_akun_cs(user):
    console.print(Panel.fit("[bold]Buat Akun CS[/]", border_style="cyan"))
    nama = Prompt.ask("Nama lengkap").strip()
    username = Prompt.ask("Username").strip()
    if not nama or not username:
        console.print("[bold red]Nama dan username wajib diisi.[/]")
        return
    password = input_password_baru("Password awal")
    if password is None:
        return

    id_user = admin_db.tambah_cs(username, hash_password(password), nama)
    catat(user, f"Membuat akun CS {username} (ID {id_user})")
    console.print(f"[bold green]Akun CS berhasil dibuat.[/] ID user: {id_user}")


@aman
def tampilkan_akun_cs():
    rows = admin_db.daftar_cs()
    if not rows:
        console.print("[yellow]Belum ada akun CS.[/]")
        return
    console.print(tabel_akun(rows, "Akun CS"))


@aman
def update_akun_cs(user):
    username = Prompt.ask("Username CS yang akan diupdate").strip()
    if not username:
        console.print("[bold red]Username wajib diisi.[/]")
        return
    akun = cari_username(admin_db.daftar_cs(), username)
    if akun is None:
        console.print("[bold red]Akun CS tidak ditemukan.[/]")
        return

    console.print("[dim]Tekan Enter untuk mempertahankan nilai lama.[/]")
    nama = Prompt.ask("Nama lengkap", default=str(akun["nama_lengkap"])).strip()
    status = Prompt.ask("Status", choices=["aktif", "nonaktif"], default=akun["status"])
    if not nama:
        console.print("[bold red]Nama tidak boleh kosong.[/]")
        return

    admin_db.ubah_cs(akun["id_user"], nama, status)
    catat(user, f"Mengubah akun CS ID {akun['id_user']}")
    console.print("[bold green]Akun CS berhasil diperbarui.[/]")


@aman
def nonaktifkan_akun_cs(user):
    username = Prompt.ask("Username CS yang akan dinonaktifkan").strip()
    if not username:
        console.print("[bold red]Username wajib diisi.[/]")
        return
    akun = cari_username(admin_db.daftar_cs(), username)
    if akun is None:
        console.print("[bold red]Akun CS tidak ditemukan.[/]")
        return
    if akun["status"] == "nonaktif":
        console.print("[yellow]Akun CS ini sudah nonaktif.[/]")
        return

    if Confirm.ask(f"Yakin ingin [bold]menonaktifkan[/] akun CS {s(akun['username'])}?"):
        admin_db.nonaktifkan_cs(akun["id_user"])
        catat(user, f"Menonaktifkan akun CS ID {akun['id_user']}")
        console.print("[bold green]Akun CS berhasil dinonaktifkan.[/]")
    else:
        console.print("[dim]Dibatalkan.[/]")


def menu_kelola_akun_cs(user):
    jalankan_submenu("Kelola Akun CS", [
        ("Buat Akun CS", lambda: buat_akun_cs(user), ""),
        ("Tampilkan Akun CS", tampilkan_akun_cs, ""),
        ("Update Akun CS", lambda: update_akun_cs(user), ""),
        ("Nonaktifkan Akun CS", lambda: nonaktifkan_akun_cs(user), ""),
    ])


# ============================================================
# [3] LAPORAN GLOBAL
# ============================================================
@aman
def total_saldo_seluruh_rekening():
    d = admin_db.laporan_total_saldo()
    t = Table(title="Total Saldo Seluruh Rekening", show_header=False)
    t.add_column(style="dim")
    t.add_column(justify="right")
    t.add_row("Jumlah rekening", s(d["jumlah_rekening"]))
    t.add_row("Total saldo", f"[bold]{rp(d['total_saldo'])}[/]")
    console.print(t)


@aman
def total_transaksi_per_jenis():
    rows = admin_db.laporan_transaksi_per_jenis()
    if not rows:
        console.print("[yellow]Belum ada transaksi.[/]")
        return
    t = Table(title="Total Transaksi Per Jenis", header_style="bold red")
    t.add_column("Jenis")
    t.add_column("Jumlah Transaksi", justify="right")
    t.add_column("Total Nominal", justify="right")
    for r in rows:
        t.add_row(s(r["jenis"]), s(r["jumlah_transaksi"]), rp(r["total_nominal"]))
    console.print(t)


@aman
def total_per_nasabah():
    teks = Prompt.ask(
        "Saldo minimum per nasabah (Rp, kosong = semua)", default=""
    ).strip().replace(".", "").replace(",", "")
    if teks and not teks.isdigit():
        console.print("[bold red]Saldo minimum harus berupa angka.[/]")
        return
    min_saldo = int(teks) if teks else 0

    rows = admin_db.laporan_saldo_per_nasabah(min_saldo)
    if not rows:
        if min_saldo:
            console.print(f"[yellow]Tidak ada nasabah dengan total saldo minimal {rp(min_saldo)}.[/]")
        else:
            console.print("[yellow]Belum ada data nasabah.[/]")
        return
    judul = "Total Saldo Per Nasabah"
    if min_saldo:
        judul += f" (minimal {rp(min_saldo)})"
    t = Table(title=judul, header_style="bold red")
    t.add_column("ID")
    t.add_column("Nama")
    t.add_column("Jumlah Rekening", justify="right")
    t.add_column("Total Saldo", justify="right")
    t.add_column("Rata-rata Saldo", justify="right")
    for r in rows:
        t.add_row(
            s(r["id_nasabah"]), s(r["nama_lengkap"]), s(r["jumlah_rekening"]),
            rp(r["total_saldo"]), rp(r["rata_rata_saldo"]),
        )
    console.print(t)


def menu_laporan_global():
    jalankan_submenu("Laporan Global", [
        ("Total Saldo Seluruh Rekening", total_saldo_seluruh_rekening, ""),
        ("Total Transaksi Per Jenis", total_transaksi_per_jenis, ""),
        ("Total Per Nasabah", total_per_nasabah, ""),
    ])


# ============================================================
# [4] RESET PASSWORD
# ============================================================
@aman
def reset_password(user):
    console.print(Panel.fit("[bold]Reset Password[/]", border_style="cyan"))
    rows = admin_db.daftar_semua_user()
    console.print(tabel_akun(rows, "Daftar Akun", dengan_role=True))

    username = Prompt.ask("Username akun yang di-reset").strip()
    if not username:
        console.print("[bold red]Username wajib diisi.[/]")
        return
    akun = cari_username(rows, username)
    if akun is None:
        console.print("[bold red]Akun tidak ditemukan.[/]")
        return

    password = input_password_baru("Password baru")
    if password is None:
        return
    if Confirm.ask(f"Reset password akun {s(akun['username'])} ({s(akun['role'])})?"):
        admin_db.reset_password(akun["id_user"], hash_password(password))
        catat(user, f"Reset password akun {akun['username']} (ID {akun['id_user']})")
        console.print("[bold green]Password berhasil direset.[/]")
    else:
        console.print("[dim]Dibatalkan.[/]")


# ============================================================
# [5] LIHAT LOG AKTIVITAS
# ============================================================
@aman
def lihat_log_aktivitas():
    teks = Prompt.ask("Jumlah log yang ditampilkan", default="50").strip()
    if not teks.isdigit() or int(teks) <= 0:
        console.print("[bold red]Jumlah harus angka lebih dari 0.[/]")
        return
    batas = min(int(teks), 500)

    rows = admin_db.ambil_log_aktivitas(batas)
    if not rows:
        console.print("[yellow]Belum ada log aktivitas.[/]")
        return
    t = Table(title=f"Log Aktivitas ({len(rows)} terbaru)", header_style="bold red")
    t.add_column("Waktu")
    t.add_column("Username")
    t.add_column("Role")
    t.add_column("Aktivitas")
    for r in rows:
        t.add_row(s(r["waktu"]), s(r["username"]), s(r["role"]), s(r["aktivitas"]))
    console.print(t)


# ============================================================
# MENU UTAMA ADMIN
# ============================================================
def halaman_admin(user):
    """Menu ADMIN. Mengembalikan "logout" ke main.py."""
    opsi = [
        ("Fitur Operasional CS", lambda: menu_fitur_operasional_cs(user), ""),
        ("Kelola Akun CS", lambda: menu_kelola_akun_cs(user), ""),
        ("Laporan Global", menu_laporan_global, ""),
        ("Reset Password", lambda: (reset_password(user), jeda()), ""),
        ("Lihat Log Aktivitas", lambda: (lihat_log_aktivitas(), jeda()), ""),
    ]
    pilihan_valid = [str(i) for i in range(len(opsi) + 1)]
    sapaan = f"Halo, [bold red]{escape(user['nama_lengkap'])}[/] (ADMIN)"

    while True:
        tampilkan_menu("Menu ADMIN", opsi, nol="Logout", sapaan=sapaan)
        pilihan = Prompt.ask("Pilih menu", choices=pilihan_valid)
        if pilihan == "0":
            return "logout"
        opsi[int(pilihan) - 1][1]()