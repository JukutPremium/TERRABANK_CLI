from role import menu_admin, menu_cs, menu_nasabah
from database.koneksi import catat_log
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Prompt
from rich.align import Align
from rich.text import Text

import keamanan


console = Console()

HALAMAN_ROLE = {
    "admin": menu_admin.halaman_admin,
    "cs": menu_cs.halaman_cs,
    "nasabah": menu_nasabah.halaman_nasabah,
}


def halaman_login():
    while True:
        console.clear()

        console.print(
            Panel(
                Align.center(
                    Text.from_markup(
                        "[bold yellow]T E R R A B A N K[/]\n"
                        "[dim]Digital Banking System[/]\n\n"
                        "[bold green]LOGIN SISTEM[/]"
                    ),
                    vertical="middle",
                ),
                border_style="yellow",
                padding=(2, 8),
            )
        )

        username = Prompt.ask("Username").strip()
        password = Prompt.ask("Password", password=True)

        if not username or not password:
            console.print()
            console.print(
                Panel(
                    "[bold red]Username dan password wajib diisi![/]",
                    border_style="red",
                )
            )
            console.print()
            Prompt.ask("[dim]Tekan Enter untuk mencoba kembali[/]", default="")
            console.clear()
            continue

        user = keamanan.cek_login(username, password)

        if user is None:
            console.print("[bold red]Error:[/] username atau password salah")
            Prompt.ask("[dim]Tekan Enter untuk mencoba kembali[/]", default="")
            continue

        if user["status"] != "aktif":
            console.print("[bold red]Akses ditolak:[/] akun tidak aktif.")
            Prompt.ask("[dim]Tekan Enter untuk mencoba kembali[/]", default="")
            continue

        return user


def main():
    while True:
        try:
            user = halaman_login()

            role = str(user["role"]).lower()

            halaman = HALAMAN_ROLE.get(role)

            if halaman is None:
                console.print(
                    f"[bold red]Role tidak dikenali:[/] {escape(role)}"
                )
                Prompt.ask(
                    "[dim]Tekan Enter untuk kembali ke login[/]",
                    default=""
                )
                continue

            catat_log(
                user["id_user"],
                f"Login sebagai {role}"
            )

            aksi = halaman(user)

            if aksi == "logout":
                catat_log(
                    user["id_user"],
                    "Logout dari sistem"
                )

                console.print("[green]Berhasil logout[/]")
                continue

            elif aksi == "keluar":
                catat_log(
                    user["id_user"],
                    "Keluar dari aplikasi"
                )

                console.print("Sampai jumpa!")
                break

        except KeyboardInterrupt:
            console.print("\nSampai jumpa!")
            break

        except Exception as e:
            console.print(
                f"[bold red]Terjadi kesalahan:[/] {escape(str(e))}"
            )
            Prompt.ask(
                "[dim]Tekan Enter untuk kembali ke login[/]",
                default=""
            )



if __name__ == "__main__":
    main()