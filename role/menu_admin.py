from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()


# ============================================================
# HELPER TAMPILAN
# ============================================================
def jeda():
    Prompt.ask("[dim]Tekan Enter untuk kembali[/]", default="")


def belum_terhubung(aksi):
    """Penanda untuk bagian yang nanti diisi query database."""
    console.print(f"[yellow]TODO:[/] {aksi} belum terhubung ke database.")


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


# ============================================================
# [1] FITUR OPERASIONAL CS
# ============================================================
def input_data_nasabah():
    console.print(Panel.fit("[bold]Input Data Nasabah[/]", border_style="red"))
    # Sesuaikan nama field dengan kolom tabel nasabah Anda.
    data = {
        "nama_lengkap": Prompt.ask("Nama lengkap").strip(),
        "nik": Prompt.ask("NIK (16 digit)").strip(),
        "alamat": Prompt.ask("Alamat").strip(),
        "no_hp": Prompt.ask("No. HP").strip(),
    }
    if not all(data.values()):
        console.print("[bold red]Semua data wajib diisi.[/]")
        return
    if not (data["nik"].isdigit() and len(data["nik"]) == 16):
        console.print("[bold red]NIK harus 16 digit angka.[/]")
        return
    belum_terhubung("Simpan data nasabah")


def tampilkan_data_nasabah():
    belum_terhubung("Tampilkan data nasabah (tabel Rich)")


def update_data_nasabah():
    nik = Prompt.ask("NIK nasabah yang akan diupdate").strip()
    if not nik:
        console.print("[bold red]NIK wajib diisi.[/]")
        return
    belum_terhubung(f"Cari & update nasabah NIK {escape(nik)}")


def hapus_atau_nonaktifkan_nasabah():
    nik = Prompt.ask("NIK nasabah").strip()
    if not nik:
        console.print("[bold red]NIK wajib diisi.[/]")
        return
    aksi = Prompt.ask("Aksi", choices=["nonaktifkan", "hapus"], default="nonaktifkan")
    if Confirm.ask(f"Yakin ingin [bold]{aksi}[/] nasabah NIK {escape(nik)}?"):
        belum_terhubung(f"{aksi.capitalize()} nasabah")
    else:
        console.print("[dim]Dibatalkan.[/]")


def menu_kelola_nasabah():
    jalankan_submenu("Kelola Data Nasabah (Admin)", [
        ("Input Data Nasabah", input_data_nasabah, ""),
        ("Tampilkan Data Nasabah", tampilkan_data_nasabah, ""),
        ("Update Data Nasabah", update_data_nasabah, ""),
        ("Hapus atau Nonaktifkan", hapus_atau_nonaktifkan_nasabah, ""),
    ])


def menu_fitur_operasional_cs():
    jalankan_submenu("Fitur Operasional CS", [
        ("Kelola Data Nasabah", menu_kelola_nasabah, ""),
    ], jeda_setelah=False)


# ============================================================
# [2] KELOLA AKUN CS
# ============================================================
def buat_akun_cs():
    console.print(Panel.fit("[bold]Buat Akun CS[/]", border_style="cyan"))
    nama = Prompt.ask("Nama lengkap").strip()
    username = Prompt.ask("Username").strip()
    if not nama or not username:
        console.print("[bold red]Nama dan username wajib diisi.[/]")
        return
    password = input_password_baru("Password awal")
    if password is None:
        return
    belum_terhubung(f"Simpan akun CS {escape(username)}")


def tampilkan_akun_cs():
    belum_terhubung("Tampilkan akun CS (tabel Rich)")


def update_akun_cs():
    username = Prompt.ask("Username CS yang akan diupdate").strip()
    if not username:
        console.print("[bold red]Username wajib diisi.[/]")
        return
    nama = Prompt.ask("Nama lengkap baru").strip()
    if not nama:
        console.print("[bold red]Nama tidak boleh kosong.[/]")
        return
    belum_terhubung(f"Update akun CS {escape(username)}")


def hapus_atau_nonaktifkan_cs():
    username = Prompt.ask("Username CS").strip()
    if not username:
        console.print("[bold red]Username wajib diisi.[/]")
        return
    aksi = Prompt.ask("Aksi", choices=["nonaktifkan", "hapus"], default="nonaktifkan")
    if Confirm.ask(f"Yakin ingin [bold]{aksi}[/] akun CS {escape(username)}?"):
        belum_terhubung(f"{aksi.capitalize()} akun CS")
    else:
        console.print("[dim]Dibatalkan.[/]")


def menu_kelola_akun_cs():
    jalankan_submenu("Kelola Akun CS", [
        ("Buat Akun CS", buat_akun_cs, ""),
        ("Tampilkan Akun CS", tampilkan_akun_cs, ""),
        ("Update Akun CS", update_akun_cs, ""),
        ("Hapus atau Nonaktifkan Akun CS", hapus_atau_nonaktifkan_cs, ""),
    ])


# ============================================================
# [3] LAPORAN GLOBAL
# ============================================================
def total_saldo_seluruh_rekening():
    belum_terhubung("Total saldo seluruh rekening (tabel Rich)")


def total_transaksi_per_jenis():
    belum_terhubung("Total transaksi per jenis (tabel Rich)")


def total_per_nasabah():
    belum_terhubung("Total per nasabah (tabel Rich)")


def menu_laporan_global():
    jalankan_submenu("Laporan Global", [
        ("Total Saldo Seluruh Rekening", total_saldo_seluruh_rekening, ""),
        ("Total Transaksi Per Jenis", total_transaksi_per_jenis, ""),
        ("Total Per Nasabah", total_per_nasabah, ""),
    ])


# ============================================================
# [4] RESET PASSWORD
# ============================================================
def reset_password():
    console.print(Panel.fit("[bold]Reset Password[/]", border_style="cyan"))
    username = Prompt.ask("Username akun yang di-reset").strip()
    if not username:
        console.print("[bold red]Username wajib diisi.[/]")
        return
    password = input_password_baru("Password baru")
    if password is None:
        return
    if Confirm.ask(f"Reset password akun {escape(username)}?"):
        belum_terhubung("Reset password")
    else:
        console.print("[dim]Dibatalkan.[/]")


# ============================================================
# [5] LIHAT LOG AKTIVITAS
# ============================================================
def lihat_log_aktivitas():
    belum_terhubung("Ambil dan tampilkan log aktivitas (tabel Rich)")


# ============================================================
# MENU UTAMA ADMIN
# ============================================================
def halaman_admin(user):
    """Menu ADMIN. Mengembalikan "logout" ke main.py."""
    opsi = [
        ("Fitur Operasional CS", menu_fitur_operasional_cs, ""),
        ("Kelola Akun CS", menu_kelola_akun_cs, ""),
        ("Laporan Global", menu_laporan_global, ""),
        ("Reset Password", lambda: (reset_password(), jeda()), ""),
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