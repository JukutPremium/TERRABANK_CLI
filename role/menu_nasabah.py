from datetime import datetime

import mysql.connector
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

from database import nasabah_db
from database.koneksi import catat_log

console = Console()

WARNA = "cyan"


# ============================================================
# HELPER TAMPILAN
# ============================================================
def jeda():
    Prompt.ask("[dim]Tekan Enter untuk kembali ke menu[/]", default="")


def belum_terhubung(aksi):
    """Penanda untuk bagian yang nanti diisi query database."""
    console.print(f"[yellow]TODO:[/] {aksi} belum terhubung ke database.")


def rp(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def catat(user, aktivitas):
    """Tulis ke log_aktivitas; kegagalan log tidak boleh menggagalkan aksi utama."""
    try:
        catat_log(user["id_user"], aktivitas)
    except Exception as e:
        console.print(f"[dim]Gagal mencatat log: {escape(str(e))}[/]")


def tampilkan_menu(judul, opsi, warna=WARNA, nol="Kembali", sapaan=""):
    """Cetak panel menu. `opsi` = list of (label, fungsi, tag_opsional)."""
    baris = []
    for i, (label, _, tag) in enumerate(opsi, start=1):
        tambahan = f" [dim]#{tag}[/]" if tag else ""
        baris.append(f"\\[{i}] {label}{tambahan}")
    baris.append(f"\\[0] {nol}")
    isi = (sapaan + "\n\n" if sapaan else "") + "\n".join(baris)
    console.clear()
    console.print(Panel.fit(isi, title=f"[bold]{judul}[/]", border_style=warna))


def jalankan_submenu(judul, opsi, nol="Kembali", sapaan="", jeda_setelah=True):
    """Loop menu generik. Berhenti saat pengguna memilih 0.

    jeda_setelah=False dipakai bila isi opsi sendiri adalah menu lain."""
    pilihan_valid = [str(i) for i in range(len(opsi) + 1)]
    while True:
        tampilkan_menu(judul, opsi, nol=nol, sapaan=sapaan)
        pilihan = Prompt.ask("Pilih menu", choices=pilihan_valid)
        if pilihan == "0":
            return
        _, fungsi, _ = opsi[int(pilihan) - 1]
        console.print()
        fungsi()
        if jeda_setelah:
            jeda()


def input_nominal(label):
    """Minta nominal angka > 0. Mengembalikan int atau None bila tidak valid."""
    teks = Prompt.ask(label).strip().replace(".", "").replace(",", "")
    if not teks.isdigit() or int(teks) <= 0:
        console.print("[bold red]Nominal harus angka lebih dari 0.[/]")
        return None
    return int(teks)


# ============================================================
# [1] CEK SALDO
# ============================================================
def cek_saldo(rekening):
    belum_terhubung("Ambil saldo dari database")
    console.print(Panel(
        f"No. rekening : {escape(rekening['no_rekening'])}\n"
        f"Jenis        : {rekening['jenis'].capitalize()}\n"
        f"Saldo        : [bold]{'(belum terhubung DB)'}[/]",
        title="Saldo Anda", border_style=WARNA,
    ))


# ============================================================
# [2] TRANSFER DANA
# ============================================================
def proses_transfer(rekening, tujuan, nominal):
    """TODO: panggil fungsi transfer di database di sini.

    Bila gagal (saldo kurang, rekening diblokir, dsb.) raise ValueError dengan
    pesan yang akan ditampilkan ke nasabah."""
    raise NotImplementedError


def tampilkan_hasil_transfer(rekening, tujuan, nama_tujuan, nominal):
    tabel = Table(show_header=False, box=None)
    tabel.add_column(style="dim")
    tabel.add_column()
    tabel.add_row("Rekening asal", escape(rekening["no_rekening"]))
    tabel.add_row("Rekening tujuan", escape(tujuan))
    tabel.add_row("Nama penerima", escape(nama_tujuan))
    tabel.add_row("Nominal", f"[bold]{rp(nominal)}[/]")
    tabel.add_row("Waktu", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    console.print(Panel(tabel, title="Transfer Berhasil", border_style="green"))


def transfer_dana(rekening):
    console.print(Panel.fit("[bold]Transfer Dana[/]", border_style=WARNA))
    tujuan = Prompt.ask("Rekening tujuan").strip()
    if not tujuan:
        console.print("[bold red]Rekening tujuan wajib diisi.[/]")
        return
    if tujuan == rekening["no_rekening"]:
        console.print("[bold red]Rekening tujuan tidak boleh sama dengan rekening Anda.[/]")
        return

    nominal = input_nominal("Nominal transfer (Rp)")
    if nominal is None:
        return

    nama_tujuan = "(belum terhubung DB)"

    tabel = Table(show_header=False, box=None)
    tabel.add_column(style="dim")
    tabel.add_column()
    tabel.add_row("Rekening asal", escape(rekening["no_rekening"]))
    tabel.add_row("Rekening tujuan", escape(tujuan))
    tabel.add_row("Nama penerima", escape(nama_tujuan))
    tabel.add_row("Nominal", f"[bold]{rp(nominal)}[/]")
    console.print(Panel(tabel, title="Konfirmasi Transfer", border_style="yellow"))

    if not Confirm.ask("Proses transfer?"):
        console.print("[dim]Transfer dibatalkan.[/]")
        return

    try:
        proses_transfer(rekening, tujuan, nominal)
    except NotImplementedError:
        belum_terhubung("Proses transfer (gunakan transaksi DB: commit/rollback)")
        return
    except ValueError as e:
        console.print(f"[bold red]Transfer gagal:[/] {escape(str(e))}")
        return

    tampilkan_hasil_transfer(rekening, tujuan, nama_tujuan, nominal)


# ============================================================
# [3] LIHAT MUTASI
# ============================================================
def lihat_mutasi(rekening):
    console.print(Panel.fit(
        f"[bold]Riwayat Transaksi[/] - {escape(rekening['no_rekening'])}",
        border_style=WARNA,
    ))
    belum_terhubung("Tampilkan mutasi rekening (tabel Rich)")


# ============================================================
# [4] PENGADUAN
# ============================================================
def kirim_pengaduan(user, rekening):
    console.print(Panel.fit("[bold]Pengaduan[/]", border_style=WARNA))
    isi = Prompt.ask("Isi pengaduan (kosong = batal)", default="").strip()
    if not isi:
        console.print("[dim]Dibatalkan.[/]")
        return
    if not Confirm.ask("Kirim pengaduan ini?"):
        console.print("[dim]Dibatalkan.[/]")
        return

    try:
        id_pengaduan = nasabah_db.kirim_pengaduan(
            user["id_user"], rekening["no_rekening"], isi
        )
    except ValueError as e:
        console.print(f"[bold red]Pengaduan gagal terkirim:[/] {escape(str(e))}")
        return
    except mysql.connector.Error as e:
        console.print(f"[bold red]Pengaduan gagal terkirim:[/] kesalahan database ({escape(str(e))})")
        return

    catat(user, f"Mengirim pengaduan #{id_pengaduan} untuk rekening {rekening['no_rekening']}")
    console.print(
        f"[bold green]Pengaduan berhasil terkirim.[/] "
        f"Nomor pengaduan: [bold]#{id_pengaduan}[/], status: menunggu."
    )


# ============================================================
# MENU REKENING (setelah memilih Tabungan / Giro)
# ============================================================
def ambil_rekening(user, jenis):
    """Ambil rekening milik nasabah untuk jenis ini (yang aktif didahulukan)."""
    cocok = [
        r for r in nasabah_db.daftar_rekening_saya(user["id_user"])
        if str(r["jenis"]).lower() == jenis
    ]
    cocok.sort(key=lambda r: r["status"] != "aktif")
    return cocok[0] if cocok else None


def menu_rekening(user, jenis):
    try:
        data = ambil_rekening(user, jenis)
    except mysql.connector.Error as e:
        console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
        jeda()
        return
    if data is None:
        console.print(f"[yellow]Anda belum memiliki rekening {jenis}.[/]")
        jeda()
        return
    rekening = {
        "jenis": jenis,
        "no_rekening": str(data["no_rekening"]),
        "status": str(data["status"]),
    }

    jalankan_submenu(
        f"Rekening {jenis.capitalize()}",
        [
            ("Cek Saldo", lambda: cek_saldo(rekening), ""),
            ("Transfer Dana", lambda: transfer_dana(rekening), ""),
            ("Lihat Mutasi", lambda: lihat_mutasi(rekening), ""),
            ("Pengaduan", lambda: kirim_pengaduan(user, rekening), ""),
        ],
        nol="Keluar",
        sapaan=(
            f"No. rekening: [bold]{escape(rekening['no_rekening'])}[/] "
            f"({escape(rekening['status'])})"
        ),
    )


# ============================================================
# MENU UTAMA NASABAH
# ============================================================
def halaman_nasabah(user):
    """Menu NASABAH. Mengembalikan "logout" ke main.py."""
    jalankan_submenu(
        "Rekening Anda",
        [
            ("Tabungan", lambda: menu_rekening(user, "tabungan"), ""),
            ("Giro", lambda: menu_rekening(user, "giro"), ""),
        ],
        nol="Logout",
        sapaan=f"Halo, [bold {WARNA}]{escape(user['nama_lengkap'])}[/] (NASABAH)\nPilih rekening:",
        jeda_setelah=False,
    )
    return "logout"