import functools
import random
from datetime import datetime

import mysql.connector
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table

from keamanan import hash_password
from database import cs_db
from database.koneksi import catat_log


console = Console()

JENIS_REKENING = ["tabungan", "giro"]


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
            console.print(
                "[bold red]Data duplikat: username, NIK, atau nomor rekening sudah terdaftar.[/]"
            )
        except mysql.connector.Error as e:
            console.print(f"[bold red]Kesalahan database:[/] {escape(str(e))}")
    return bungkus


def catat(user, aktivitas):
    """Tulis ke log_aktivitas; kegagalan log tidak boleh menggagalkan transaksi."""
    try:
        catat_log(user["id_user"], aktivitas)
    except Exception as e:
        console.print(f"[dim]Gagal mencatat log: {escape(str(e))}[/]")


# ============================================================
# HELPER TAMPILAN
# ============================================================
def jeda():
    Prompt.ask("[dim]Tekan Enter untuk kembali[/]", default="")


def tampilkan_menu(judul, opsi, warna="green", nol="Kembali", sapaan=""):
    """Cetak panel menu. `opsi` = list of (label, fungsi, tag_opsional)."""
    baris = []
    for i, (label, _, tag) in enumerate(opsi, start=1):
        tambahan = f" [dim]#{tag}[/]" if tag else ""
        baris.append(f"\\[{i}] {label}{tambahan}")
    baris.append(f"\\[0] {nol}")
    isi = (sapaan + "\n\n" if sapaan else "") + "\n".join(baris)
    console.clear()
    console.print(Panel.fit(isi, title=f"[bold]{judul}[/]", border_style=warna))


def jalankan_submenu(judul, opsi):
    """Loop submenu generik. Berhenti saat pengguna memilih 0 (Kembali)."""
    pilihan_valid = [str(i) for i in range(len(opsi) + 1)]
    while True:
        tampilkan_menu(judul, opsi)
        pilihan = Prompt.ask("Pilih menu", choices=pilihan_valid)
        if pilihan == "0":
            return
        _, fungsi, _ = opsi[int(pilihan) - 1]
        console.print()
        fungsi()
        jeda()


def input_nominal(label):
    """Minta nominal angka > 0. Mengembalikan int atau None bila tidak valid."""
    teks = Prompt.ask(label).strip().replace(".", "").replace(",", "")
    if not teks.isdigit() or int(teks) <= 0:
        console.print("[bold red]Nominal harus angka lebih dari 0.[/]")
        return None
    return int(teks)


def cari_nasabah_nik(nik):
    """Cari satu nasabah dari daftar_nasabah() berdasarkan NIK."""
    for n in cs_db.daftar_nasabah():
        if str(n["nik"]) == nik:
            return n
    return None


def tabel_nasabah(rows):
    t = Table(title="Data Nasabah", header_style="bold cyan")
    for kolom in ("ID", "Username", "Nama", "NIK", "No. HP", "Alamat", "Status", "Tgl Daftar"):
        t.add_column(kolom)
    for n in rows:
        t.add_row(
            s(n["id_nasabah"]), s(n["username"]), s(n["nama_lengkap"]), s(n["nik"]),
            s(n["no_hp"]), s(n["alamat"]), s(n["status"]), s(n["tanggal_daftar"]),
        )
    return t


def tabel_rekening(rows):
    t = Table(title="Rekening", header_style="bold cyan")
    for kolom in ("No. Rekening", "Pemilik", "NIK", "Jenis", "Saldo", "Status", "Tgl Buka"):
        t.add_column(kolom)
    t.columns[4].justify = "right"
    for r in rows:
        t.add_row(
            s(r["no_rekening"]), s(r["nama_lengkap"]), s(r["nik"]), s(r["jenis"]),
            rp(r["saldo"]), s(r["status"]), s(r["tanggal_buka"]),
        )
    return t


def ambil_rekening(no_rek):
    """Ambil satu rekening berdasarkan nomor rekening persis (bukan NIK)."""
    for r in cs_db.cari_rekening(no_rek):
        if str(r["no_rekening"]) == no_rek:
            return r
    return None


# ============================================================
# [1] KELOLA DATA NASABAH
# ============================================================
@aman
def input_data_nasabah(user):
    console.print(Panel.fit("[bold]Input Data Nasabah[/]", border_style="cyan"))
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
    password = Prompt.ask("Password awal nasabah", password=True)
    if not password:
        console.print("[bold red]Password wajib diisi.[/]")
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
    jalankan_submenu("Kelola Data Nasabah", [
        ("Input Data Nasabah", lambda: input_data_nasabah(user), ""),
        ("Tampilkan Data Nasabah", tampilkan_data_nasabah, ""),
        ("Update Data Nasabah", lambda: update_data_nasabah(user), ""),
        ("Nonaktifkan Nasabah", lambda: nonaktifkan_nasabah(user), ""),
    ])


# ============================================================
# [2] KELOLA REKENING
# ============================================================
def buat_no_rekening():
    return "".join(random.choices("0123456789", k=10))


@aman
def buka_rekening(user):
    nik = Prompt.ask("NIK pemilik rekening").strip()
    if not nik:
        console.print("[bold red]NIK wajib diisi.[/]")
        return
    n = cari_nasabah_nik(nik)
    if n is None:
        console.print("[bold red]Nasabah dengan NIK tersebut tidak ditemukan.[/]")
        return
    if n["status"] != "aktif":
        console.print("[bold red]Nasabah nonaktif, tidak dapat membuka rekening.[/]")
        return

    jenis = Prompt.ask("Jenis rekening", choices=JENIS_REKENING, default=JENIS_REKENING[0])
    saldo_awal = input_nominal("Saldo awal (Rp)")
    if saldo_awal is None:
        return

    no_rek = buat_no_rekening()
    cs_db.buka_rekening(no_rek, n["id_nasabah"], jenis, saldo_awal, user["id_user"])
    catat(user, f"Membuka rekening {no_rek} untuk nasabah ID {n['id_nasabah']}")
    console.print(
        f"[bold green]Rekening berhasil dibuka.[/] "
        f"No. rekening: [bold]{no_rek}[/] atas nama {s(n['nama_lengkap'])}, saldo {rp(saldo_awal)}"
    )


@aman
def ubah_status(user, status_baru, kata_kerja):
    no_rek = Prompt.ask(f"Nomor rekening yang di{kata_kerja}").strip()
    if not no_rek:
        return
    if ambil_rekening(no_rek) is None:
        console.print("[bold red]Rekening tidak ditemukan.[/]")
        return
    if Confirm.ask(f"{kata_kerja.capitalize()} rekening {s(no_rek)}?"):
        cs_db.ubah_status_rekening(no_rek, status_baru)
        catat(user, f"Mengubah status rekening {no_rek} menjadi {status_baru}")
        console.print(f"[bold green]Status rekening kini: {status_baru}.[/]")
    else:
        console.print("[dim]Dibatalkan.[/]")


def menu_kelola_rekening(user):
    jalankan_submenu("Kelola Rekening", [
        ("Buka Rekening + Saldo Awal", lambda: buka_rekening(user), ""),
        ("Blokir Rekening", lambda: ubah_status(user, "diblokir", "blokir"), ""),
        ("Aktifkan Rekening", lambda: ubah_status(user, "aktif", "aktifkan"), ""),
    ])


# ============================================================
# [3] CEK REKENING NASABAH
# ============================================================
@aman
def cek_rekening():
    console.print(Panel.fit("[bold]Cek Rekening Nasabah[/]", border_style="cyan"))
    kunci = Prompt.ask("Nomor rekening atau NIK").strip()
    if not kunci:
        console.print("[bold red]Data pencarian wajib diisi.[/]")
        return

    hasil = cs_db.cari_rekening(kunci)
    if not hasil:
        console.print("[yellow]Rekening tidak ditemukan.[/]")
        return
    console.print(tabel_rekening(hasil))

    if len(hasil) == 1:
        no_rek = str(hasil[0]["no_rekening"])
    else:
        daftar = [str(r["no_rekening"]) for r in hasil]
        no_rek = Prompt.ask("Lihat mutasi rekening nomor", choices=daftar, default=daftar[0])

    mutasi = cs_db.mutasi_rekening(no_rek)
    if not mutasi:
        console.print("[yellow]Belum ada mutasi.[/]")
        return
    t = Table(title=f"Mutasi Rekening {no_rek}", header_style="bold cyan")
    for kolom in ("Waktu", "Jenis", "Jumlah", "Rek. Lawan", "Keterangan", "Petugas"):
        t.add_column(kolom)
    t.columns[2].justify = "right"
    for m in mutasi:
        t.add_row(
            s(m["waktu"]), s(m["jenis"]), rp(m["jumlah"]),
            s(m["rekening_lawan"]), s(m["keterangan"]), s(m["petugas"]),
        )
    console.print(t)


# ============================================================
# [4] TRANSFER ATAS NAMA NASABAH
# ============================================================
@aman
def transfer_atas_nama(user):
    console.print(Panel.fit("[bold]Transfer Atas Nama Nasabah[/]", border_style="cyan"))
    asal = Prompt.ask("Rekening asal").strip()
    tujuan = Prompt.ask("Rekening tujuan").strip()
    if not asal or not tujuan:
        console.print("[bold red]Rekening asal dan tujuan wajib diisi.[/]")
        return
    if asal == tujuan:
        console.print("[bold red]Rekening asal dan tujuan tidak boleh sama.[/]")
        return

    rek_asal = ambil_rekening(asal)
    rek_tujuan = ambil_rekening(tujuan)
    if rek_asal is None:
        console.print("[bold red]Rekening asal tidak ditemukan.[/]")
        return
    if rek_tujuan is None:
        console.print("[bold red]Rekening tujuan tidak ditemukan.[/]")
        return

    nominal = input_nominal("Nominal transfer (Rp)")
    if nominal is None:
        return
    keterangan = Prompt.ask("Keterangan (opsional)", default="").strip()

    console.print(Panel(
        f"Rekening asal   : {s(asal)} - {s(rek_asal['nama_lengkap'])}\n"
        f"Rekening tujuan : {s(tujuan)} - {s(rek_tujuan['nama_lengkap'])}\n"
        f"Nominal         : [bold]{rp(nominal)}[/]",
        title="Konfirmasi Transfer", border_style="yellow",
    ))
    if not Confirm.ask("Proses transfer?"):
        console.print("[dim]Transfer dibatalkan.[/]")
        return

    cs_db.transfer_dana(asal, tujuan, nominal, keterangan, user["id_user"])
    catat(user, f"Transfer {rp(nominal)} dari {asal} ke {tujuan}")
    console.print("[bold green]Transfer berhasil.[/]")


# ============================================================
# [5] LAPORAN TRANSAKSI HARIAN 
# ============================================================
@aman
def laporan_harian():
    teks = Prompt.ask("Tanggal (YYYY-MM-DD, kosong = hari ini)", default="").strip()
    tanggal = None
    if teks:
        try:
            tanggal = datetime.strptime(teks, "%Y-%m-%d").date()
        except ValueError:
            console.print("[bold red]Format tanggal harus YYYY-MM-DD.[/]")
            return

    rows = cs_db.laporan_transaksi_harian(tanggal)
    if not rows:
        console.print("[yellow]Tidak ada transaksi pada tanggal tersebut.[/]")
        return
    t = Table(title=f"Laporan Transaksi {tanggal or 'Hari Ini'}", header_style="bold cyan")
    for kolom in ("Waktu", "No. Rekening", "Pemilik", "Jenis", "Jumlah", "Rek. Lawan", "Keterangan"):
        t.add_column(kolom)
    t.columns[4].justify = "right"
    for r in rows:
        t.add_row(
            s(r["waktu"]), s(r["no_rekening"]), s(r["pemilik"]), s(r["jenis"]),
            rp(r["jumlah"]), s(r["rekening_lawan"]), s(r["keterangan"]),
        )
    console.print(t)
    console.print(f"Total transaksi: [bold]{len(rows)}[/]")


# ============================================================
# [6] TANGGAPI PENGADUAN
# ============================================================
def tabel_pengaduan(rows):
    t = Table(title="Pengaduan Menunggu Tanggapan", header_style="bold cyan")
    for kolom in ("ID", "No. Rekening", "Nasabah", "Alasan", "Waktu Ajuan"):
        t.add_column(kolom)
    for r in rows:
        t.add_row(
            s(r["id_pengaduan"]), s(r["no_rekening"]), s(r["nasabah"]),
            s(r["alasan"]), s(r["waktu_ajuan"]),
        )
    return t


@aman
def tanggapi_pengaduan(user):
    console.print(Panel.fit("[bold]Tanggapi Pengaduan[/]", border_style="cyan"))
    rows = cs_db.daftar_pengaduan("menunggu")
    if not rows:
        console.print("[yellow]Tidak ada pengaduan yang menunggu tanggapan.[/]")
        return
    console.print(tabel_pengaduan(rows))

    id_aduan = Prompt.ask("ID pengaduan yang ditanggapi (kosong = batal)", default="").strip()
    if not id_aduan:
        return
    aduan = next((r for r in rows if str(r["id_pengaduan"]) == id_aduan), None)
    if aduan is None:
        console.print("[bold red]ID tidak ada dalam daftar pengaduan yang menunggu.[/]")
        return

    console.print(Panel(
        f"Nasabah      : {s(aduan['nasabah'])}\n"
        f"No. rekening : {s(aduan['no_rekening'])}\n"
        f"Alasan       : {s(aduan['alasan'])}",
        title=f"Pengaduan #{s(aduan['id_pengaduan'])}", border_style="yellow",
    ))
    keputusan = Prompt.ask("Keputusan", choices=["disetujui", "ditolak"])
    tanggapan = Prompt.ask("Isi tanggapan").strip()
    if not tanggapan:
        console.print("[bold red]Tanggapan tidak boleh kosong.[/]")
        return
    if not Confirm.ask(f"Kirim keputusan [bold]{keputusan}[/] untuk pengaduan #{s(id_aduan)}?"):
        console.print("[dim]Dibatalkan.[/]")
        return

    diubah = cs_db.tanggapi_pengaduan(aduan["id_pengaduan"], keputusan, tanggapan, user["id_user"])
    if diubah == 0:
        console.print("[bold red]Pengaduan sudah ditanggapi atau tidak ditemukan.[/]")
        return
    catat(user, f"Menanggapi pengaduan #{aduan['id_pengaduan']} ({keputusan})")
    console.print(f"[bold green]Tanggapan terkirim.[/] Pengaduan #{s(id_aduan)} kini berstatus {keputusan}.")


# ============================================================
# MENU UTAMA CS
# ============================================================
def halaman_cs(user):
    console.rule("[bold cyan]=== CUSTOMER SERVICE ===[/]")
    """Menu. Mengembalikan "logout" ke main.py."""
    opsi = [
        ("Kelola Data Nasabah", lambda: menu_kelola_nasabah(user), ""),
        ("Kelola Rekening", lambda: menu_kelola_rekening(user), ""),
        ("Cek Rekening Nasabah", lambda: (cek_rekening(), jeda()), ""),
        ("Transfer Atas Nama Nasabah", lambda: (transfer_atas_nama(user), jeda()), ""),
        ("Laporan Transaksi Harian", lambda: (laporan_harian(), jeda()), ""),
        ("Tanggapi Pengaduan", lambda: (tanggapi_pengaduan(user), jeda()), ""),
    ]
    pilihan_valid = [str(i) for i in range(len(opsi) + 1)]
    sapaan = f"Halo, [bold green]{escape(user['nama_lengkap'])}[/] (CS)"

    while True:
        console.clear()
        console.print(
            Panel.fit(
                f"Halo, [bold green]{escape(user['nama_lengkap'])}[/] (CS)\n\n"
                "[1] Fitur Menu (segera diisi)\n"
                "[9] Logout\n"
                "[0] Keluar",
                title="[bold]Menu CS[/]",
                border_style="green",
            )
        )
        pilihan = Prompt.ask("Pilih menu", choices=["1", "9", "0"])

        if pilihan == "1":
            console.print("[yellow]Fitur menu belum diisi.[/]")
            Prompt.ask("[dim]Tekan Enter untuk kembali[/]", default="")
        elif pilihan == "9":
            return "logout"
        else:
            return "keluar"