import functools
from datetime import datetime

import mysql.connector
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

from database import cs_db, nasabah_db
from database.koneksi import catat_log

console = Console()

WARNA = "cyan"


# ============================================================
# HELPER TAMPILAN
# ============================================================
def jeda():
    Prompt.ask("[dim]Tekan Enter untuk kembali ke menu[/]", default="")


def s(nilai):
    """Ubah nilai apa pun jadi teks aman untuk markup Rich."""
    return escape("" if nilai is None else str(nilai))


def aman(fungsi):
    """Tangkap error database/validasi supaya program tidak keluar sendiri."""
    @functools.wraps(fungsi)
    def bungkus(*args, **kwargs):
        try:
            return fungsi(*args, **kwargs)
        except ValueError as e:
            console.print(f"[bold red]{escape(str(e))}[/]")
        except mysql.connector.Error as e:
            console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
    return bungkus


def rp(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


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
@aman
def cek_saldo(user, no_rekening):
    r = nasabah_db.cek_saldo(no_rekening, user["id_user"])
    if r is None:
        console.print("[bold red]Rekening tidak ditemukan.[/]")
        return
    console.print(Panel(
        f"No. rekening : {s(r['no_rekening'])}\n"
        f"Jenis        : {s(r['jenis']).capitalize()}\n"
        f"Status       : {s(r['status'])}\n"
        f"Saldo        : [bold]{rp(r['saldo'])}[/]",
        title="Saldo Anda", border_style=WARNA,
    ))


# ============================================================
# [2] TRANSFER DANA
# ============================================================
def cari_penerima(no_rekening):
    """cari_rekening() juga mencocokkan NIK, jadi ambil yang nomornya persis."""
    for r in cs_db.cari_rekening(no_rekening):
        if str(r["no_rekening"]) == no_rekening:
            return r
    return None


def tabel_transfer(asal, tujuan, nama_tujuan, nominal):
    tabel = Table(show_header=False, box=None)
    tabel.add_column(style="dim")
    tabel.add_column()
    tabel.add_row("Rekening asal", s(asal))
    tabel.add_row("Rekening tujuan", s(tujuan))
    tabel.add_row("Nama penerima", s(nama_tujuan))
    tabel.add_row("Nominal", f"[bold]{rp(nominal)}[/]")
    return tabel


@aman
def transfer_dana(user, no_rekening):
    console.print(Panel.fit("[bold]Transfer Dana[/]", border_style=WARNA))
    tujuan = Prompt.ask("Rekening tujuan").strip()
    if not tujuan:
        console.print("[bold red]Rekening tujuan wajib diisi.[/]")
        return
    if tujuan == no_rekening:
        console.print("[bold red]Rekening tujuan tidak boleh sama dengan rekening Anda.[/]")
        return
    penerima = cari_penerima(tujuan)
    if penerima is None:
        console.print("[bold red]Rekening tujuan tidak ditemukan.[/]")
        return

    nominal = input_nominal("Nominal transfer (Rp)")
    if nominal is None:
        return
    keterangan = Prompt.ask("Keterangan (opsional)", default="").strip()

    nama = penerima["nama_lengkap"]
    console.print(Panel(
        tabel_transfer(no_rekening, tujuan, nama, nominal),
        title="Konfirmasi Transfer", border_style="yellow",
    ))
    if not Confirm.ask("Proses transfer?"):
        console.print("[dim]Transfer dibatalkan.[/]")
        return

    if nasabah_db.cek_saldo(no_rekening, user["id_user"]) is None:
        console.print("[bold red]Rekening asal bukan milik Anda.[/]")
        return

    cs_db.transfer_dana(no_rekening, tujuan, nominal, keterangan)

    tabel = tabel_transfer(no_rekening, tujuan, nama, nominal)
    tabel.add_row("Waktu", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    console.print(Panel(tabel, title="Transfer Berhasil", border_style="green"))
    try:
        catat_log(user["id_user"], f"Transfer {rp(nominal)} dari {no_rekening} ke {tujuan}")
    except Exception as e:
        console.print(f"[dim]Gagal mencatat log: {escape(str(e))}[/]")


# ============================================================
# [3] LIHAT MUTASI
# ============================================================
@aman
def lihat_mutasi(user, no_rekening):
    if nasabah_db.cek_saldo(no_rekening, user["id_user"]) is None:
        console.print("[bold red]Rekening tidak ditemukan.[/]")
        return
    rows = cs_db.mutasi_rekening(no_rekening)
    if not rows:
        console.print("[yellow]Belum ada mutasi.[/]")
        return
    t = Table(title=f"Mutasi Rekening {s(no_rekening)}", header_style=f"bold {WARNA}")
    for kolom in ("Waktu", "Jenis", "Jumlah", "Rek. Lawan", "Keterangan"):
        t.add_column(kolom)
    t.columns[2].justify = "right"
    for m in rows:
        t.add_row(
            s(m["waktu"]), s(m["jenis"]), rp(m["jumlah"]),
            s(m["rekening_lawan"]), s(m["keterangan"]),
        )
    console.print(t)


# ============================================================
# [4] PENGADUAN
# ============================================================
def simpan_pengaduan(user, no_rekening, isi):
    """TODO: simpan pengaduan ke database di sini.

    Raise Exception bila gagal menyimpan."""
    raise NotImplementedError


def kirim_pengaduan(user, no_rekening):
    console.print(Panel.fit("[bold]Pengaduan[/]", border_style=WARNA))
    isi = Prompt.ask("Isi pengaduan (kosong = batal)", default="").strip()
    if not isi:
        console.print("[dim]Dibatalkan.[/]")
        return
    if not Confirm.ask("Kirim pengaduan ini?"):
        console.print("[dim]Dibatalkan.[/]")
        return

    try:
        simpan_pengaduan(user, no_rekening, isi)
    except NotImplementedError:
        console.print("[yellow]TODO:[/] Simpan pengaduan belum terhubung ke database.")
        return
    except Exception as e:
        console.print(f"[bold red]Pengaduan gagal terkirim:[/] {escape(str(e))}")
        return
    console.print("[bold green]Pengaduan berhasil terkirim.[/]")


# ============================================================
# MENU REKENING (setelah memilih Tabungan / Giro)
# ============================================================
@aman
def menu_rekening(user, jenis):
    milik = [r for r in nasabah_db.daftar_rekening_saya(user["id_user"]) if r["jenis"] == jenis]
    if not milik:
        console.print(f"[yellow]Anda belum memiliki rekening {jenis}.[/]")
        jeda()
        return

    no_rek = str(milik[0]["no_rekening"])
    if len(milik) > 1:
        for r in milik:
            console.print(f"{s(r['no_rekening'])} ({s(r['status'])})")
        aktif = next((r for r in milik if r["status"] == "aktif"), milik[0])
        no_rek = Prompt.ask(
            "Pilih nomor rekening",
            choices=[str(r["no_rekening"]) for r in milik],
            default=str(aktif["no_rekening"]),
        )

    jalankan_submenu(
        f"Rekening {jenis.capitalize()}",
        [
            ("Cek Saldo", lambda: cek_saldo(user, no_rek), ""),
            ("Transfer Dana", lambda: transfer_dana(user, no_rek), ""),
            ("Lihat Mutasi", lambda: lihat_mutasi(user, no_rek), ""),
            ("Pengaduan", lambda: kirim_pengaduan(user, no_rek), ""),
        ],
        nol="Keluar",
        sapaan=f"No. rekening: [bold]{s(no_rek)}[/]",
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