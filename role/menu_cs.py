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


def tampilkan_menu(judul, opsi, warna="green", nol="Kembali", sapaan=""):
    """Cetak panel menu. `opsi` = list of (label, fungsi, tag_opsional)."""
    baris = []
    for i, (label, _, tag) in enumerate(opsi, start=1):
        tambahan = f" [dim]#{tag}[/]" if tag else ""
        baris.append(f"[{i}] {label}{tambahan}")
    baris.append(f"[0] {nol}")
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


# ============================================================
# [1] KELOLA DATA NASABAH
# ============================================================
def input_data_nasabah():
    console.print(Panel.fit("[bold]Input Data Nasabah[/]", border_style="cyan"))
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
    jalankan_submenu("Kelola Data Nasabah", [
        ("Input Data Nasabah", input_data_nasabah, ""),
        ("Tampilkan Data Nasabah", tampilkan_data_nasabah, ""),
        ("Update Data Nasabah", update_data_nasabah, ""),
        ("Hapus atau Nonaktifkan", hapus_atau_nonaktifkan_nasabah, ""),
    ])


# ============================================================
# [2] KELOLA REKENING
# ============================================================
def input_nominal(label):
    """Minta nominal angka > 0. Mengembalikan int atau None bila tidak valid."""
    teks = Prompt.ask(label).strip().replace(".", "").replace(",", "")
    if not teks.isdigit() or int(teks) <= 0:
        console.print("[bold red]Nominal harus angka lebih dari 0.[/]")
        return None
    return int(teks)


def buka_rekening():
    nik = Prompt.ask("NIK pemilik rekening").strip()
    if not nik:
        console.print("[bold red]NIK wajib diisi.[/]")
        return
    saldo_awal = input_nominal("Saldo awal (Rp)")
    if saldo_awal is None:
        return
    belum_terhubung(f"Buka rekening NIK {escape(nik)} saldo Rp{saldo_awal:,}")


def blokir_rekening():
    no_rek = Prompt.ask("Nomor rekening yang diblokir").strip()
    if no_rek and Confirm.ask(f"Blokir rekening {escape(no_rek)}?"):
        belum_terhubung("Blokir rekening")


def aktifkan_rekening():
    no_rek = Prompt.ask("Nomor rekening yang diaktifkan").strip()
    if no_rek and Confirm.ask(f"Aktifkan rekening {escape(no_rek)}?"):
        belum_terhubung("Aktifkan rekening")


def menu_kelola_rekening():
    jalankan_submenu("Kelola Rekening", [
        ("Buka Rekening + Saldo Awal", buka_rekening, ""),
        ("Blokir Rekening", blokir_rekening, ""),
        ("Aktifkan Rekening", aktifkan_rekening, ""),
    ])


# ============================================================
# [3] CEK REKENING NASABAH
# ============================================================
def cek_rekening():
    console.print(Panel.fit("[bold]Cek Rekening Nasabah[/]", border_style="cyan"))
    cara = Prompt.ask("Cari berdasarkan", choices=["rekening", "nik"], default="rekening")
    kunci = Prompt.ask("Nomor rekening" if cara == "rekening" else "NIK").strip()
    if not kunci:
        console.print("[bold red]Data pencarian wajib diisi.[/]")
        return
    belum_terhubung(f"Tampilkan pemilik, saldo, dan mutasi ({cara}: {escape(kunci)})")


# ============================================================
# [4] TRANSFER ATAS NAMA NASABAH
# ============================================================
def transfer_atas_nama():
    console.print(Panel.fit("[bold]Transfer Atas Nama Nasabah[/]", border_style="cyan"))
    asal = Prompt.ask("Rekening asal").strip()
    tujuan = Prompt.ask("Rekening tujuan").strip()
    if not asal or not tujuan:
        console.print("[bold red]Rekening asal dan tujuan wajib diisi.[/]")
        return
    if asal == tujuan:
        console.print("[bold red]Rekening asal dan tujuan tidak boleh sama.[/]")
        return

    nominal = input_nominal("Nominal transfer (Rp)")
    if nominal is None:
        return

    # TODO: ambil nama pemilik & cek status/saldo rekening dari database
    pemilik_asal = "(belum terhubung DB)"
    pemilik_tujuan = "(belum terhubung DB)"

    console.print(Panel(
        f"Rekening asal   : {escape(asal)} - {pemilik_asal}\n"
        f"Rekening tujuan : {escape(tujuan)} - {pemilik_tujuan}\n"
        f"Nominal         : [bold]Rp{nominal:,}[/]",
        title="Konfirmasi Transfer", border_style="yellow",
    ))
    if not Confirm.ask("Proses transfer?"):
        console.print("[dim]Transfer dibatalkan.[/]")
        return
    belum_terhubung("Proses transfer (gunakan transaksi DB: commit/rollback)")


# ============================================================
# [5] LAPORAN TRANSAKSI HARIAN (experimental)
# ============================================================
def laporan_harian():
    belum_terhubung("Laporan transaksi harian")


# ============================================================
# [6] TANGGAPI PENGADUAN (experimental)
# ============================================================
def tanggapi_pengaduan():
    belum_terhubung("Daftar pengaduan")
    id_aduan = Prompt.ask("ID pengaduan yang ditanggapi (kosong = batal)", default="").strip()
    if not id_aduan:
        return
    tanggapan = Prompt.ask("Isi tanggapan").strip()
    if not tanggapan:
        console.print("[bold red]Tanggapan tidak boleh kosong.[/]")
        return
    belum_terhubung(f"Simpan tanggapan pengaduan {escape(id_aduan)}")


# ============================================================
# MENU UTAMA CS
# ============================================================
def halaman_cs(user):
    """Menu CS. Mengembalikan "logout" ke main.py."""
    opsi = [
        ("Kelola Data Nasabah", menu_kelola_nasabah, ""),
        ("Kelola Rekening", menu_kelola_rekening, ""),
        ("Cek Rekening Nasabah", lambda: (cek_rekening(), jeda()), ""),
        ("Transfer Atas Nama Nasabah", lambda: (transfer_atas_nama(), jeda()), ""),
        ("Laporan Transaksi Harian", lambda: (laporan_harian(), jeda()), "experimental"),
        ("Tanggapi Pengaduan", lambda: (tanggapi_pengaduan(), jeda()), "experimental"),
    ]
    pilihan_valid = [str(i) for i in range(len(opsi) + 1)]
    sapaan = f"Halo, [bold green]{escape(user['nama_lengkap'])}[/] (CS)"

    while True:
        tampilkan_menu("Menu CS", opsi, nol="Logout", sapaan=sapaan)
        pilihan = Prompt.ask("Pilih menu", choices=pilihan_valid)
        if pilihan == "0":
            return "logout"
        opsi[int(pilihan) - 1][1]()