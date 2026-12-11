from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt

import auth
from database.koneksi import catatan_log

console = Console()


def halaman_login():
    while True:
        console.print(
            Panel.fit(
                "Silahkan login ke akun Terrabank Anda",
                title="[bold]TERRABANK",
                border_style="cyan",
            )
        )
        username = Prompt.ask("Username").strip()
        password = Prompt.ask("Password", password=True)

        user = auth.cek_login(username, password)
        if user is None:
            console.print("[bold red]Error:[/] username atau password salah")
            continue
        if user["status"] != "aktif":
            console.print("[bold red] Akses ditolak:[/] akun tidak aktif.")
            continue

        return user


def menu_sementara(user):
    role = user["role"].upper()
    while True:
        console.print(
            Panel.fit(
                f"Halo, [bold cyan]{escape(user['nama_lengkap'])}[/] ({role})\n\n"
                "[1] Fitur Menu (segera diisi)\n"
                "[9] Logout\n"
                "[0] Keluar",
                title=f"[bold]Menu {role}[/]",
                border_style="cyan",
            )
        )
        pilihan = Prompt.ask("Pilih menu", choices=["1", "9", "0"])
        if pilihan == "1":
            console.print("[yellow] Fitur menu belum di isi.[/]")
        elif pilihan == "9":
            catatan_log.catat_log(user["id_user"], "logout dari sistem")
            console.print("[green] Berhasil logout[/]")
            return "logout"
        else:
            return "keluar"


def main():
    while True:
        try:
            user = halaman_login()
            catatan_log.catat_log(user["id_user"], f"login sebagai {user['role']}")
            if user["role"] == "nasabah":
                aksi = menu_sementara(user)
            elif user["role"] == "cs":
                aksi = menu_sementara(user)
            elif user["role"] == "admin":
                aksi = menu_sementara(user)

            if aksi == "keluar":
                console.print("sampai jumpa!")
                break
        except Exception as e:
            console.print(f"[bold red] Terjadi kesalahan:[/] {escape(str(e))}")


if __name__ == "__main__":
    main()
