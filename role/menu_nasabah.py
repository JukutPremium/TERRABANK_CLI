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


def rp(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def catat(user, aktivitas):
    try:
        catat_log(user["id_user"], aktivitas)
    except Exception as e:
        console.print(f"[dim]Gagal mencatat log: {escape(str(e))}[/]")


def status_teks(status):
    warna = {
        "aktif": "green", "disetujui": "green",
        "menunggu": "yellow",
        "diblokir": "red", "ditolak": "red", "nonaktif": "red",
    }.get(str(status), "white")
    return f"[{warna}]{escape(str(status))}[/]"


def tampilkan_menu(judul, opsi, warna=WARNA, nol="Kembali", sapaan=""):
    baris = []
    for i, (label, _, tag) in enumerate(opsi, start=1):
        tambahan = f" [dim]#{tag}[/]" if tag else ""
        baris.append(f"\\[{i}] {label}{tambahan}")
    baris.append(f"\\[0] {nol}")
    isi = (sapaan + "\n\n" if sapaan else "") + "\n".join(baris)
    console.clear()
    console.print(Panel.fit(isi, title=f"[bold]{judul}[/]", border_style=warna))


def jalankan_submenu(judul, opsi, nol="Kembali", sapaan="", jeda_setelah=True):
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
    teks = Prompt.ask(label).strip().replace(".", "").replace(",", "")
    if not teks.isdigit() or int(teks) <= 0:
        console.print("[bold red]Nominal harus angka lebih dari 0.[/]")
        return None
    return int(teks)


# ============================================================
# [1] CEK SALDO
# ============================================================
def cek_saldo(user, rekening):
    try:
        data = nasabah_db.cek_saldo(rekening["no_rekening"], user["id_user"])
    except mysql.connector.Error as e:
        console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
        return
    if data is None:
        console.print("[bold red]Rekening tidak ditemukan atau bukan milik Anda.[/]")
        return
    console.print(Panel(
        f"No. rekening : {escape(str(data['no_rekening']))}\n"
        f"Jenis        : {escape(str(data['jenis']).capitalize())}\n"
        f"Status       : {status_teks(data['status'])}\n"
        f"Saldo        : [bold]{rp(data['saldo'])}[/]",
        title="Saldo Anda", border_style=WARNA,
    ))


# ============================================================
# [2] TRANSFER DANA
# ============================================================
def tampilkan_hasil_transfer(rekening, tujuan, nama_tujuan, nominal, sisa_saldo=None):
    tabel = Table(show_header=False, box=None)
    tabel.add_column(style="dim")
    tabel.add_column()
    tabel.add_row("Rekening asal", escape(rekening["no_rekening"]))
    tabel.add_row("Rekening tujuan", escape(tujuan))
    tabel.add_row("Nama penerima", escape(nama_tujuan))
    tabel.add_row("Nominal", f"[bold]{rp(nominal)}[/]")
    if sisa_saldo is not None:
        tabel.add_row("Sisa saldo", rp(sisa_saldo))
    tabel.add_row("Waktu", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    console.print(Panel(tabel, title="Transfer Berhasil", border_style="green"))


def cari_rekening_tujuan(no_rek):
    for r in cs_db.cari_rekening(no_rek):
        if str(r["no_rekening"]) == no_rek:
            return r
    return None


def transfer_dana(user, rekening):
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

    try:
        penerima = cari_rekening_tujuan(tujuan)
    except mysql.connector.Error as e:
        console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
        return
    if penerima is None:
        console.print("[bold red]Transfer gagal:[/] rekening tujuan tidak ditemukan.")
        return
    if penerima["status"] != "aktif":
        console.print("[bold red]Transfer gagal:[/] rekening tujuan sedang diblokir.")
        return
    nama_tujuan = str(penerima["nama_lengkap"])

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
        cs_db.transfer_dana(rekening["no_rekening"], tujuan, nominal)
    except ValueError as e:
        console.print(f"[bold red]Transfer gagal:[/] {escape(str(e))}")
        return
    except mysql.connector.Error as e:
        console.print(f"[bold red]Transfer gagal:[/] kesalahan database ({escape(str(e))})")
        return

    catat(user, f"Transfer {rp(nominal)} dari {rekening['no_rekening']} ke {tujuan}")

    sisa_saldo = None
    try:
        data = nasabah_db.cek_saldo(rekening["no_rekening"], user["id_user"])
        if data is not None:
            sisa_saldo = data["saldo"]
    except mysql.connector.Error:
        pass

    tampilkan_hasil_transfer(rekening, tujuan, nama_tujuan, nominal, sisa_saldo)


# ============================================================
# [3] LIHAT MUTASI
# ============================================================
BATAS_MUTASI = 50


def lihat_mutasi(rekening):
    console.print(Panel.fit(
        f"[bold]Riwayat Transaksi[/] - {escape(rekening['no_rekening'])}",
        border_style=WARNA,
    ))
    try:
        rows = cs_db.mutasi_rekening(rekening["no_rekening"])
    except mysql.connector.Error as e:
        console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
        return
    if not rows:
        console.print("[yellow]Belum ada mutasi pada rekening ini.[/]")
        return

    t = Table(header_style=f"bold {WARNA}")
    t.add_column("Waktu")
    t.add_column("Jenis")
    t.add_column("Jumlah", justify="right")
    t.add_column("Rek. Lawan")
    t.add_column("Keterangan")
    for m in rows[:BATAS_MUTASI]:
        jenis = str(m["jenis"])
        keluar = "keluar" in jenis or "tarik" in jenis
        warna, tanda = ("red", "-") if keluar else ("green", "+")
        t.add_row(
            escape(str(m["waktu"])), escape(jenis),
            f"[{warna}]{tanda}{rp(m['jumlah'])}[/]",
            escape(str(m["rekening_lawan"] or "-")),
            escape(str(m["keterangan"] or "-")),
        )
    console.print(t)
    if len(rows) > BATAS_MUTASI:
        console.print(f"[dim]Menampilkan {BATAS_MUTASI} dari {len(rows)} transaksi terbaru.[/]")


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
# [5] STATUS PENGADUAN
# ============================================================
def lihat_status_pengaduan(user, rekening):
    console.print(Panel.fit(
        f"[bold]Status Pengaduan[/] - {escape(rekening['no_rekening'])}",
        border_style=WARNA,
    ))
    try:
        semua = nasabah_db.daftar_pengaduan_saya(user["id_user"])
    except mysql.connector.Error as e:
        console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
        return

    rows = [r for r in semua if str(r["no_rekening"]) == rekening["no_rekening"]]
    if not rows:
        console.print("[yellow]Belum ada pengaduan untuk rekening ini.[/]")
        return

    t = Table(header_style=f"bold {WARNA}")
    for kolom in ("ID", "Diajukan", "Alasan", "Status", "Tanggapan"):
        t.add_column(kolom)
    for r in rows:
        if r["tanggapan"]:
            tanggapan = escape(str(r["tanggapan"]))
            oleh = escape(str(r["petugas"] or "-"))
            tanggapan += f"\n[dim]oleh {oleh}, {escape(str(r['waktu_tanggapan']))}[/]"
        else:
            tanggapan = "[dim]-[/]"
        t.add_row(
            f"#{r['id_pengaduan']}", escape(str(r["waktu_ajuan"])),
            escape(str(r["alasan"])), status_teks(r["status"]), tanggapan,
        )
    console.print(t)


# ============================================================
# MENU REKENING (setelah memilih Tabungan / Giro)
# ============================================================
def ambil_rekening(user, jenis):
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
            ("Cek Saldo", lambda: cek_saldo(user, rekening), ""),
            ("Transfer Dana", lambda: transfer_dana(user, rekening), ""),
            ("Lihat Mutasi", lambda: lihat_mutasi(rekening), ""),
            ("Pengaduan", lambda: kirim_pengaduan(user, rekening), ""),
            ("Status Pengaduan", lambda: lihat_status_pengaduan(user, rekening), ""),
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